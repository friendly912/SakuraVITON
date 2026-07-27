# SakuraVITON Backend

Virtual try-on (VITON) API skeleton built with FastAPI. Ships with a dummy
inference implementation (simple image compositing) so the API contract can
be exercised end-to-end before a real VITON model is integrated.

## Setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload --port 8000
```

API docs available at http://localhost:8000/docs

## Endpoints

- `GET /api/v1/health` — health check
- `POST /api/v1/tryon` — multipart form with `person_image` and `cloth_image`
  files, returns the composited result as a PNG image

```bash
curl -X POST http://localhost:8000/api/v1/tryon \
  -F "person_image=@person.jpg" \
  -F "cloth_image=@cloth.png" \
  -o result.png
```

## Integrating a real VITON model

Implement `VitonInferenceService` in
[app/services/inference.py](app/services/inference.py) and return it from
`get_inference_service()` in place of `DummyInferenceService`.
