
import httpx

MODELS = [
    "gemma4:12b", 
    "jobautomation/OpenEuroLLM-Finnish:latest"
]

OLLAMA_URL = "http://127.0.0.1:11434"
MODEL = MODELS[1]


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
