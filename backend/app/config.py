from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "SakuraVITON Backend"
    max_image_size_mb: int = 10
    cors_origins: list[str] = ["*"]

    @property
    def max_image_size_bytes(self) -> int:
        return self.max_image_size_mb * 1024 * 1024


settings = Settings()
