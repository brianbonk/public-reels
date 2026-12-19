#!/usr/bin/env python3
"""Voiceover helper for the brianboenk automation.

The voice itself is made by Claude with the ElevenLabs connector (creative_generate_speech with the
voice in config/brand.json), because the cloud session has no ElevenLabs API key. This script does the
two local halves:

  python3 pipeline/voice.py text   <post_dir>                  # prints the exact text to send to ElevenLabs
  python3 pipeline/voice.py ingest <post_dir> <status.json>     # after the run: saves vo.mp3, vo.wav, words.json

<status.json> is either the JSON creative_get_flow_run_status returned, or the compact form
{"url": media[0].url, "words": [[text, start, end], ...]} copied from it.
words.json is what the reel page uses to time beats and captions. The script checks that the spoken
words match the script word count, so a beat can never drift off its line.
"""
import json, re, subprocess, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRAND = json.loads((ROOT / "config/brand.json").read_text())


def speakable(text: str) -> str:
    for k, v in BRAND["voice"]["pronunciation"].items():
        text = text.replace(k, v)
    return re.sub(r"\s+", " ", text).strip()


def script_words(spec):
    return [w for b in spec["reel"]["beats"] for w in b["vo"].split()]


def cmd_text(post: Path):
    spec = json.loads((post / "spec.json").read_text())
    for b in spec["reel"]["beats"]:
        if b["vo"] != speakable(b["vo"]):
            sys.exit(f"Beat '{b['kind']}' still has a word the voice misreads: {b['vo']!r}. "
                     f"Write it as: {speakable(b['vo'])!r}")
    print(" ".join(b["vo"] for b in spec["reel"]["beats"]))


def cmd_ingest(post: Path, status_file: Path):
    st = json.loads(status_file.read_text())
    if "url" in st:  # compact form: {"url": media[0].url, "words": [[text, start, end], ...]}
        url, words = st["url"], [{"text": w[0], "start": w[1], "end": w[2]} if isinstance(w, list) else w for w in st["words"]]
    else:            # the full creative_get_flow_run_status answer
        gen = (st.get("media") or [None])[0]
        url = (gen or {}).get("url") or st["generation_links"][0]["download_url"]
        words = (gen or {}).get("words") or []
    mp3 = post / "vo.mp3"
    with urllib.request.urlopen(url) as r:
        mp3.write_bytes(r.read())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", str(post / "vo.wav")], check=True)
    spoken = [w for w in words if w.get("type", "word") == "word"]
    spec = json.loads((post / "spec.json").read_text())
    expected = len(script_words(spec))
    (post / "words.json").write_text(json.dumps(spoken, indent=1))
    if len(spoken) != expected:
        sys.exit(f"WARNING words: ElevenLabs returned {len(spoken)} words, script has {expected}. "
                 "Beat timing would drift. Rewrite numbers and symbols as words and regenerate.")
    print(f"ok: {mp3.name}, vo.wav, words.json ({len(spoken)} words, {spoken[-1]['end']:.1f}s)")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    {"text": lambda: cmd_text(Path(sys.argv[2])),
     "ingest": lambda: cmd_ingest(Path(sys.argv[2]), Path(sys.argv[3]))}[sys.argv[1]]()
