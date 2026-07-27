from abc import ABC, abstractmethod
from functools import lru_cache
from io import BytesIO

from PIL import Image, UnidentifiedImageError

from app.config import settings


def _open_image(data: bytes, field_name: str) -> Image.Image:
    try:
        image = Image.open(BytesIO(data))
        image.load()
    except UnidentifiedImageError as exc:
        raise ValueError(f"{field_name} is not a valid image") from exc
    return image.convert("RGBA")


class VitonInferenceService(ABC):
    """Try-on inference contract. Swap DummyInferenceService for a real
    VITON model (e.g. VITON-HD, OOTDiffusion) by implementing this interface."""

    @abstractmethod
    def run(
        self,
        person_image_bytes: bytes,
        cloth_image_bytes: bytes,
        mask_image_bytes: bytes | None = None,
    ) -> bytes:
        """Run try-on inference and return the resulting image as PNG bytes."""


class DummyInferenceService(VitonInferenceService):
    """Placeholder inference that composites the cloth image onto the person
    image, so the API contract can be exercised end-to-end before a real
    VITON model is wired in."""

    def run(
        self,
        person_image_bytes: bytes,
        cloth_image_bytes: bytes,
        mask_image_bytes: bytes | None = None,
    ) -> bytes:
        person = _open_image(person_image_bytes, "person_image")
        cloth = _open_image(cloth_image_bytes, "cloth_image")

        cloth_width = max(1, int(person.width * 0.5))
        cloth_height = max(1, int(cloth_width * cloth.height / cloth.width))
        cloth_resized = cloth.resize((cloth_width, cloth_height))

        result = person.copy()
        paste_x = (person.width - cloth_width) // 2
        paste_y = int(person.height * 0.2)
        result.paste(cloth_resized, (paste_x, paste_y), cloth_resized)

        buffer = BytesIO()
        result.convert("RGB").save(buffer, format="PNG")
        return buffer.getvalue()


class CatVtonInferenceService(VitonInferenceService):
    """Real try-on inference using CatVTON (diffusion-based).

    CC BY-NC-SA 4.0 — non-commercial use only. See
    app/vendor/catvton/NOTICE.md. Requires a mask image marking the try-on
    region (the client supplies it; this backend has no automasking, since
    the official automasker depends on DensePose/detectron2 which isn't
    practical to run without a GPU). Loads a ~4-5GB base model + attention
    checkpoint on first use and is slow on CPU (minutes per request)."""

    def __init__(self) -> None:
        import torch

        from app.vendor.catvton.pipeline import CatVTONPipeline

        self._torch = torch
        self._pipeline = CatVTONPipeline(
            base_ckpt=settings.catvton_base_ckpt,
            attn_ckpt=settings.catvton_attn_ckpt,
            attn_ckpt_version=settings.catvton_attn_ckpt_version,
            weight_dtype=torch.float32,
            device=settings.catvton_device,
            skip_safety_check=True,
            use_tf32=False,
        )

    def run(
        self,
        person_image_bytes: bytes,
        cloth_image_bytes: bytes,
        mask_image_bytes: bytes | None = None,
    ) -> bytes:
        if mask_image_bytes is None:
            raise ValueError("mask_image is required for the catvton inference backend")

        person = _open_image(person_image_bytes, "person_image").convert("RGB")
        cloth = _open_image(cloth_image_bytes, "cloth_image").convert("RGB")
        mask = _open_image(mask_image_bytes, "mask_image").convert("L")

        if person.size != mask.size:
            raise ValueError("mask_image must have the same dimensions as person_image")

        results = self._pipeline(
            person,
            cloth,
            mask,
            num_inference_steps=settings.catvton_num_inference_steps,
            guidance_scale=settings.catvton_guidance_scale,
            height=settings.catvton_height,
            width=settings.catvton_width,
            generator=self._torch.Generator(device=settings.catvton_device).manual_seed(42),
        )

        buffer = BytesIO()
        results[0].convert("RGB").save(buffer, format="PNG")
        return buffer.getvalue()


@lru_cache
def get_inference_service() -> VitonInferenceService:
    if settings.inference_backend == "catvton":
        return CatVtonInferenceService()
    return DummyInferenceService()
