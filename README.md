# CHEEZIE Ultra Machine V2

Production pipeline for five daily CHEEZIE vertical product videos:

- official Wan 2.2 TI2V-5B image-to-video generation on a Kaggle L4 GPU;
- five deterministic creative directions per day, each using the approved product image;
- generated ASMR owned by CHEEZIE and permanent burned-in TikTok-style copy;
- TikTok Commercial Music Library discovery and `song_clip_id` attachment;
- direct publishing adapters for TikTok Content Posting API and Instagram Reels;
- fail-closed activation: schedules remain disabled until live end-to-end proofs pass.

The system never silently substitutes copyrighted audio or a non-Wan generator. If Kaggle does not allocate a 24 GB GPU, generation stops with a clear error instead of producing lower-quality or mislabeled output.

## Runtime contract

The checked-in configuration is safe by default: `automation.enabled: false` and `publishing.dry_run: true`. `scripts/activate.py` only enables production after `state/acceptance.json` contains successful Kaggle, render, TikTok private-post, Instagram test-container, and account-identity proofs.

Required secrets are documented in `.env.example`. They must be stored as GitHub Actions secrets (or equivalent encrypted environment variables), never committed.

## Commands

```bash
python -m cheezie_ultra.cli doctor
python -m cheezie_ultra.cli make-fixture --slot 0 --out build/fixture.mp4
python -m cheezie_ultra.cli finish --input build/fixture.mp4 --slot 0 --date 2026-12-15
python -m cheezie_ultra.cli discover-audio --country BE
python -m cheezie_ultra.cli publish --platform tiktok --video build/final/2026-12-15/slot-0.mp4 --slot 0
python -m cheezie_ultra.cli publish --platform instagram --video build/final/2026-12-15/slot-0.mp4 --slot 0
```

## Important platform facts

TikTok Direct Post needs an approved Content Posting API app, `video.publish`, and user authorization. An unaudited client can only publish privately. Instagram publishing needs a professional account and the relevant content-publishing permission. These are platform-side authorization requirements, not paid services.
