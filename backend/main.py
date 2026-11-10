import base64
import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel

from schemas import GenerateEvaluationRequest, GenerateEvaluationResponse, GenerateImageRequest, GenerateTextPackageRequest, GenerateTextPackageResponse, GenerateTextRequest, GenerateTextResponse
from image_service import generate_image
from services.llm_service import evaluate_text_level, generate_text, generate_free_text

logger = logging.getLogger(__name__)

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
        
@app.post("/generate_complete_package", response_model=GenerateTextPackageResponse)
async def generate_complete_package_endpoint(request: GenerateTextPackageRequest):
    try:
        # Read original text and target levels from the request
        text = request.text
        target_levels = request.target_levels
        
        # Generate modified texts for each target level
        resp = {}
        for level in target_levels:
            print(f"Generating text for level: {level}")
            modified_text = await generate_text(text, level)
            resp[level] = modified_text
            
        # Image generation
        print("Translating text to english...")
        text_eng = await generate_free_text(f"Translate the following Finnish text to English:\n\n{text}. ONLY include the translated text, no other text.")
        print("Generating image prompt...")
        img_prompt = await generate_free_text(f"Generate a short and detailed image prompt in English for the following text:\n\n{text_eng}. ONLY include the prompt.")
        print(f"Image prompt: {img_prompt}")
        print("Generating image...")
        imgData, _ = generate_image(img_prompt, steps=1, width=512, height=512)
        
        print("Image generated successfully.")
        
            
        # Return the response containing modified texts for all target levels
        return GenerateTextPackageResponse(
            modified_texts=resp, 
            image_data=base64.b64encode(imgData).decode("utf-8")
            )
    except Exception as exc:
        # If an error occurs during the generation process, raise an HTTPException with a 500 status code 
        # and a relevant error message.
        raise HTTPException(
            status_code=500,
            detail=str(exc) or "Failed to generate text package using LLM."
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


@app.post("/generate-image", response_class=Response)
def generate_image_endpoint(request: GenerateImageRequest):
    # `def` instead of `async def` so FastAPI runs the heavy GPU work
    # in a thread pool without blocking the event loop.
    try:
        # Imported here rather than at module level so a broken torch /
        # diffusers install only breaks this endpoint, not the whole backend.
        # It also keeps `fastapi dev` reloads fast.
        from image_service import generate_image

        png, path = generate_image(
            request.prompt,
            request.steps,
            request.width,
            request.height,
        )
        return Response(
            content=png,
            media_type="image/png",
            headers={"X-Image-Filename": path.name},
        )

    except Exception as exc:
        logger.exception("Image generation failed")
        raise HTTPException(
            status_code=500,
            detail="Failed to generate image."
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
