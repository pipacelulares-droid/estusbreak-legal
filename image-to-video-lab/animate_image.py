#!/usr/bin/env python3
"""Generate a short image-to-video clip through a public Hugging Face Gradio Space."""
from __future__ import annotations
import argparse, json, mimetypes, os, sys
from pathlib import Path
from urllib.request import Request, urlopen
import requests

SPACE = os.environ.get("HF_SPACE_BASE", "https://cbensimon-wan2-2-fp8da-aoti-preview2.hf.space").rstrip("/")
FN_NAME = os.environ.get("HF_FN_NAME", "generate_video")
NEGATIVE = ("色调艳丽, 过曝, 静态, 细节模糊不清, 字幕, 风格, 作品, 画作, 画面, 静止, 整体发灰, "
"最差质量, 低质量, JPEG压缩残留, 丑陋的, 残缺的, 多余的手指, 画得不好的手部, 画得不好的脸部, "
"畸形的, 毁容的, 形态畸形的肢体, 手指融合, 静止不动的画面, 杂乱的背景, 三条腿, 背景人很多, 倒着走")

def parse_sse(response):
    name, data = "message", []
    for raw in response.iter_lines(decode_unicode=True):
        if raw is None: continue
        line = raw.strip()
        if not line:
            if data: yield name, "\n".join(data)
            name, data = "message", []
        elif line.startswith("event:"): name = line[6:].strip()
        elif line.startswith("data:"): data.append(line[5:].strip())
    if data: yield name, "\n".join(data)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image-url", required=True)
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--duration", type=float, default=2.0)
    ap.add_argument("--steps", type=int, default=4)
    ap.add_argument("--output", type=Path, default=Path("output/estus-i2v-test.mp4"))
    a = ap.parse_args()
    local = Path("input-image")
    try:
        headers = {"User-Agent":"EstusBreak-I2V-Lab/0.1"}
        if "api.github.com/repos/" in a.image_url and "/contents/" in a.image_url:
            headers["Accept"] = "application/vnd.github.raw"
        req = Request(a.image_url, headers=headers)
        with urlopen(req, timeout=60) as r: local.write_bytes(r.read())
        if local.stat().st_size < 10000 or local.stat().st_size > 8*1024*1024:
            raise RuntimeError("Input image must be between 10 KB and 8 MB.")
        mime = mimetypes.guess_type(local.name)[0] or "image/jpeg"
        with local.open("rb") as f:
            up = requests.post(f"{SPACE}/gradio_api/upload", files={"files":(local.name,f,mime)}, timeout=120)
        up.raise_for_status()
        paths = up.json()
        if not isinstance(paths,list) or not paths: raise RuntimeError(f"Unexpected upload response: {paths!r}")
        image = {"path":paths[0],"url":f"{SPACE}/gradio_api/file={paths[0]}","orig_name":local.name,
                 "size":None,"mime_type":None,"meta":{"_type":"gradio.FileData"}}
        data = [image,None,a.prompt,max(1,min(12,a.steps)),NEGATIVE,max(.5,min(4.5,a.duration)),
                1,1,42,True,6,"UniPCMultistep",3.0,16,False,True]
        job = requests.post(f"{SPACE}/gradio_api/call/{FN_NAME}",json={"data":data},timeout=120)
        job.raise_for_status()
        event_id = job.json().get("event_id")
        if not event_id: raise RuntimeError(f"No event_id returned: {job.text[:400]}")
        print(f"Queued on shared HF GPU: {event_id}",flush=True)
        with requests.get(f"{SPACE}/gradio_api/call/{FN_NAME}/{event_id}",
                          headers={"Accept":"text/event-stream"},stream=True,timeout=(30,600)) as stream:
            stream.raise_for_status()
            stream.encoding = "utf-8"
            for event,payload in parse_sse(stream):
                if event == "error": raise RuntimeError(f"Space error: {payload}")
                if event != "complete": continue
                result=json.loads(payload)
                first=result[0] if isinstance(result,list) and result else None
                if isinstance(first,dict):
                    url=first.get("url") or (f"{SPACE}/gradio_api/file={first['path']}" if first.get("path") else None)
                elif isinstance(first,str): url=f"{SPACE}/gradio_api/file={first}"
                else: url=None
                if not url: raise RuntimeError(f"No video URL in result: {payload[:400]}")
                a.output.parent.mkdir(parents=True,exist_ok=True)
                video=requests.get(url,timeout=180); video.raise_for_status()
                a.output.write_bytes(video.content)
                if a.output.stat().st_size < 10000: raise RuntimeError("Generated MP4 is unexpectedly small.")
                print(f"VIDEO_READY={a.output}",flush=True)
                return 0
        raise RuntimeError("SSE stream closed before a completed video was returned.")
    finally:
        local.unlink(missing_ok=True)

if __name__ == "__main__":
    try: raise SystemExit(main())
    except Exception as e:
        print(f"GENERATION_FAILED: {e}",file=sys.stderr)
        raise
