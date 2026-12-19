#!/usr/bin/env python3
"""Render one post folder to the files Buffer needs.

  python3 pipeline/build.py <post_dir> [--stills]

reel     -> reel.mp4 (1080x1920, 25 fps, H.264 + AAC, voice from vo.wav), cover.jpg, sheet.jpg (review stills)
carousel -> slide-01.png ... (1080x1350)
image    -> slide-01.png
--stills only renders the review sheet, for checking a reel before the voice exists.
Uses the saas-animation render script (pipeline/render.mjs) and headless Chrome/Chromium.
"""
import glob, json, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def chrome_env():
    env = dict(os.environ)
    if "CHROME" not in env:
        for p in ["/usr/bin/google-chrome", "/usr/bin/chromium", *sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))]:
            if os.path.exists(p): env["CHROME"] = p; break
    return env


def rel_query(post: Path):
    return "post=" + os.path.relpath(post.resolve(), ROOT / "templates/reel")


def run(args):
    subprocess.run(args, check=True, cwd=ROOT, env=chrome_env())


def reel(post: Path, stills_only=False):
    q = rel_query(post)
    words = json.loads((post / "words.json").read_text()) if (post / "words.json").exists() else None
    end = (words[-1]["end"] if words else 20) + 1.9
    ts = [round(x, 2) for x in [0.25, 1.2] + [end * k / 10 for k in range(2, 10)] + [end - 0.4]]
    tmp = post / ".stills"
    run(["node", "pipeline/render.mjs", "stills", "templates/reel/reel.html", str(tmp), *map(str, ts), "--root", ".", "--query", q])
    from PIL import Image
    ims = [Image.open(p) for p in sorted(tmp.glob("*.jpg"), key=lambda p: float(p.stem))]
    w, h = 270, 480
    sheet = Image.new("RGB", (w * 6, h * ((len(ims) + 5) // 6)), "black")
    for i, im in enumerate(ims): sheet.paste(im.resize((w, h)), ((i % 6) * w, (i // 6) * h))
    sheet.save(post / "sheet.jpg", quality=85)
    ims[1].convert("RGB").save(post / "cover.jpg", quality=92)   # the hook frame is the cover
    for p in tmp.glob("*"): p.unlink()
    tmp.rmdir()
    if stills_only: return
    if not (post / "vo.wav").exists(): sys.exit("no vo.wav: run pipeline/voice.py first")
    silent = post / "reel.silent.mp4"
    run(["node", "pipeline/render.mjs", "video", "templates/reel/reel.html", str(silent), "--fps", "25", "--scale", "1", "--root", ".", "--query", q])
    # voice + 0.25 s lead-in-free mix, padded with silence to the video length
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(post / "vo.wav"),
                    "-filter_complex", "[1:a]apad[a]", "-map", "0:v", "-map", "[a]", "-shortest",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                    "-c:a", "aac", "-b:a", "192k", str(post / "reel.mp4")], check=True)
    silent.unlink()
    print(f"ok: {post / 'reel.mp4'}")


def slides(post: Path):
    spec = json.loads((post / "spec.json").read_text())
    n = len(spec.get("carousel", {}).get("slides", [])) or 1
    run(["node", "pipeline/render_slides.mjs", str(post.resolve()), str(n)])
    print(f"ok: {n} slides")


if __name__ == "__main__":
    post = Path(sys.argv[1])
    spec = json.loads((post / "spec.json").read_text())
    if spec["format"] == "reel": reel(post, "--stills" in sys.argv)
    else: slides(post)
