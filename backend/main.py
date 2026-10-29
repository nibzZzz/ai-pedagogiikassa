from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from schemas import GenerateEvaluationRequest, GenerateEvaluationResponse, GenerateTextRequest, GenerateTextResponse
from llm_service import evaluate_text_level, generate_text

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
        
        
# Route for evaluating the CEFR level of a given Finnish text
@app.post("/evaluate", response_model=GenerateEvaluationResponse)
async def evaluate_endpoint(request: GenerateEvaluationRequest):
    try:
        # Here you would implement the logic to evaluate the text and determine its CEFR level.
        # For demonstration purposes, let's assume we have a function `evaluate_text_level`.
        evaluated_level = await evaluate_text_level(request.text)
        return GenerateEvaluationResponse(evaluated_text=evaluated_level)

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Failed to evaluate text level."
        ) from exc