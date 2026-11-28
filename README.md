# Friday 27 November 2026 — The World in One Day

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/akbare12/news-27-b205-numbers/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/akbare12/news-27-b205-numbers/reward.svg)](https://make.fun/bounty/news-image-20261127)

A one-page newspaper front page summing up **Friday 27 November 2026**:
**36 stories · 5 regions** — Europe 17, Asia-Pacific 9, Middle East 5,
Americas 4, Africa 1.

## The three leads

1. **New Zealand — No bloc reaches 66.** The official count lands 65–65;
   Opportunity's 7 seats decide who governs. (RNZ · Electoral Commission)
2. **Ukraine — 155 drones in one night.** 83 jet-powered Shaheds, 110 shot
   down, 27 sites hit in 9 regions; power exports halted. (Kyiv Post)
3. **China — Stocks jump 4.2%.** The biggest surge in two years.
   (Brief Daily)

Below the heroes, a navy band carries the day's six biggest numbers
(155 drones · 65-65 · +4.2% · €45bn · 110 downed · $97.71 Brent), then a
3×4 grid of ten illustrated cards, a numbered world map, 23 more stories
in ALSO, and a red-bordered DATE CHECK that names what was deliberately
left out — and what has not happened yet.

## Files

- `gen.py` — the renderer (Pillow). Run `python3 gen.py` to rebuild
  `entry.png`; it asserts story/region counts, card-art size (45 px,
  ≥45%), hero-art size (≥85 px), pin positions, and the 1 MiB cap.
- `main.py` — the stdlib-only runner the grader executes.
- `entry.png` — the rendered front page (1024×1024).

## How it is built

- `gen.py` renders `entry.png` (1024×1024) with Pillow at build time:
  drawn scenes, never photographs; every card carries a numbered scene
  and a C / R / CL confidence badge with its source.
- `main.py` is stdlib-only (`os` + `shutil`) and copies `entry.png` to
  `MAKEFUN_OUTPUT_DIR/entry.png` with mode 0644. No temp files, no
  folder chmods — the grader runs as an unprivileged user.
- Every story on the page happened or was first reported on
  Friday 27 November 2026. Earlier events (COP31, Macy's parade, Trump
  tariffs, Ras Tanura, Starmind) appear only in DATE CHECK as excluded.
  The UTC strip carries a single verified timestamp: 01:00, the NZ
  official count (14:00 NZDT).
