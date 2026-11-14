import logging
import os
from pathlib import Path

import httpx

logger = logging.getLogger(__name__)

# False: local model through Ollama (default). True: external model through OpenRouter,
# which needs the OPENROUTER_API_KEY environment variable.
USE_EXTERNAL_API = False

LOCAL_MODELS = [
    "poro2",
    "gemma4:12b",
    "jobautomation/OpenEuroLLM-Finnish:latest",
]

OLLAMA_URL = "http://127.0.0.1:11434"
LOCAL_MODEL = LOCAL_MODELS[0]  # Change this to the model you want to use
# Gemma 4 for exercise generation: fallback to LOCAL_MODEL if not installed
EXERCISE_LOCAL_MODEL = LOCAL_MODELS[1]
OLLAMA_TIMEOUT = 600
NUM_CTX = 8192
TEMPERATURE = 0.2
REPEAT_PENALTY = 1.1
OLLAMA_OPTIONS = {"num_ctx": NUM_CTX, "temperature": TEMPERATURE, "repeat_penalty": REPEAT_PENALTY}

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
EXTERNAL_MODEL = "openai/gpt-6.1-sol"
# These models can't turn reasoning off, so keep it minimal and out of the answer
EXTERNAL_REASONING = {"effort": "low", "exclude": True}
EXTERNAL_MAX_TOKENS = 4500  # reasoning tokens count toward this limit too

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"


def build_prompt(text: str, target_level: str) -> tuple[str, str]:
    """System prompt + user prompt from prompts/: general rules, level description and the text."""
    read = lambda path: path.read_text(encoding="utf-8").strip()
    system = read(PROMPTS_DIR / "system.txt")
    user_template = read(PROMPTS_DIR / "user.txt")
    level_spec = read(PROMPTS_DIR / "levels" / f"{target_level}.txt")
    # The text is inserted last so braces inside it are never treated as placeholders
    user = (user_template.replace("{LEVEL_SPEC}", level_spec)
            .replace("{LEVEL}", target_level)
            .replace("{TEXT}", text.strip()))
    return system, user


async def call_ollama(prompt: str, system: str | None = None, options: dict | None = None,
                      schema: dict | None = None, model: str | None = None) -> str:
    payload = {"model": model or LOCAL_MODEL, "prompt": prompt, "stream": False, "think": False}
    if system:
        payload["system"] = system  # replaces the model's default system prompt
    if options:
        payload["options"] = options
    if schema:
        payload["format"] = schema

    async with httpx.AsyncClient(
        timeout=OLLAMA_TIMEOUT,
        trust_env=False,
    ) as client:
        response = await client.post(f"{OLLAMA_URL}/api/generate", json=payload)

        print("Status:", response.status_code)
        print("Response:", response.text)

    return response.json()["response"]


async def installed_ollama_models() -> set[str] | None:
    """Names of the models installed in Ollama, or None if Ollama can't be reached."""
    try:
        async with httpx.AsyncClient(timeout=5, trust_env=False) as client:
            response = await client.get(f"{OLLAMA_URL}/api/tags")
            response.raise_for_status()
    except httpx.HTTPError:
        return None
    return {m["name"] for m in response.json().get("models", [])}


async def pick_local_model(preferred: str, fallback: str) -> str:
    """`preferred` if it is installed in Ollama, otherwise `fallback`.
    Checked on every call (takes milliseconds), so a model pulled while the backend is
    running is used right away."""
    installed = await installed_ollama_models()
    # Ollama lists models with a tag; a name without one means ":latest"
    tagged = preferred if ":" in preferred else f"{preferred}:latest"
    # If Ollama can't be reached, the generation call fails anyway with a clearer error
    if installed is None or tagged in installed:
        return preferred
    logger.warning("Model %r is not installed in Ollama, using %r instead. "
                   "Install it with: ollama pull %s", preferred, fallback, preferred)
    return fallback


