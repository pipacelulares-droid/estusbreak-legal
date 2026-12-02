#!/usr/bin/env python3
"""Animate the eight curated Estus Evolution stills sequentially; keep partial successes."""
from __future__ import annotations
import json, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ANIMATOR = ROOT / "image-to-video-lab" / "animate_image.py"
OUT = ROOT / "output" / "estus-eight-clips"
DURATION = 4.5
STEPS = 4

SHOTS = [
    {
        "id": "01-dark-souls-1-bonfire",
        "game": "Dark Souls",
        "url": "https://gcdn.picsart.com/cloud-storage/a5e86d76-5dde-49a4-9a3a-eaaa1dad1494.jpg",
        "prompt": "Dark Souls bonfire scene. Animate the flames with clear upward flicker and shifting tongues of fire; glowing embers rise slowly through the air. Preserve the sword, bonfire, surrounding stones, character silhouette, and composition. Warm firelight pulses naturally across nearby surfaces. Fixed camera, one continuous shot, no new objects, no cuts, no text."
    },
    {
        "id": "02-dark-souls-1-estus-flask",
        "game": "Dark Souls",
        "url": "https://gcdn.picsart.com/cloud-storage/557d22f6-88a6-43e7-8b75-2781d0dfc5b8.jpg",
        "prompt": "Dark Souls original amber Estus Flask. Make the amber liquid and warm inner glow visibly shimmer inside the glass while tiny highlights travel across its curved surface. Keep the flask silhouette, stopper, proportions, background, and framing unchanged. Slow deliberate cinematic push-in, physically coherent reflections, no hands or props added, no morphing, no cuts, no text."
    },
    {
        "id": "03-dark-souls-2-majula",
        "game": "Dark Souls II",
        "url": "https://gcdn.picsart.com/cloud-storage/2987a612-afaf-42ad-9eaa-bec0f5a26e38.jpg",
        "prompt": "Majula from Dark Souls II. Animate the sea with clearly visible waves rolling toward the shore, foam advancing and receding, and sunset reflections shimmering across the water. Preserve the buildings, character, horizon, and original composition. A light breeze gently stirs distant foliage. Fixed camera, no zoom, no new objects, no cuts, no text."
    },
    {
        "id": "04-dark-souls-2-estus-flask",
        "game": "Dark Souls II",
        "url": "https://gcdn.picsart.com/cloud-storage/e5a9c5be-04bc-43fd-934f-80c0ccac19eb.jpg",
        "prompt": "Dark Souls II Estus Flask, the healing flask associated with the journey from Majula. Animate a warm amber glow pulsing gently through the flask; liquid highlights shift and glass reflections move naturally. Preserve the exact flask design, silhouette, stopper, colors, and source composition. Slow cinematic push-in, no new props, no hands invented, no morphing, no cuts, no text."
    },
    {
        "id": "05-dark-souls-3-amber-estus",
        "game": "Dark Souls III",
        "url": "https://gcdn.picsart.com/cloud-storage/d571c3cd-cd3a-409b-aa4f-bdd2701f1aa2.jpg",
        "prompt": "Dark Souls III amber Estus Flask. Animate the warm liquid glow with a subtle flowing swirl and moving golden reflections across the glass. Preserve the exact flask shape, stopper, materials, and background. A few faint sparks drift past without obscuring the object. Tight cinematic close-up with a very slow push-in, no new objects, no text, no cuts."
    },
    {
        "id": "06-dark-souls-3-ashen-estus",
        "game": "Dark Souls III",
        "url": "https://gcdn.picsart.com/cloud-storage/d2c1f34b-e990-40d1-bd6f-fcd2701f1aa2.jpg",
        "prompt": "Dark Souls III Ashen Estus Flask. Animate cool blue energy and liquid highlights moving gently within the flask; faint blue reflections shimmer over its surface. Preserve the exact flask silhouette, stopper, color identity, and source composition. Slow controlled camera push-in, restrained particles, no amber recoloring, no new props, no morphing, no cuts, no text."
    },
    {
        "id": "07-elden-ring-crimson-tears",
        "game": "Elden Ring",
        "url": "https://gcdn.picsart.com/cloud-storage/f71ff0e4-ad29-4cdc-a9eb-58fe5c8348e9.jpg",
        "prompt": "Elden Ring Flask of Crimson Tears. Animate the crimson liquid glow and golden highlights moving softly through the glass; warm light flickers across the flask edges. Preserve the flask's exact design, color, proportions, and setting. Slow cinematic push-in, elegant restrained particles, no new props, no morphing, no cuts, no text."
    },
    {
        "id": "08-elden-ring-two-flasks",
        "game": "Elden Ring",
        "url": "https://gcdn.picsart.com/cloud-storage/2badcc7d-a8fe-4e7a-becf-7ac16adec627.jpg",
        "prompt": "Elden Ring healing flasks. Animate the crimson and cerulean liquid highlights with distinct warm red-gold and cool blue reflections, keeping both flask designs separate and unchanged. Gentle atmospheric motes drift in the background. Preserve framing and object spacing; slow cinematic push-in, no merging, no recoloring, no new objects, no cuts, no text."
    },
]

def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    results = []
    for index, shot in enumerate(SHOTS, start=1):
        target = OUT / f"{shot['id']}.mp4"
        print(f"[{index}/{len(SHOTS)}] {shot['game']} — {shot['id']}", flush=True)
        cmd = [
            sys.executable, str(ANIMATOR),
            "--image-url", shot["url"],
            "--prompt", shot["prompt"],
            "--duration", str(DURATION),
            "--steps", str(STEPS),
            "--output", str(target),
        ]
        started = time.time()
        try:
            run = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, timeout=900)
            print(run.stdout, flush=True)
            if run.stderr:
                print(run.stderr[-2500:], file=sys.stderr, flush=True)
            ok = run.returncode == 0 and target.is_file() and target.stat().st_size > 10000
            results.append({
                "id": shot["id"], "game": shot["game"], "ok": ok,
                "file": str(target.relative_to(ROOT)) if ok else None,
                "elapsed_wall_seconds": round(time.time() - started, 1),
                "returncode": run.returncode,
                "error_tail": "" if ok else (run.stderr or run.stdout)[-1800:],
            })
        except Exception as exc:
            results.append({
                "id": shot["id"], "game": shot["game"], "ok": False,
                "file": None, "elapsed_wall_seconds": round(time.time() - started, 1),
                "error_tail": str(exc),
            })
        (OUT / "batch-summary.json").write_text(
            json.dumps({"duration_seconds_requested": DURATION, "steps": STEPS,
                        "results": results}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        if index < len(SHOTS):
            time.sleep(2)
    successes = sum(1 for item in results if item["ok"])
    print(f"BATCH_FINISHED={successes}/{len(SHOTS)}", flush=True)
    return 0 if successes else 1

if __name__ == "__main__":
    raise SystemExit(main())
