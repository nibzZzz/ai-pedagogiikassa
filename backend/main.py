import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel

from starlette.concurrency import run_in_threadpool

from util.conf import USE_EXAMPLE_IMAGE
from schemas import GenerateEvaluationRequest, GenerateEvaluationResponse, GenerateImageRequest, GenerateTextPackageRequest, GenerateTextPackageResponse, GenerateTextRequest, GenerateTextResponse, GenerateExercisesRequest, GenerateExercisesResponse, GenerateOpenQuestionsRequest, GenerateOpenQuestionsResponse, NoticesResponse
from services.image_service import OUTPUT_DIR, generate_image
from services.llm_service import evaluate_text_level, generate_text, generate_free_text, ui_notices
from services.exercise_service import generate_open_questions, generate_true_false


logger = logging.getLogger(__name__)

app = FastAPI(root_path="/api")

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


@app.post("/generate-complete-package", response_model=GenerateTextPackageResponse)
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

        # Return the response containing modified texts for all target levels
        return GenerateTextPackageResponse(modified_texts=resp)
    except Exception as exc:
        # If an error occurs during the generation process, raise an HTTPException with a 500 status code
        # and a relevant error message.
        raise HTTPException(
            status_code=500,
            detail=str(exc) or "Failed to generate text package using LLM."
        ) from exc


@app.post("/generate-exercises", response_model=GenerateExercisesResponse)
async def generate_exercises_endpoint(request: GenerateExercisesRequest):
    try:
        exercises = await generate_true_false(request.text, request.level, request.count)
        return GenerateExercisesResponse(level=request.level, true_false=exercises)

    except Exception as exc:
        logger.exception("Exercise generation failed")
        raise HTTPException(
            status_code=500,
            detail="Failed to generate exercises."
        ) from exc


# Open reading comprehension questions for B levels (cause-effect, inference, viewpoint).
# Levels other than B1/B2 are rejected with 422 by the request schema.
@app.post("/generate-open-questions", response_model=GenerateOpenQuestionsResponse)
async def generate_open_questions_endpoint(request: GenerateOpenQuestionsRequest):
    try:
        questions = await generate_open_questions(request.text, request.level, request.count)
        return GenerateOpenQuestionsResponse(level=request.level, open_questions=questions)

    except Exception as exc:
        logger.exception("Open question generation failed")
        raise HTTPException(
            status_code=500,
            detail="Failed to generate open questions."
        ) from exc


@app.post("/generate-image", response_class=Response)
async def generate_image_endpoint(request: GenerateImageRequest):
    try:
        # Imported here rather than at module level so a broken torch /
        # diffusers install only breaks this endpoint, not the whole backend.
        # It also keeps `fastapi dev` reloads fast.

        # If we are using a premade example image, return it instead of generating a new one.
        if USE_EXAMPLE_IMAGE:
            path = OUTPUT_DIR / "koira_aavikolla.png"
            png = path.read_bytes()

            return Response(
                content=png,
                media_type="image/png",
                headers={"X-Image-Filename": path.name},
            )

        # Image generation
        print("Generating image prompt...")
        img_prompt = await generate_free_text(f"Generate a short and detailed image prompt in English for the following text:\n\n{request.prompt}. ONLY include the prompt.")
        print("Generating image...")

        png, path = await run_in_threadpool(
            generate_image,
            img_prompt,
            request.steps,
            request.width,
            request.height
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
        evaluated_level = await evaluate_text_level(request.text)
        return GenerateEvaluationResponse(evaluated_text=evaluated_level)

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Failed to evaluate text level."
        ) from exc


@app.get("/notices", response_model=NoticesResponse)
def notices_endpoint():
    return NoticesResponse(**ui_notices())
