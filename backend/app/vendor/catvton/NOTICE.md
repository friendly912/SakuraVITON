# Vendored code notice

The files in this directory (`attn_processor.py`, `model_utils.py`,
`image_utils.py`, `pipeline.py`) are adapted from the CatVTON project:

- Source: https://github.com/Zheng-Chong/CatVTON
- Commit: `main` branch, fetched 2026-07-28
- License: **CC BY-NC-SA 4.0** (non-commercial, share-alike)

Pretrained weights (`zhengchong/CatVTON` on Hugging Face) are released
under the same license. Do not use this inference backend for commercial
purposes without checking the upstream license terms.

Changes made when vendoring:
- Reorganized `model/pipeline.py`, `model/attn_processor.py`,
  `model/utils.py`, and the top-level `utils.py` into a single flat
  package with relative imports.
- Trimmed `utils.py` to only the functions actually used at inference
  time (`compute_vae_encodings`, `numpy_to_pil`, `prepare_image`,
  `prepare_mask_image`, `resize_and_crop`, `resize_and_padding`) — the
  training-only helpers (DREAM, accelerator init, dataset path helpers)
  were dropped since this backend only runs inference.
- No changes to model logic/math.
