from __future__ import annotations

from datetime import date
from pathlib import Path
import json
import os

from .config import Settings
from .creative import NEGATIVE, creative_for, seed_for


def gpu_vram_gb() -> float:
    import torch
    if not torch.cuda.is_available():
        return 0.0
    return torch.cuda.get_device_properties(0).total_memory / 1024**3


def generate(settings: Settings, day: date, slots: list[int], output_dir: Path) -> list[Path]:
    import torch
    from diffusers import AutoencoderKLWan, WanImageToVideoPipeline
    from diffusers.utils import export_to_video, load_image

    minimum = float(settings.raw["generation"]["minimum_vram_gb"])
    vram = gpu_vram_gb()
    if vram < minimum:
        raise RuntimeError(f"Wan 2.2 TI2V-5B needs a 24 GB class GPU; allocated GPU has {vram:.1f} GB")
    cfg = settings.raw["generation"]
    model_id = cfg["model_id"]
    vae = AutoencoderKLWan.from_pretrained(model_id, subfolder="vae", torch_dtype=torch.float32)
    pipe = WanImageToVideoPipeline.from_pretrained(model_id, vae=vae, torch_dtype=torch.bfloat16)
    pipe.enable_model_cpu_offload()
    pipe.vae.enable_tiling()
    image = load_image(str(settings.product_image))
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = []
    for slot in slots:
        c = creative_for(day, slot)
        generator = torch.Generator(device="cuda").manual_seed(seed_for(day, slot))
        frames = pipe(
            image=image, prompt=c.scene, negative_prompt=NEGATIVE,
            width=int(cfg["width"]), height=int(cfg["height"]),
            num_frames=int(cfg["frames"]), num_inference_steps=int(cfg["steps"]),
            guidance_scale=float(cfg["guidance_scale"]), generator=generator,
        ).frames[0]
        path = output_dir / f"slot-{slot}-wan.mp4"
        export_to_video(frames, str(path), fps=int(cfg["fps"]))
        outputs.append(path)
        torch.cuda.empty_cache()
    (output_dir / "wan-run.json").write_text(json.dumps({
        "model": model_id, "date": day.isoformat(), "slots": slots, "gpu_vram_gb": vram,
        "outputs": [p.name for p in outputs],
    }, indent=2), encoding="utf-8")
    return outputs
