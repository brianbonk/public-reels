#!/usr/bin/env python3
"""Pick next week's posts from the idea bank, following config/schedule.json and config/pillars.json.

  python3 pipeline/plan_week.py [--monday YYYY-MM-DD] [--dry-run]

Writes content/<YYYY-Www>/plan.json and creates one folder per post (e.g. content/2027-W01/mon-share/)
with a stub spec.json that Claude fills in. Marks the chosen ideas as 'planned' in data/ideas.csv.
Default --monday is the next Monday after today (Copenhagen time).
Rules: ramp decides which slots run; each slot has a format and allowed categories; category shares are
kept as quotas for the week (Fabric Apps 20% for the first 8 weeks, then 15%); highest-ranked unused idea
wins; no category twice in one day; at most 1 in 5 posts from real-world cases (Weft/ProBI).
"""
import csv, json, math, sys
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
SCHED = json.loads((ROOT / "config/schedule.json").read_text())
PILL = json.loads((ROOT / "config/pillars.json").read_text())
TZ = ZoneInfo(SCHED["buffer"]["timezone"])
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
SLOT_FORMAT = {"save": {"carousel"}, "share": {"reel"}, "talk": {"reel", "image", "carousel"}}


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def load_ideas():
    with open(ROOT / "data/ideas.csv", newline="") as f:
        return list(csv.DictReader(f))


def save_ideas(rows):
    with open(ROOT / "data/ideas.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)


def main():
    today = datetime.now(TZ).date()
    monday = date.fromisoformat(arg("--monday")) if arg("--monday") else today + timedelta(days=(7 - today.weekday()) % 7 or 7)
    launch = date.fromisoformat(SCHED["ramp"]["launch_week_monday"])
    week_no = (monday - launch).days // 7 + 1
    if week_no < 1: sys.exit(f"{monday} is before launch week {launch}")
    slots = next(r["slots"] for r in SCHED["ramp"]["weeks"] if r["from_week"] <= week_no and (r["to_week"] is None or week_no <= r["to_week"]))
    total = 7 * len(slots)
    shares = {c["id"]: (c.get("share_first_8_weeks", c["share"]) if week_no <= 8 else c["share"]) for c in PILL["categories"]}
    quota = {k: max(1, math.ceil(v * total)) for k, v in shares.items()}
    quota["real-world-cases"] = max(1, int(total * SCHED["weekly_balance"]["weft_or_probi_max_share"] * 0.25))
    ideas = load_ideas(); used = {k: 0 for k in quota}
    iso = monday.isocalendar(); wk = f"{iso[0]}-W{iso[1]:02d}"
    plan = {"week": wk, "week_no": week_no, "monday": monday.isoformat(), "slots": slots, "posts": []}
    by_time = sorted(SCHED["slots"], key=lambda s: s["time"])
    for d in range(7):
        day = monday + timedelta(days=d); day_cats = set()
        for s in by_time:
            if s["id"] not in slots: continue
            fmts = SLOT_FORMAT[s["id"]]
            pick = None
            for strict in (True, False):
                for row in sorted(ideas, key=lambda r: int(r["rank"])):
                    if row["status"] != "new" or row["format"] not in fmts: continue
                    c = row["category"]
                    if strict and (c not in s["categories"] or used[c] >= quota[c] or c in day_cats): continue
                    if not strict and (c in day_cats or used[c] >= quota[c] + 1): continue
                    pick = row; break
                if pick: break
            hh, mm = map(int, s["time"].split(":"))
            due = datetime(day.year, day.month, day.day, hh, mm, tzinfo=TZ).isoformat()
            post = {"folder": f"{wk}/{DAYS[d]}-{s['id']}", "date": day.isoformat(), "slot": s["id"], "due_at": due,
                    "idea_id": pick["idea_id"] if pick else None, "hook": pick["hook"] if pick else None,
                    "category": pick["category"] if pick else None, "format": pick["format"] if pick else sorted(fmts)[0],
                    "series": pick["series"] if pick else "", "trial_reel": False}
            if not pick: post["note"] = "No idea left for this slot: Claude writes a new idea into data/ideas.csv first"
            else:
                pick["status"] = "planned"; pick["used_on"] = day.isoformat(); used[pick["category"]] += 1; day_cats.add(pick["category"])
            plan["posts"].append(post)
    tr = SCHED["trial_reels_per_week_from_week"]
    if week_no >= tr["week"]:
        reels = [p for p in plan["posts"] if p["format"] == "reel" and p["slot"] == "share"][:tr["count"]]
        for p in reels: p["trial_hook_test"] = "also post a trial reel of this idea with the second-best hook, same day 18:30, graduation automatic"
    plan["category_counts"] = {k: v for k, v in used.items() if v}
    if "--dry-run" in sys.argv:
        print(json.dumps(plan, indent=1)); return
    out = ROOT / "content" / wk; out.mkdir(parents=True, exist_ok=True)
    (out / "plan.json").write_text(json.dumps(plan, indent=1))
    for p in plan["posts"]:
        f = ROOT / "content" / p["folder"]; f.mkdir(parents=True, exist_ok=True)
        if not (f / "spec.json").exists():
            (f / "spec.json").write_text(json.dumps({"id": p["folder"], "date": p["date"], "slot": p["slot"], "due_at": p["due_at"],
                "format": p["format"], "idea_id": p["idea_id"], "idea": p["hook"], "category": p["category"], "series": p["series"],
                "status": "stub: Claude writes the script here, see prompts/"}, indent=1))
    save_ideas(ideas)
    print(f"{wk} (week {week_no}): {len(plan['posts'])} posts, slots {slots} -> {out / 'plan.json'}")
    for p in plan["posts"]: print(f"  {p['due_at'][:16]} {p['slot']:5} {p['format']:8} {p['category'] or '-':18} {p['hook'] or p.get('note')}")


if __name__ == "__main__":
    main()
