#!/usr/bin/env python3
"""Weekly scorecard from Buffer per-post metrics (performance system doc).

  python3 pipeline/scorecard.py <metrics.json> --week YYYY-Www

<metrics.json>: the 'edges' list (or the whole answer) of mcp__Buffer__list_posts with includeMetrics true,
for posts sent in the week and at least 3 days old. Writes data/post-metrics.csv rows, appends one row to
data/scorecard.csv and prints winners (top 20%) and underperformers (bottom 20%) by post score:
  post score = shares/1k reach x3 + saves/1k x2 + follows/1k x3 + comments/1k
Metric names differ by Buffer version, so the script looks for several spellings and reports any it misses.
"""
import csv, json, statistics, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEYS = {"reach": ["reach", "impressionsUnique", "uniqueImpressions"], "views": ["views", "plays", "impressions", "videoViews"],
        "shares": ["shares"], "saves": ["saves", "saved"], "comments": ["comments"], "likes": ["likes", "reactions"],
        "follows": ["follows", "followsFromPost"], "watch": ["averageWatchTime", "avgWatchTime", "averageWatchTimeMs"]}


def metric(m, k):
    for name in KEYS[k]:
        if isinstance(m, dict) and name in m and m[name] is not None: return float(m[name])
        if isinstance(m, list):
            for x in m:
                if (x.get("type") or x.get("name") or "").lower() == name.lower(): return float(x.get("value") or 0)
    return None


def main(src, week):
    data = json.loads(Path(src).read_text())
    edges = data.get("edges", data) if isinstance(data, dict) else data
    rows, missing = [], set()
    for e in edges:
        n = e.get("node", e); m = n.get("metrics") or n.get("statistics") or {}
        r = {k: metric(m, k) for k in KEYS}
        for k, v in r.items():
            if v is None: missing.add(k); r[k] = 0.0
        if r["watch"] > 1000: r["watch"] /= 1000.0   # ms -> s
        reach = max(r["reach"], 1)
        per = lambda x: round(x / reach * 1000, 2)
        r.update(id=n["id"], sent=(n.get("sentAt") or n.get("dueAt") or "")[:16], kind=(n.get("assets") or [{}])[0].get("type", ""),
                 text=(n.get("text") or "").split("\n")[0][:70], tags=",".join(t.get("name", "") for t in n.get("tags") or []),
                 shares_k=per(r["shares"]), saves_k=per(r["saves"]), follows_k=per(r["follows"]), comments_k=per(r["comments"]))
        r["score"] = round(r["shares_k"] * 3 + r["saves_k"] * 2 + r["follows_k"] * 3 + r["comments_k"], 2)
        rows.append(r)
    if not rows: sys.exit("no posts in the metrics file")
    rows.sort(key=lambda r: r["score"], reverse=True)
    pm = ROOT / "data/post-metrics.csv"; new = not pm.exists()
    cols = ["week", "id", "sent", "kind", "tags", "text", "reach", "views", "watch", "likes", "comments", "shares", "saves", "follows", "shares_k", "saves_k", "follows_k", "comments_k", "score"]
    with open(pm, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        if new: w.writeheader()
        for r in rows: w.writerow({"week": week, **r})
    reels = [r for r in rows if r["kind"] == "video"] or rows
    tot = lambda k: sum(r[k] for r in rows); reach = max(tot("reach"), 1)
    sc = {"week": week, "posts": len(rows), "median_reel_reach": statistics.median(r["reach"] for r in reels),
          "non_follower_pct": "Insights only", "avg_watch_s": round(statistics.mean(r["watch"] for r in reels), 1),
          "shares_per_1k": round(tot("shares") / reach * 1000, 2), "saves_per_1k": round(tot("saves") / reach * 1000, 2),
          "follows_per_1k": round(tot("follows") / reach * 1000, 2), "repeat": "", "stop": "", "test": ""}
    sf = ROOT / "data/scorecard.csv"; new = not sf.exists()
    with open(sf, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sc.keys()))
        if new: w.writeheader()
        w.writerow(sc)
    k = max(1, len(rows) // 5)
    print(json.dumps({"scorecard": sc, "winners": rows[:k], "underperformers": rows[-k:], "metrics_not_found": sorted(missing)}, indent=1, default=str))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[sys.argv.index("--week") + 1])
