import os
import threading
from datetime import datetime
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from uuid import uuid4

import torch
from diffusers import AutoPipelineForText2Image

BACKEND_DIR = Path(__file__).resolve().parent.parent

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

# Use "cuda" for NVIDIA GPUs, "mps" for Mac Apple Silicon, or "cpu"
DEVICE = (
    "cuda" if torch.cuda.is_available()
    else "mps" if torch.backends.mps.is_available()
    else "cpu"
)
DTYPE = torch.float16 if DEVICE != "cpu" else torch.float32

# FastAPI runs the sync image endpoint in a thread pool, so requests can arrive
# in parallel. Diffusers pipelines are not thread-safe, and lru_cache doesn't
# stop two early requests from both loading the model. One lock around loading
# and generation serialises everything; extra requests wait their turn.
_pipeline_lock = threading.Lock()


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


def generate_image(prompt: str, steps: int, width: int, height: int) -> tuple[bytes, Path]:
    print(f"Device: {DEVICE}")
    with _pipeline_lock:
        image = get_pipeline()(
            prompt=prompt,
            num_inference_steps=steps,
            guidance_scale=0.0,  # SDXL-Turbo doesn't use guidance scale
            width=width,
            height=height,
        ).images[0]

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / f"{datetime.now():%Y%m%d-%H%M%S}-{uuid4().hex[:8]}.png"
    image.save(path, format="PNG")

    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue(), path
