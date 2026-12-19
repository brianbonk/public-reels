# Reel storyboard (approve once, then every reel follows it)

The saas-animation skill asks for a numbered storyboard before each ad. For a page that posts every day that
would stop the automation, so this storyboard is approved once for the whole format, and each reel only
changes the words and the visual inside each shot. A new look or a new shot type needs a new approval.
Example render: `content/_sample/auto-date-time/reel.mp4` (sheet: `sheet.jpg` in the same folder).

Canvas 1080x1920, 25 fps, dark background #0E1116 with a faint drifting grid, one accent colour #F2C811,
Poppins. Subject always on the centre crosshair (y = 1000). Burned-in captions at y = 1500, the word being spoken
turns yellow. The camera pushes in slowly on every shot and never pulls back. Every shot change is a circle that
grows from the centre, flooded with the background colour, the next shot easing in from 93% to 100%.

| # | Time | Shot | On screen | Moves | Into next |
|---|------|------|-----------|-------|-----------|
| 1 | 0 - ~2 s | Hook card | Series label top left; hook in 96 px, key words in yellow; small yellow dot below | Words rise from blurred to sharp, 0.07 s apart; dot pops in | Dot grows into the circle wipe |
| 2 | ~2 - 5 s | Stakes | Headline at top; one visual card (bars, callout or compare) | Card rises in; bars grow | Circle from centre |
| 3-5 | 5 - ~17 s | Payoff steps (2 to 4) | Headline per step; toggle flips, code types itself, numbered steps or checklist slide in | One visual change every 2 to 3 s | Circle from centre |
| 6 | ~17 - 19 s | Proof | Result line; checklist ticks or after-bar | Ticks stamp on one by one | Circle from centre |
| 7 | last ~3 s | Send line or verdict | "Send this to ..." with a callout, or a SHIP / SKIP stamp | Stamp lands with a small overshoot-free scale | Hard hold into end card |
| 8 | +1.6 s | End card | "The Data Minute", promise, a short yellow rule, "Follow for one Power BI fix a day." | No camera move (stays centred) | Loop restarts on the hook |

Sound: Brian's own cloned ElevenLabs voice (voice id in config/brand.json), loudness-normalised to -14 LUFS.
No music by default (Instagram can add trending audio later through Buffer's audio search if tests show it helps).
