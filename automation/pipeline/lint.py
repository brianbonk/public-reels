#!/usr/bin/env python3
"""Automatic pre-post checklist (content framework doc) for one post folder.

  python3 pipeline/lint.py <post_dir> [<post_dir> ...]

Exit code 1 if any post has an ERROR. WARN lines are fixed when cheap, otherwise noted in the run report.
Checks the spec; after rendering it also checks the files (length, size, resolution).
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRAND = json.loads((ROOT / "config/brand.json").read_text())
PILLARS = json.loads((ROOT / "config/pillars.json").read_text())
CATS = {c["id"] for c in PILLARS["categories"]}
SERIES = {s["id"] for s in PILLARS["series"]}
VIS = {"title", "callout", "toggle", "code", "steps", "compare", "bars", "checklist", "verdict", "chat", "endcard"}
BANNED = [r"follow for more\b", r"\blike (this|the) post\b", r"\bguarantee", r"\bhey guys\b"]


def words(s): return len((s or "").split())


def probe(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height,codec_type",
                          "-of", "json", str(f)], capture_output=True, text=True).stdout
    return json.loads(out or "{}")


def lint(post: Path):
    E, W = [], []
    spec = json.loads((post / "spec.json").read_text())
    fmt = spec.get("format")
    if spec.get("category") not in CATS: E.append(f"unknown category {spec.get('category')!r}")
    if spec.get("series") and spec["series"] not in SERIES: E.append(f"unknown series {spec['series']!r}")
    if fmt not in {"reel", "carousel", "image"}: E.append(f"format must be reel, carousel or image, not {fmt!r}")
    cap = spec.get("caption", "")
    first = cap.split("\n")[0]
    if not cap: E.append("no caption")
    if words(first) > 14: W.append("caption line 1 should be a short keyword-rich promise")
    if not re.search(r"power bi|fabric|dax|excel|power query|copilot", first, re.I): W.append("caption line 1 has no searchable keyword")
    if "?" not in cap: W.append("caption has no question for comments")
    for b in BANNED:
        if re.search(b, cap, re.I): E.append(f"caption uses a banned phrase: {b}")
    tags = spec.get("hashtags", [])
    if len(tags) > PILLARS["hashtags"]["max"]: E.append("more than 5 hashtags")
    if not spec.get("facts") and spec.get("category") in {"news-ship-or-skip", "fabric-apps"}:
        E.append("news and Fabric Apps posts need facts[] with a Microsoft source URL")
    for f in spec.get("facts", []):
        if not re.match(r"https://(learn\.microsoft\.com|blog\.fabric\.microsoft\.com|powerbi\.microsoft\.com|www\.microsoft\.com|techcommunity\.microsoft\.com|azure\.microsoft\.com|community\.fabric\.microsoft\.com|github\.com/microsoft)", f.get("source", "")):
            W.append(f"fact source is not a Microsoft page: {f.get('source')}")
    if fmt == "reel":
        beats = spec["reel"]["beats"]
        if beats[0]["kind"] != "hook": E.append("first beat must be the hook")
        hook = beats[0].get("screen") or beats[0]["vo"]
        if words(hook) >= 12: E.append(f"hook has {words(hook)} words, must be under 12")
        if not re.search(r"power bi|fabric|dax|excel|copilot|report|dashboard|analyst|BI\b|model|app", " ".join(hook.split()[:8]), re.I):
            W.append("hook does not name the tool or audience in the first words")
        total = sum(words(b["vo"]) for b in beats)
        secs = total / BRAND["voice"]["words_per_second"]
        if secs > 45: E.append(f"script is about {secs:.0f}s of voice; keep reels at 20 to 45s")
        if secs < 12: W.append(f"script is only about {secs:.0f}s")
        pay = next((i for i, b in enumerate(beats) if b["kind"] in ("step", "payoff", "proof", "verdict")), None)
        wj = post / "words.json"
        if pay is None: E.append("no payoff beat")
        else:
            n_before = sum(words(b["vo"]) for b in beats[:pay])
            if wj.exists():  # measured on the real take
                ws = json.loads(wj.read_text()); t_pay = ws[n_before]["start"] if n_before < len(ws) else 99
            else:
                t_pay = n_before / BRAND["voice"]["words_per_second"]
            if t_pay > 6.5: E.append(f"payoff starts at {t_pay:.1f}s, must start before second 6; cut the hook or stakes")
        if beats[-1]["kind"] not in ("send", "verdict", "cta"): W.append("last beat should be a send line or verdict")
        for b in beats:
            v = (b.get("visual") or {}).get("type", "title")
            if v not in VIS: E.append(f"beat {b['kind']}: unknown visual {v!r}")
            if b.get("screen") and words(b["screen"]) > 10: W.append(f"on-screen text over 10 words: {b['screen']!r}")
            for it in (b.get("visual") or {}).get("items", []):
                if len(it) > 48: W.append(f"list item over 48 characters will not fit: {it!r}")
        mp4 = post / "reel.mp4"
        if mp4.exists():
            p = probe(mp4); d = float(p.get("format", {}).get("duration", 0))
            v = [s for s in p.get("streams", []) if s.get("codec_type") == "video"]
            a = [s for s in p.get("streams", []) if s.get("codec_type") == "audio"]
            if not a: E.append("reel.mp4 has no audio track")
            if v and (v[0]["width"], v[0]["height"]) != (1080, 1920): E.append(f"reel.mp4 is {v[0]['width']}x{v[0]['height']}, needs 1080x1920")
            if not 8 <= d <= 90: E.append(f"reel.mp4 is {d:.1f}s")
            if mp4.stat().st_size > 95 * 1024 * 1024: E.append("reel.mp4 over 95 MB (Buffer limit 100 MB)")
    if fmt == "carousel":
        slides = spec.get("carousel", {}).get("slides", [])
        if not 5 <= len(slides) <= 10: E.append(f"carousel has {len(slides)} slides; use 7 to 10")
        for i, s in enumerate(slides):
            n = words(s.get("title")) + words(s.get("body"))
            if n > 30: W.append(f"slide {i + 1} has {n} words; keep under about 25")
        if len(slides) > 1 and not slides[1].get("title"): E.append("slide 2 must work as a second hook")
        if words(slides[0].get("title") if slides else "") > 8: W.append("cover title over 7 words")
    return E, W


if __name__ == "__main__":
    bad = 0
    for p in sys.argv[1:]:
        E, W = lint(Path(p))
        print(f"{'FAIL' if E else 'ok  '} {p}")
        for e in E: print(f"  ERROR {e}")
        for w in W: print(f"  WARN  {w}")
        bad += bool(E)
    sys.exit(1 if bad else 0)
