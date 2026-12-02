#!/usr/bin/env python3
"""Build a vertical Dark Souls II micro-short from one Wan clip and stills."""
from pathlib import Path
from urllib.request import Request, urlopen
import subprocess

OUT=Path("output/dark-souls-ii-majula-short.mp4")
ASSETS=Path("assets")
ASSETS.mkdir(parents=True,exist_ok=True)
SOURCES={
 "majula.jpg":"https://gcdn.picsart.com/cloud-storage/2987a612-afaf-42ad-9eaa-bec0f5a26e38.jpg",
 "shard.jpg":"https://gcdn.picsart.com/cloud-storage/e5a9c5be-04bc-43fd-934f-80c0ccac19eb.jpg",
}
MUSIC_URL="https://raw.githubusercontent.com/pipacelulares-droid/estus-break/main/Rapid%20Unscheduled%20Disassembly%20-%20The%20Grey%20Room%20_%20Density%20%26%20Time.mp3"

def get(url,path):
    if not path.exists() or path.stat().st_size<10000:
        req=Request(url,headers={"User-Agent":"EstusBreak/1.0"})
        with urlopen(req,timeout=90) as r: path.write_bytes(r.read())
    if path.stat().st_size<10000: raise RuntimeError(f"Asset download failed: {path}")

def main():
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument("--wan",required=True)
    ap.add_argument("--output",type=Path,default=OUT)
    a=ap.parse_args()
    wan=Path(a.wan)
    if not wan.is_file(): raise FileNotFoundError(wan)
    for n,u in SOURCES.items(): get(u,ASSETS/n)
    music=ASSETS/"soundtrack.mp3"; get(MUSIC_URL,music)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    # 2s Wan motion + 3 x 3s still-image beats. Each still gets a restrained push-in.
    inputs=["-i",str(wan)]
    for n in ("majula.jpg","shard.jpg","majula.jpg"): inputs += ["-loop","1","-t","3","-i",str(ASSETS/n)]
    inputs += ["-stream_loop","-1","-i",str(music)]
    font="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    filters=[]
    filters.append(f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,drawtext=fontfile='{font}':text='DARK SOULS II':fontcolor=white:fontsize=58:borderw=4:bordercolor=black@0.9:x=(w-text_w)/2:y=90,setsar=1,trim=duration=2,setpts=PTS-STARTPTS[v0]")
    labels=[]
    captions=["MAJULA","THE LAST QUIET PLACE","LIGHT YOUR WAY","DARK SOULS II"]
    for i,cap in enumerate(captions,1):
        lab=f"v{i}"; labels.append(f"[{lab}]")
        filters.append(
          f"[{i}:v]scale=1160:2062:force_original_aspect_ratio=increase,crop=1080:1920,"
          f"zoompan=z='min(1.0+0.0009*on,1.045)':d=1:s=1080x1920:fps=30,"
          f"drawtext=fontfile='{font}':text='{cap}':fontcolor=white:fontsize=64:"
          f"borderw=4:bordercolor=black@0.85:box=1:boxcolor=black@0.35:boxborderw=22:"
          f"x=(w-text_w)/2:y=150,drawtext=fontfile='{font}':text='DARK SOULS II':fontcolor=white:fontsize=58:borderw=4:bordercolor=black@0.9:x=(w-text_w)/2:y=90,setsar=1,format=yuv420p,trim=duration=3,setpts=PTS-STARTPTS[{lab}]"
        )
    filters.append("[v0]"+ "".join(labels) + "concat=n=4:v=1:a=0[v]")
    filters.append("[4:a]atrim=0:11,asetpts=PTS-STARTPTS,volume=0.75,afade=t=out:st=10.5:d=0.5[a]")
    cmd=["ffmpeg","-hide_banner","-y",*inputs,"-filter_complex",";".join(filters),
         "-map","[v]","-map","[a]","-t","11","-r","30","-c:v","libx264","-preset","veryfast",
         "-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",str(a.output)]
    subprocess.run(cmd,check=True)
    probe=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration:stream=width,height,codec_name","-of","default=noprint_wrappers=1",str(a.output)],text=True)
    print(probe)
    print(f"SHORT_READY={a.output}")
if __name__=="__main__": main()
