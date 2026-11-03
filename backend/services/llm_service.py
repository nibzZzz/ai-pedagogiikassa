
from pathlib import Path

import httpx

MODELS = [
    "poro2",
    "gemma4:12b",
    "jobautomation/OpenEuroLLM-Finnish:latest",
]

OLLAMA_URL = "http://127.0.0.1:11434"
MODEL = MODELS[0]  # Change this to the model you want to use
NUM_CTX = 8192
TEMPERATURE = 0.2
REPEAT_PENALTY = 1.1

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"   # backend/prompts/


def build_prompt(text: str, target_level: str) -> tuple[str, str]:
    """System prompt + user prompt from prompts/: general rules, level description and the text."""
    read = lambda path: path.read_text(encoding="utf-8").strip()
    system = read(PROMPTS_DIR / "system.txt")
    user_template = read(PROMPTS_DIR / "user.txt")
    level_spec = read(PROMPTS_DIR / "levels" / f"{target_level}.txt")  # A1–B2 exist
    # The text is inserted last so braces inside it are never treated as placeholders
    user = (user_template.replace("{LEVEL_SPEC}", level_spec)
            .replace("{LEVEL}", target_level)
            .replace("{TEXT}", text.strip()))
    return system, user


async def generate_text(text: str, target_level: str) -> str:
    system, prompt = build_prompt(text, target_level)
    # Use this if you just want to test if LLM is responsive
    test_prompt = "Reply with exactly 'OK'"

    async with httpx.AsyncClient(
        timeout=300,
        trust_env=False,
    ) as client:
        response = await client.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": MODEL,
                "system": system,  # replaces the model's default system prompt
                "prompt": prompt,
                "stream": False,
                "think": False,
                "options": {"num_ctx": NUM_CTX, "temperature": TEMPERATURE,
                            "repeat_penalty": REPEAT_PENALTY},
            },
        )

        print("Status:", response.status_code)
        print("Response:", response.text)

    return response.json()["response"]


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
    async with httpx.AsyncClient(
        timeout=300,
        trust_env=False,
    ) as client:
        response = await client.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "think": False,
            },
        )

        print("Status:", response.status_code)
        print("Response:", response.text)

    return response.json()["response"]