async def call_openrouter(prompt: str, system: str | None = None, schema: dict | None = None) -> str:
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("USE_EXTERNAL_API is on, but OPENROUTER_API_KEY is not set.")

    messages = [{"role": "system", "content": system}] if system else []
    messages.append({"role": "user", "content": prompt})
    payload = {
        "model": EXTERNAL_MODEL,
        "messages": messages,
        "reasoning": EXTERNAL_REASONING,
        "temperature": TEMPERATURE,  # OpenRouter drops it for models that don't support it
        "max_tokens": EXTERNAL_MAX_TOKENS,
    }
    if schema:
        payload["response_format"] = {
            "type": "json_schema",
            "json_schema": {"name": "response", "strict": True, "schema": schema},
        }

    async with httpx.AsyncClient(timeout=300) as client:
        response = await client.post(
            OPENROUTER_URL,
            json=payload,
            headers={"Authorization": f"Bearer {api_key}"},
        )

        print("Status:", response.status_code)
        print("Response:", response.text)

    data = response.json()
    if not response.is_success or "error" in data:
        raise RuntimeError(f"OpenRouter request failed ({response.status_code}): {data.get('error')}")
    return data["choices"][0]["message"]["content"] or ""


async def call_llm(prompt: str, system: str | None = None, options: dict | None = None,
                   schema: dict | None = None, local_model: str | None = None) -> str:
    """Sends the prompt to the external API or the local model depending on USE_EXTERNAL_API.
    `options` are Ollama-only settings (num_ctx, repeat_penalty...).
    `schema` is a JSON schema the answer must follow; the answer is then a JSON string.
    `local_model` is used instead of LOCAL_MODEL if it is installed in Ollama; otherwise
    LOCAL_MODEL is used with a warning. Ignored when USE_EXTERNAL_API is on."""
    if USE_EXTERNAL_API:
        return await call_openrouter(prompt, system, schema)
    model = await pick_local_model(local_model, LOCAL_MODEL) if local_model else LOCAL_MODEL
    return await call_ollama(prompt, system, options, schema, model)


async def generate_text(text: str, target_level: str) -> str:
    system, prompt = build_prompt(text, target_level)
    # Use this if you just want to test if LLM is responsive
    test_prompt = "Reply with exactly 'OK'"

    return await call_llm(prompt, system, OLLAMA_OPTIONS)

async def generate_free_text(prompt: str) -> str:
    return await call_llm(
        prompt,
        None,
        {"num_ctx": NUM_CTX, "temperature": TEMPERATURE, "repeat_penalty": REPEAT_PENALTY},
    )

# Function to evaluate the CEFR level of a given Finnish text
async def evaluate_text_level(text: str) -> str:
    prompt = f"""
        Evaluate the CEFR level of the following Finnish text.
        Requirements:
        - Return only the CEFR level (A1, A2, B1, B2, C1, or C2).
        - Do not provide any additional text or explanation.
        - Base your evaluation solely on understanding text's vocabulary, grammar, and complexity.
        Text:
        {text}
    """
    return await call_llm(prompt)


EXTERNAL_API_DISCLAIMER = ("Huom! Teksti lähetetään kolmannen osapuolen palveluun. "
                           "Älä syötä arkaluontoisia tai tekijänoikeuden alaisia tietoja.")
LLAMA_ATTRIBUTION = "Built with Llama"


def ui_notices() -> dict:
    """Texts the UI must show with the current model settings: a disclaimer when an external
    API is used, and the licence attribution required by the local models.
    Add any local model a new feature calls to `local_models`."""
    if USE_EXTERNAL_API:
        return {"disclaimer": EXTERNAL_API_DISCLAIMER, "footer": None}
    local_models = [LOCAL_MODEL]
    uses_llama = any("poro" in m.lower() or "llama" in m.lower() for m in local_models)
    return {"disclaimer": None, "footer": LLAMA_ATTRIBUTION if uses_llama else None}
