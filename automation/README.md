# brianboenk content automation

Fully automatic Instagram content for the brianboenk theme page ("The Data Minute": Power BI, Fabric and
Fabric Apps in 60 seconds), written by Claude, voiced with Brian's own cloned ElevenLabs voice, animated with
the saas-animation skill's render engine, and queued in Buffer. Built from the seven strategy docs of 19 Dec 2026.

```
config/ ──► plan_week.py ──► Claude writes spec.json ──► lint.py ──► ElevenLabs (Brian's voice) ──► voice.py ingest
   ▲            (ideas.csv)      (prompts/write-post.md)                                            │
   │                                                                                                 ▼
scorecard.py ◄── Buffer metrics ◄── Instagram ◄── Buffer create_post ◄── git push (raw URLs) ◄── build.py (reel.mp4 / slides)
```

| Strategy doc | Becomes |
|---|---|
| Launch and growth plan | `config/brand.json` (identity, bio, look, never-list), `RUNBOOK.md` guardrails |
| Niche research and 100 post ideas | `data/ideas.csv` (ranked bank), `config/pillars.json` (categories, shares, series) |
| Competitor analysis | news-first and comment-to-DM rules, `prompts/news-check.md`, idea refills from unanswered questions |
| Viral outlier system | `data/outlier-log.csv`, own-post winners become part 2 ideas in the weekly review |
| Content framework: 3 posts a day | `config/schedule.json` (slots, ramp), `config/hooks.json`, `prompts/write-post.md`, `templates/` |
| Monetization strategy | CTA rules, keyword DM post each week, Weft/ProBI max 1 in 5, disclosure rules |
| Performance system | `pipeline/scorecard.py` (post score, weekly scorecard), monthly review in `RUNBOOK.md` |

## Files
- `RUNBOOK.md`: what the weekly (Thursday) and daily news runs do, step by step.
- `config/`: everything a person may want to change. No code changes needed to change voice, colours, slots, shares.
- `data/`: idea bank and logs the runs read and write.
- `prompts/`: instructions Claude follows to write posts and check news.
- `templates/reel/reel.html`: data-driven 9:16 reel (saas-animation page contract); `STORYBOARD.md` is its approved shot list.
- `templates/carousel/carousel.html`: 1080x1350 slides.
- `pipeline/`: plan, voice, lint, build, Buffer payload, scorecard. `render.mjs` and `contact_sheet.py` come from the saas-animation skill.
- `content/<YYYY-Www>/<day>-<slot>/`: one folder per post (spec, voice, video or slides). `content/_sample/` has two finished examples.

## Run one post by hand
```
python3 pipeline/lint.py content/_sample/auto-date-time
python3 pipeline/build.py content/_sample/auto-date-time      # needs vo.wav + words.json (pipeline/voice.py)
python3 pipeline/buffer_payload.py content/_sample/auto-date-time
```
Needs Node 18+, Python 3 with Pillow, ffmpeg, Chromium (CHROME=... if not found) and Playwright for carousels.
