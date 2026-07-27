from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import Response

from app.config import settings
from app.schemas import HealthResponse
from app.services.inference import get_inference_service

router = APIRouter()

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.post(
    "/tryon",
    responses={200: {"content": {"image/png": {}}}},
    response_class=Response,
)
async def try_on(
    person_image: UploadFile = File(...),
    cloth_image: UploadFile = File(...),
) -> Response:
    for upload in (person_image, cloth_image):
        if upload.content_type not in ALLOWED_CONTENT_TYPES:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported content type: {upload.content_type}",
            )

    person_bytes = await person_image.read()
    cloth_bytes = await cloth_image.read()

    for name, data in (("person_image", person_bytes), ("cloth_image", cloth_bytes)):
        if len(data) > settings.max_image_size_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"{name} exceeds the {settings.max_image_size_mb}MB limit",
            )

    service = get_inference_service()
    try:
        result_bytes = service.run(person_bytes, cloth_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return Response(content=result_bytes, media_type="image/png")
