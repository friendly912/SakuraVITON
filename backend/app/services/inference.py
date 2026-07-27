from abc import ABC, abstractmethod
from functools import lru_cache
from io import BytesIO

from PIL import Image, UnidentifiedImageError


class VitonInferenceService(ABC):
    """Try-on inference contract. Swap DummyInferenceService for a real
    VITON model (e.g. VITON-HD, OOTDiffusion) by implementing this interface."""

    @abstractmethod
    def run(self, person_image_bytes: bytes, cloth_image_bytes: bytes) -> bytes:
        """Run try-on inference and return the resulting image as PNG bytes."""


class DummyInferenceService(VitonInferenceService):
    """Placeholder inference that composites the cloth image onto the person
    image, so the API contract can be exercised end-to-end before a real
    VITON model is wired in."""

    def run(self, person_image_bytes: bytes, cloth_image_bytes: bytes) -> bytes:
        person = self._open_image(person_image_bytes, "person_image")
        cloth = self._open_image(cloth_image_bytes, "cloth_image")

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

    @staticmethod
    def _open_image(data: bytes, field_name: str) -> Image.Image:
        try:
            image = Image.open(BytesIO(data))
            image.load()
        except UnidentifiedImageError as exc:
            raise ValueError(f"{field_name} is not a valid image") from exc
        return image.convert("RGBA")


@lru_cache
def get_inference_service() -> VitonInferenceService:
    return DummyInferenceService()
