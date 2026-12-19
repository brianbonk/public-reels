#!/usr/bin/env python3
"""Print the Buffer calls for one rendered post folder (after the media is pushed to GitHub).

  python3 pipeline/buffer_payload.py <post_dir>

Output JSON: {"uploads": [{"url": ..., "name": ...}], "create_post": {...}} where create_post has
'assets' with placeholders ASSET_1, ASSET_2 ... Claude calls mcp__Buffer__upload_asset for each upload
(organizationId from config), swaps the returned ids in, then calls mcp__Buffer__create_post.
The raw.githubusercontent.com URL only works once the commit with the media is on the branch in
config/schedule.json media_base_url, so commit and push before uploading.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHED = json.loads((ROOT / "config/schedule.json").read_text())
BRAND = json.loads((ROOT / "config/brand.json").read_text())


def main(post: Path):
    spec = json.loads((post / "spec.json").read_text())
    rel = post.resolve().relative_to((ROOT / "content").resolve()).as_posix()
    base = SCHED["buffer"]["media_base_url"] + rel + "/"
    text = spec["caption"].rstrip() + "\n" + " ".join(spec.get("hashtags", []))
    ig = {"type": "reel" if spec["format"] == "reel" else "post", "shouldShareToFeed": True}
    if spec["format"] == "reel" and BRAND["voice"].get("ai_label"): ig["isAiGenerated"] = True
    if spec.get("trial_reel"): ig["trialReelGraduationStrategy"] = "automatic"
    if spec["format"] == "reel":
        uploads = [{"url": base + "reel.mp4", "name": f"{rel.replace('/', '-')}.mp4"}]
        assets = [{"video": {"id": "ASSET_1", "metadata": {"thumbnailOffset": 1200}}}]
    else:
        slides = sorted(post.glob("slide-*.png"))
        if not slides: sys.exit("no slides rendered")
        uploads = [{"url": base + s.name, "name": f"{rel.replace('/', '-')}-{s.name}"} for s in slides]
        alts = [(sl.get("title") or "").replace("*", "") for sl in spec.get("carousel", {}).get("slides", [])] or [spec.get("cover_text", "")]
        assets = [{"image": {"id": f"ASSET_{i + 1}", "metadata": {"altText": (alts[i] if i < len(alts) else "")[:200] or f"Slide {i + 1}"}}} for i in range(len(slides))]
    create = {"channelId": SCHED["buffer"]["channel_id"], "schedulingType": SCHED["buffer"]["scheduling_type"],
              "mode": "customScheduled", "dueAt": spec.get("due_at") or sys.exit("spec has no due_at"), "text": text, "assets": assets,
              "metadata": {"instagram": ig}, "_tag_names_to_resolve_into_tagIds": spec.get("tags", [])}
    print(json.dumps({"organizationId": SCHED["buffer"]["organization_id"], "uploads": uploads, "create_post": create}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
