import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel

from schemas import GenerateImageRequest, GenerateTextRequest, GenerateTextResponse
from llm_service import generate_text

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
