import os
import time
from datetime import datetime
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from uuid import uuid4

import httpx
import torch
from diffusers import AutoPipelineForText2Image

BACKEND_DIR = Path(__file__).resolve().parent

# --- Configuration (each value can be overridden with an environment variable) ---

# Hugging Face model id, or a path to a local diffusers model folder.
# A model id is downloaded automatically on first use.
MODEL = os.environ.get("IMAGE_MODEL", "stabilityai/sdxl-turbo")
# Where downloaded models are stored
MODEL_CACHE_DIR = Path(os.environ.get("IMAGE_MODEL_CACHE_DIR", BACKEND_DIR / "models"))
# Where generated images are saved
OUTPUT_DIR = Path(os.environ.get("IMAGE_OUTPUT_DIR", BACKEND_DIR / "generated_images"))
# Keep model parts in RAM and move them to the GPU only when needed. Slower,
# but SDXL doesn't fit in under ~12GB of VRAM otherwise. "auto", "1" or "0".
CPU_OFFLOAD = os.environ.get("IMAGE_CPU_OFFLOAD", "auto")
# Set USE_COMFYUI=1 to generate images through the local ComfyUI API instead.
USE_COMFYUI = os.environ.get("USE_COMFYUI", "0") == "1"
COMFYUI_URL = os.environ.get("COMFYUI_URL", "http://127.0.0.1:8188").rstrip("/")
COMFYUI_MODEL = os.environ.get("COMFYUI_MODEL", "sd_xl_base_1.0.safetensors")
COMFYUI_TIMEOUT = 600

# Use "cuda" for NVIDIA GPUs, "mps" for Mac Apple Silicon, or "cpu"
DEVICE = (
    "cuda" if torch.cuda.is_available()
    else "mps" if torch.backends.mps.is_available()
    else "cpu"
)
DTYPE = torch.float16 if DEVICE != "cpu" else torch.float32


def use_cpu_offload() -> bool:
    if CPU_OFFLOAD == "auto":
        return DEVICE == "cuda" and torch.cuda.get_device_properties(0).total_memory < 12 * 1024**3
    return CPU_OFFLOAD == "1"


@lru_cache(maxsize=1)
def get_pipeline() -> AutoPipelineForText2Image:
    # Loaded lazily on the first request so the text endpoint works
    # without the image model taking up VRAM.
    print(f"Loading {MODEL} onto {DEVICE} (downloads to {MODEL_CACHE_DIR} on first use)...")
    try:
        # Only fetches the smaller fp16 weights when the model has them
        pipe = AutoPipelineForText2Image.from_pretrained(
            MODEL,
            dtype=DTYPE,
            variant="fp16",
            cache_dir=MODEL_CACHE_DIR,
        )
    except (OSError, ValueError):
        # Model has no *.fp16.* weight files, load the default ones
        pipe = AutoPipelineForText2Image.from_pretrained(
            MODEL,
            dtype=DTYPE,
            cache_dir=MODEL_CACHE_DIR,
        )

    if use_cpu_offload():
        pipe.enable_model_cpu_offload()
    else:
        pipe = pipe.to(DEVICE)

    return pipe


def _comfyui_workflow(prompt: str, steps: int, width: int, height: int) -> dict:
    return {
        "1": {
            "class_type": "CheckpointLoaderSimple",
            "inputs": {"ckpt_name": COMFYUI_MODEL},
        },
        "2": {
            "class_type": "CLIPTextEncode",
            "inputs": {"text": prompt, "clip": ["1", 1]},
        },
        "3": {
            "class_type": "CLIPTextEncode",
            "inputs": {"text": "blurry image, low resolution, distorted anatomy, extra legs, extra paws, deformed dog face, sad expression, dull colors, poorly drawn butterflies, cropped dog, text, watermark, logo", "clip": ["1", 1]},
        },
        "4": {
            "class_type": "EmptyLatentImage",
            "inputs": {
                "width": width,
                "height": height,
                "batch_size": 1,
            },
        },
        "5": {
            "class_type": "KSampler",
            "inputs": {
                "seed": uuid4().int % (2**32),
                "steps": steps,
                "cfg": 7.0,
                "sampler_name": "dpmpp_2m_sde_gpu",
                "scheduler": "karras",
                "denoise": 1.0,
                "model": ["1", 0],
                "positive": ["2", 0],
                "negative": ["3", 0],
                "latent_image": ["4", 0],
            },
        },
        "6": {
            "class_type": "VAEDecode",
            "inputs": {"samples": ["5", 0], "vae": ["1", 2]},
        },
        "7": {
            "class_type": "SaveImage",
            "inputs": {
                "filename_prefix": "ai-pedagogiikassa",
                "images": ["6", 0],
            },
        },
    }


def _generate_with_comfyui(
    prompt: str,
    steps: int,
    width: int,
    height: int,
) -> tuple[bytes, Path]:
    timeout = httpx.Timeout(30.0, connect=10.0)
    with httpx.Client(timeout=timeout, trust_env=False) as client:
        response = client.post(
            f"{COMFYUI_URL}/prompt",
            json={"prompt": _comfyui_workflow(prompt, steps, width, height)},
        )
        response.raise_for_status()
        queued_prompt = response.json()
        if queued_prompt.get("node_errors"):
            raise RuntimeError(f"ComfyUI rejected the workflow: {queued_prompt['node_errors']}")

        prompt_id = queued_prompt.get("prompt_id")
        if not prompt_id:
            raise RuntimeError("ComfyUI did not return a prompt ID.")

        deadline = time.monotonic() + COMFYUI_TIMEOUT
        image_info = None
        while time.monotonic() < deadline:
            response = client.get(f"{COMFYUI_URL}/history/{prompt_id}")
            response.raise_for_status()
            history = response.json().get(prompt_id, {})
            outputs = history.get("outputs", {})
            for output in outputs.values():
                images = output.get("images", [])
                if images:
                    image_info = images[0]
                    break

            if image_info:
                break
            if history.get("status", {}).get("completed"):
                raise RuntimeError("ComfyUI finished without returning an image.")
            time.sleep(1)
        else:
            raise TimeoutError(f"ComfyUI did not finish within {COMFYUI_TIMEOUT} seconds.")

        response = client.get(
            f"{COMFYUI_URL}/view",
            params={
                "filename": image_info["filename"],
                "subfolder": image_info.get("subfolder", ""),
                "type": image_info.get("type", "output"),
            },
        )
        response.raise_for_status()

    return _save_image(response.content)


def _save_image(png: bytes) -> tuple[bytes, Path]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / f"{datetime.now():%Y%m%d-%H%M%S}-{uuid4().hex[:8]}.png"
    path.write_bytes(png)
    return png, path


def generate_image(prompt: str, steps: int, width: int, height: int) -> tuple[bytes, Path]:
    if USE_COMFYUI:
        print("\nGenerating image through ComfyUI...")
        return _generate_with_comfyui(prompt, steps, width, height)

    print("\nGenerating image through diffusers...")
    image = get_pipeline()(
        prompt=prompt,
        num_inference_steps=steps,
        guidance_scale=0.0,  # SDXL-Turbo doesn't use guidance scale
        width=width,
        height=height,
    ).images[0]

    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return _save_image(buffer.getvalue())
