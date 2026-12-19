# Daily news check (weekdays 06:30 Copenhagen)

Goal: be first with Power BI and Fabric changes (the competitor gap). Usually this run changes nothing.

1. Read the last 3 days of: Power BI blog (powerbi.microsoft.com/blog), Fabric blog (blog.fabric.microsoft.com),
   Microsoft Fabric "What's new" on learn.microsoft.com, and Microsoft Learn certification news.
2. Something qualifies only if it is big for analysts: a retirement or breaking change, a GA of a feature many
   people use, a Fabric Apps change, a licence or price change, a certification change. Monthly feature
   summaries qualify once a month.
3. If nothing qualifies: write one line to `data/news-log.csv` (date, "none") and stop.
4. If something qualifies: add it as a new idea at rank 0 in `data/ideas.csv` (category news-ship-or-skip,
   series breaking-change or ship-or-skip, evergreen no), then produce it exactly like the weekly run
   (prompts/write-post.md, voice, build, lint) into `content/<week>/news-<date>/` and schedule it at the next
   13:00 slot at least 3 hours away. Move the reel that held that slot to the next free day in the same week
   (edit its dueAt in Buffer); if none is free, turn it into a Buffer draft and set its idea back to `new`.
5. Log it in `data/posts-log.csv` and `data/news-log.csv` with the source URL.
