# SakuraVITON Backend

Virtual try-on (VITON) API built with FastAPI. Two inference backends are
available behind a common interface:

- **dummy** (default) — fast placeholder that composites the cloth image
  onto the person image. No heavy dependencies, no download.
- **catvton** — real diffusion-based try-on inference using
  [CatVTON](https://github.com/Zheng-Chong/CatVTON).

## Setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The `catvton` backend additionally needs PyTorch, installed separately with
the CPU wheel index (skip this if you're only using the dummy backend):

```bash
pip install --index-url https://download.pytorch.org/whl/cpu torch torchvision
```

## Run

```bash
uvicorn app.main:app --reload --port 8000
```

API docs available at http://localhost:8000/docs

To use the real model instead of the dummy one:

```bash
INFERENCE_BACKEND=catvton uvicorn app.main:app --port 8000
```

## Endpoints

- `GET /api/v1/health` — health check
- `POST /api/v1/tryon` — multipart form with `person_image` and `cloth_image`
  files (required), and `mask_image` (required when `INFERENCE_BACKEND=catvton`,
  ignored by the dummy backend). Returns the result as a PNG image.
  `mask_image` must be a grayscale image the same pixel size as
  `person_image`, white over the region to be replaced (e.g. the torso) and
  black elsewhere.

```bash
curl -X POST http://localhost:8000/api/v1/tryon \
  -F "person_image=@person.jpg" \
  -F "cloth_image=@cloth.jpg" \
  -F "mask_image=@mask.png" \
  -o result.png
```

## The `catvton` backend: what to expect

- **License**: CatVTON's code and weights are **CC BY-NC-SA 4.0
  (non-commercial)**. See
  [app/vendor/catvton/NOTICE.md](app/vendor/catvton/NOTICE.md). Do not use
  this backend in a commercial product without checking the license.
- **No automasking**: the official CatVTON demo generates the try-on mask
  automatically via SCHP + DensePose (which needs `detectron2`, effectively
  GPU-only and impractical to build here). This backend instead requires
  the caller to supply `mask_image` directly.
- **First run downloads ~5GB**: the Stable Diffusion inpainting base model
  (`stable-diffusion-v1-5/stable-diffusion-inpainting`) plus the CatVTON
  attention checkpoint (`zhengchong/CatVTON`) are fetched from Hugging Face
  and cached under `~/.cache/huggingface` on first use.
- **CPU inference is slow**: the authors only document GPU usage. On a
  5-core/14GB CPU box, expect roughly a couple of minutes per request at the
  reduced settings this backend defaults to (`512x384`, 20 steps — see
  `catvton_*` fields in [app/config.py](app/config.py)). Lower
  `catvton_num_inference_steps` further to trade quality for speed.
- **Memory**: loading the model uses a few GB of RAM; make sure nothing
  else heavy is running alongside it on a memory-constrained machine.

## Integrating a different real VITON model

Implement `VitonInferenceService` in
[app/services/inference.py](app/services/inference.py) (see
`CatVtonInferenceService` for reference) and switch `get_inference_service()`
to return it based on `settings.inference_backend`.
