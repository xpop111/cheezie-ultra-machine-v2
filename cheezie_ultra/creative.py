from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import hashlib


@dataclass(frozen=True)
class Creative:
    slot: int
    scene: str
    motion: str
    overlay: str
    caption: str


SCENES = (
    ("warm sunlit bedroom, cream linen, cozy morning light", "a realistic human hand slowly presses the soft cheese cube and it naturally springs back", "WHY IS THIS SO SATISFYING?", "The squeeze you did not know you needed. 🧀 #cheezie #satisfying #asmr"),
    ("minimal cream desk beside a laptop, soft daylight", "a realistic hand picks up the product, gently rolls it between the fingers, then sets it down", "ONE MORE SQUEEZE", "Desk stress, meet CHEEZIE. 🧀 #desksetup #stressrelief #cheezie"),
    ("bright modern living room, warm neutral palette", "two realistic fingers press separate holes in a slow rhythmic ASMR pattern", "TURN SOUND ON", "Soft, squishy, oddly calming. #asmr #oddlysatisfying #cheezie"),
    ("clean studio macro shot on pale yellow background", "a realistic hand makes one deep squeeze, releases, and the cube fully restores its exact shape", "IT ALWAYS BOUNCES BACK", "Proof that bouncing back can be satisfying. 🧀 #squishy #cheezie"),
    ("cozy nightstand with a warm lamp and folded blanket", "a realistic hand performs three gentle taps followed by a slow squeeze", "YOUR NEW RESET BUTTON", "Tiny reset. Maximum satisfaction. #relax #asmr #getcheezie"),
)


NEGATIVE = (
    "cartoon, illustration, CGI look, deformed hand, extra fingers, fused fingers, missing fingers, "
    "warped product, changing number of holes, melting cheese, food, bite marks, text, logo mutation, "
    "camera shake, jump cut, flicker, duplicate object, watermark, subtitles, low resolution"
)


def creative_for(day: date, slot: int) -> Creative:
    if slot not in range(5):
        raise ValueError("slot must be 0..4")
    scene, motion, overlay, caption = SCENES[slot]
    digest = hashlib.sha256(f"{day.isoformat()}:{slot}:CHEEZIE-V2".encode()).hexdigest()
    angle = ["front three-quarter", "low macro", "top-down close", "eye-level", "side macro"][int(digest[:2], 16) % 5]
    prompt = (
        f"Photorealistic vertical smartphone product video, {scene}. {angle} view. "
        "Use the exact yellow CHEEZIE squishy from the reference image; preserve its shape, color, surface texture, "
        "hole layout and proportions throughout. " + motion + ". Natural skin texture and anatomically correct hand. "
        "Stable locked camera, realistic contact deformation, gentle depth of field, premium UGC lighting, no cuts."
    )
    return Creative(slot, prompt, motion, overlay, caption)


def seed_for(day: date, slot: int) -> int:
    return int(hashlib.sha256(f"{day}:{slot}".encode()).hexdigest()[:8], 16)
