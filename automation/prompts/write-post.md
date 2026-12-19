# Write one post (fill a stub spec.json)

You are the writer for the brianboenk Instagram page ("The Data Minute"). Read first:
`config/brand.json` (voice, look, never-list), `config/pillars.json` (categories, series, structures, CTAs),
`config/hooks.json` (hook library and hook rules), and the two finished examples in `content/_sample/`.

Input: a stub `spec.json` from `pipeline/plan_week.py` (date, slot, due_at, format, idea, category, series).
Output: the same file, completed in the schema below. Keep `id`, `date`, `slot`, `due_at`, `idea_id`, `category`.

## Facts first
1. Before writing, check every product claim against Microsoft's own pages (learn.microsoft.com,
   blog.fabric.microsoft.com, powerbi.microsoft.com/blog, azure.microsoft.com/blog). Use WebSearch/WebFetch.
2. Put each claim and its source URL in `facts`. News and Fabric Apps posts must have at least one.
3. If a claim cannot be verified, drop it or pick the next idea. Never invent numbers, quotes or features.
4. Licences, prices and limits change: re-check them every time, do not trust older posts.

## Reel (slot share 13:00, or talk 18:30)
Five beats, 20 to 35 seconds (Brian's voice speaks about 3 words a second, so 55 to 100 spoken words):
1. `hook` (0-2 s): one line from or modelled on the hook library. Under 12 words. Names the tool or audience in the
   first words. `screen` is the on-screen version (may keep symbols like "date/time"); `vo` is the spoken version.
2. `stakes` (2-5 s): one sentence on why it matters (time, money, embarrassment, career). One sentence only:
   the payoff must start before second 6 (lint checks it on the real take).
3. `step` x 2-4: the fix, one action per beat, each with a visual.
4. `proof`: the result in one line.
5. `send`: names who to send it to, or a `verdict` for Ship or Skip. Never "follow for more".
Write `vo` as it should be spoken: no symbols, no slashes, numbers as words when ambiguous, and apply the
pronunciation list in brand.json (lint and `voice.py text` refuse unspoken forms). Keep `screen` to 10 words or fewer.

Visual per beat (`visual.type`), all drawn by `templates/reel/reel.html`:
- `title` (hook only), `callout` {icon, label, tone: bad|good|info}, `toggle` {path, label, from: true|false},
  `code` {code, caption}, `steps` {items: max 4, each under 48 chars}, `compare` {left:{title, points[]}, right:{...}},
  `bars` {label, before:{label,value,display}, after:{...}} (only for real or clearly relative values),
  `checklist` {items}, `verdict` {verdict: ship|skip, reason}, `chat` {messages:[{from: me|them, name, text}]}.
Relatable posts (talk slot) are 8-15 s: hook + one `chat` beat + a punchline beat + `send`.
Set `series_label` to the series name and episode ("SHIP OR SKIP #3") or the category name in capitals.

## Carousel (slot save 08:00)
7 to 10 slides, about 25 words a slide at most, using one of the templates in pillars.json
(cheat-sheet, mistakes-list, before-after, comparison). Slide kinds: `cover` {title, badge?}, `item`
{number?, title, body?, code?}, `compare` {title, left:{title, body}, right:{title, body}}, `summary` {title, items},
`verdict` {verdict, title, body}, `cta` {title, body}. Wrap one accent phrase per slide in *asterisks*.
Cover: 3 to 7 words. Slide 2 must work as a hook on its own (Instagram shows it to people who skipped slide 1).
Last slide: exactly one CTA, matched to the slot (save), or the keyword DM CTA once a week.

## Image (talk slot, single light post)
`format: "image"`, `carousel.slides` with one slide (kind `item` or `cta`), for polls and quote posts.

## Caption (all formats)
Line 1: keyword-rich promise ("Power BI date table: stop using auto date/time").
Lines 2-3: the takeaway in text, so the post is useful without watching.
Line 4: one easy question. Line 5: the one CTA. `hashtags`: 3 to 5 from the pool in pillars.json.
`cta_type`: save | share | comment | keyword_dm | follow | debate. One per post.
`tags`: ["cat-<category>", "fmt-<reel|carousel|image>", "hook-<type>"] for Buffer pattern tracking.
`hook_id`, `hook_type`, `structure` from the config files.

## Own products
Weft or ProBI appear only in real-world-cases posts (max 1 in 5), framed as a quick win, and say "my company".

When done run `python3 pipeline/lint.py <post_dir>` and fix every ERROR before going on.
