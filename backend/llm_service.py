
import httpx

MODELS = [
    "gemma4:12b",
    "jobautomation/OpenEuroLLM-Finnish:latest"
]

OLLAMA_URL = "http://127.0.0.1:11434"
MODEL = MODELS[1]  # Change this to the model you want to use


async def generate_text(text: str, target_level: str) -> str:
    prompt = f"""
Rewrite the following Finnish text for a learner
of Finnish at CEFR level {target_level}.

Requirements:
- Preserve the original meaning and important information.
- Use grammatically correct Finnish.
- Adapt vocabulary and sentence structure to the target level.
- Return only the rewritten text.

Original text:
{text}
"""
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
                "prompt": prompt,
                "stream": False,
                "think": False,
            },
        )

        print("Status:", response.status_code)
        print("Response:", response.text)

    return response.json()["response"]

async def generate_free_text(prompt: str) -> str:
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