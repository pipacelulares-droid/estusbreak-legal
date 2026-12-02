#!/usr/bin/env python3
"""Animate the three Kindle Bonfires short images sequentially with Wan 2.2."""
from __future__ import annotations
import os
import subprocess
import sys
import time
from pathlib import Path

OUT = Path("output/kindle-bonfires-01")
PYTHON = sys.executable

SCENES = [
    {
        "file": "Gemini_Generated_Image_1yizge1yizge1yiz.jpeg",
        "url": "https://raw.githubusercontent.com/pipacelulares-droid/estus-break/experimental/estus-evolution-short/projects/kindle-bonfires-01/assets/images/Gemini_Generated_Image_1yizge1yizge1yiz.jpeg?token=CWBR3GW3GFP32EV5WRLE4XDLCCQRLAA",
        "name": "scene-01-bonfire-before.mp4",
        "prompt": (
            "Animate this original Dark Souls 1 PlayStation 3 gameplay screenshot with extremely subtle, "
            "authentic in-game motion. Preserve the exact knight, armor, bonfire, architecture, framing, "
            "and every HUD element. The small bonfire flame flickers naturally, a few tiny embers drift "
            "upward, and the warm light gently fluctuates on nearby stones. The knight remains almost "
            "completely still in an idle gameplay stance. Add only a very slow, barely perceptible "
            "gameplay-camera drift forward. Keep all interface graphics and text perfectly stable and "
            "legible. No new objects, no character morphing, no camera cuts, no dramatic zoom, no new text."
        ),
    },
    {
        "file": "Gemini_Generated_Image_2rra3o2rra3o2rra.jpeg",
        "url": "https://raw.githubusercontent.com/pipacelulares-droid/estus-break/experimental/estus-evolution-short/projects/kindle-bonfires-01/assets/images/Gemini_Generated_Image_2rra3o2rra3o2rra.jpeg?token=CWBR3GQICVKRPTDCCFESLKLLCCQRLAA",
        "name": "scene-02-kindling.mp4",
        "prompt": (
            "Animate this original Dark Souls 1 PlayStation 3 gameplay screenshot. Preserve the knight, "
            "bonfire, menu, architecture, camera composition, and original HUD exactly. Create a restrained "
            "kindling moment: the bonfire flame gradually grows slightly brighter and fuller, a few sparks "
            "rise, and warm firelight softly pulses across the nearby stones and armor. Keep the knight's "
            "pose and the in-game menu stable. The highlighted Kindle option and all menu lettering must "
            "remain perfectly unchanged, sharp, and readable throughout. Subtle natural flame movement only; "
            "no magical explosion, no hand gestures, no new props, no text changes, no cuts, no morphing."
        ),
    },
    {
        "file": "Gemini_Generated_Image_cahjltcahjltcahj.jpeg",
        "url": "https://raw.githubusercontent.com/pipacelulares-droid/estus-break/experimental/estus-evolution-short/projects/kindle-bonfires-01/assets/images/Gemini_Generated_Image_cahjltcahjltcahj.jpeg?token=CWBR3GTRDTZZHMEQNLD3IITLCCQRLAA",
        "name": "scene-03-you-died.mp4",
        "prompt": (
            "Animate this humorous Dark Souls 1 PlayStation 3 death-screen meme image. Preserve the exact "
            "fallen knight, bonfire, composition, and especially the iconic red words YOU DIED. The text "
            "must remain absolutely fixed, unchanged, crisp, and fully legible for the entire clip; do not "
            "redraw, distort, animate, or replace any letters. Add only subtle atmospheric motion behind "
            "the text: a faint bonfire flicker, a few tiny embers, and very gentle drifting smoke near the "
            "ground. Keep the fallen knight completely motionless, as in the game's death screen. The joke "
            "depends on the static YOU DIED message. No camera movement, no new text, no extra characters, "
            "no morphing, no cuts, no exaggerated effects."
        ),
    },
]

def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    failures = []
    for index, scene in enumerate(SCENES, 1):
        url = scene["url"]
        target = OUT / scene["name"]
        print(f"SCENE {index}/3: {scene['file']} -> {target}", flush=True)
        cmd = [
            PYTHON, "image-to-video-lab/animate_image.py",
            "--image-url", url,
            "--prompt", scene["prompt"],
            "--duration", "4.5",
            "--steps", "4",
            "--output", str(target),
        ]
        succeeded = False
        for attempt in range(1, 3):
            if target.exists():
                target.unlink()
            print(f"ATTEMPT={attempt}/2", flush=True)
            result = subprocess.run(cmd, check=False)
            if result.returncode == 0 and target.exists() and target.stat().st_size >= 10000:
                succeeded = True
                break
            if attempt < 2:
                print("Retrying once after transient Wan Space error...", flush=True)
                time.sleep(5)
        if not succeeded:
            failures.append(scene["name"])
            print(f"SCENE_FAILED={scene['name']}", flush=True)
        else:
            print(f"SCENE_READY={target} SIZE={target.stat().st_size}", flush=True)
    summary = OUT / "batch-summary.txt"
    summary.write_text(
        "Kindle Bonfires 01 — Wan 2.2 results\n"
        + "".join(f"{s['name']}: {'FAILED' if s['name'] in failures else 'OK'}\n" for s in SCENES),
        encoding="utf-8",
    )
    print(f"FAILED_COUNT={len(failures)}", flush=True)
    return 1 if failures else 0

if __name__ == "__main__":
    raise SystemExit(main())

# Trigger dedicated workflow after registering its workflow definition.

# Trigger after workflow commit; source URLs use the immutable upload commit.
