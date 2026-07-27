from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "SakuraVITON Backend"
    max_image_size_mb: int = 10
    cors_origins: list[str] = ["*"]

    # "dummy" (default, fast placeholder) or "catvton" (real diffusion model, slow on CPU)
    inference_backend: str = "dummy"
    catvton_base_ckpt: str = "stable-diffusion-v1-5/stable-diffusion-inpainting"
    catvton_attn_ckpt: str = "zhengchong/CatVTON"
    catvton_attn_ckpt_version: str = "mix"
    catvton_device: str = "cpu"
    catvton_num_inference_steps: int = 20
    catvton_guidance_scale: float = 2.5
    catvton_height: int = 512
    catvton_width: int = 384

    @property
    def max_image_size_bytes(self) -> int:
        return self.max_image_size_mb * 1024 * 1024


settings = Settings()
