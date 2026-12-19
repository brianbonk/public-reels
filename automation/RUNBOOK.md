# Runbook: fully automatic content for brianboenk

This is what the scheduled Claude runs do. Nobody approves individual posts: quality is protected by the
config files, the pre-approved storyboard (`templates/reel/STORYBOARD.md`), fact checks and `pipeline/lint.py`.
Brian can stop anything in Buffer up to the minute it posts (everything is queued at least 4 days ahead).

Tools a run needs: this repo (push access to `master`, because Buffer pulls media from raw.githubusercontent.com),
the Buffer connector, the ElevenLabs connector, web search/fetch, Node, Python, ffmpeg, Chromium.

## Weekly run (Thursday 07:00 Copenhagen) — produces next Monday to Sunday

### 1. Review the week that ended (15 min)
1. `mcp__Buffer__list_posts` for channel brianboenk, status sent, dueAt from 10 days ago to 3 days ago,
   `includeMetrics: true`. Save the answer to `data/raw/metrics-<week>.json`.
2. `python3 pipeline/scorecard.py data/raw/metrics-<week>.json --week <week>`.
3. In `data/scorecard.csv` fill repeat / stop / test for that row (one each, from the winners and the diagnosis
   table in the performance doc: low reach -> topic/keywords; leave before 3 s -> hook; good watch but no shares ->
   send line; etc.).
4. Update `data/ideas.csv`: posts in the top 20% get status `winner` and a new row "part 2" idea at rank 1 to 5;
   bottom 20% `loser`. A hook type or category that loses twice in a month moves down 20 ranks for its unused ideas.
5. First run of each month also: the monthly review from the performance doc (pattern table by category,
   format, hook type; shift the category shares in `config/pillars.json` by at most 10 points; note why in
   `data/changes.md`).

### 2. Plan (5 min)
1. Keep the idea bank full: if fewer than 30 ideas have status `new`, add 20 new ones at the bottom
   (same columns), drawn from winners, the 15 unanswered audience questions in the competitor doc, and the news
   log. Fabric Apps keeps 15 to 20% of ideas.
2. `python3 pipeline/plan_week.py` (next Monday). Check the printed plan against the weekly balance in
   `config/schedule.json` (one keyword DM post, at least 2 Excel bridge posts, Weft/ProBI at most 1 in 5).

### 3. Write (per post)
Follow `prompts/write-post.md` for every stub in `content/<week>/*/spec.json`. Run
`python3 pipeline/lint.py content/<week>/*` until every post passes (ERRORs block; WARNs are fixed when cheap).

### 4. Voice (reels only)
For each reel: `python3 pipeline/voice.py text <post>` gives the exact text. Generate with
`mcp__ElevenLabs__creative_generate_speech`: voice_id and model_id from `config/brand.json`, `generations_count: 1`,
one shared flow per week (create it with the first call, pass its flow_id to the rest). Poll
`creative_get_flow_run_status` until done, then write `{"url": media[0].url, "words": [[text,start,end],...]}` to
`<post>/voice.json` and run `python3 pipeline/voice.py ingest <post> <post>/voice.json`.
If the word count check fails, fix the script wording (symbols, numbers) and generate again (one retry only).
Before the first reel of the run, call `account_get_usage`: a week of 14 reels uses about 6,000 characters.
If fewer than 10,000 characters are left, produce the carousels only and say so in the run report.

### 5. Render and check
`python3 pipeline/build.py <post>` for every post, then `python3 pipeline/lint.py content/<week>/*` again (now
also checks video size, length and audio). Look at each reel's `sheet.jpg` and each carousel's slides:
text overlapping or cut off, text off the edge, a visual that contradicts the voice. Fix and re-render.

### 6. Publish
1. Commit `content/<week>/` (the .gitignore drops wav and temp files) and `data/`, push to `master`.
2. Check one media URL answers 200 (`curl -sI <raw url>`); raw.githubusercontent.com can take a minute.
3. For each post: `python3 pipeline/buffer_payload.py <post>`; `mcp__Buffer__upload_asset` (url) for each upload;
   resolve `_tag_names_to_resolve_into_tagIds` with `list_tags` / `create_tag`; `mcp__Buffer__create_post` with
   the payload (assets ids filled in, tagIds set, the helper key removed).
4. If a trial reel is refused because the account is not eligible yet, post it as a normal reel at 18:30 instead.
5. Append each post to `data/posts-log.csv` (folder, idea_id, due_at, buffer_post_id, format, category, hook_type).
   Set the idea's `buffer_post_id` in `data/ideas.csv`. Commit and push again.

### 7. Report
Post a short summary (posts queued, any post skipped and why, ElevenLabs characters left, scorecard row) to
`data/run-log.md`, newest first.

## First run only: hand over the Buffer queue
Brian allowed the automation to change or replace the existing brianboenk schedule (19 Dec 2026).
From `config/schedule.json` launch week on: list the scheduled brianboenk posts; keep at most 1 Weft post in 5 of
the planned posts (keep the strongest, spread out, moved to free 18:30 slots); keep ProBI news reels if they fit
a 13:00 slot and are still accurate; move every other post to drafts (`movePostToDraft`) instead of deleting it.
Write what moved where to `data/run-log.md`.

## Daily news run (weekdays 06:30 Copenhagen)
Follow `prompts/news-check.md`.

## Guardrails
- Never publish a post that failed lint, has no `facts` where required, or whose media URL does not load.
- Never delete Buffer posts; use drafts. Never post more than 3 posts a day or closer than 4 hours.
- Never change `config/brand.json` voice, look or never-list automatically: those are Brian's.
- If a run fails half way, the next run first finishes the posts in `content/<week>/` that have media but no
  `buffer_post_id`.
