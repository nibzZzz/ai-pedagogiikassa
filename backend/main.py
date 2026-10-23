from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from schemas import GenerateTextRequest, GenerateTextResponse
from llm_service import generate_text

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class RootResponse(BaseModel):
    Hello: str


@app.get("/")
def read_root() -> RootResponse:
    return RootResponse(Hello="World")


@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}

@app.post("/generate", response_model=GenerateTextResponse)
async def generate_endpoint(request: GenerateTextRequest):
    try:
        result = await generate_text(
            request.text,
            request.target_level,
        )
        return GenerateTextResponse(modified_text=result)

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Failed to generate text using LLM."
        ) from exc