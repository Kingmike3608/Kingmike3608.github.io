# Kingmike3608 · Projects

My portfolio, built as a glass dashboard. Live at **https://kingmike3608.github.io/**

![Screenshot of the portfolio dashboard](img/screenshot.webp)

## What's on it

| Project | What it is | Links |
|---|---|---|
| Callbright Web Studio | A web studio for local trades. A Python build turns a business's public listing into a preview site in four motion styles (GSAP, Lenis), hosted on Cloudflare Workers. | [Live site](https://callbright-previews.callbright.workers.dev/) · code is private |
| kalshi-streaks | Highest Kalshi player-prop line each player has hit in every recent game, from ESPN game logs. Rebuilt hourly by GitHub Actions. | [Code](https://github.com/Kingmike3608/kalshi-streaks) |
| Strike Report | Pose-estimation analyzer for soccer shots and passes (MediaPipe, OpenCV, FastAPI). | [Code](https://github.com/Kingmike3608/StrikeReport) |

Every number on the page (commits, lines of code, languages, the December commit calendar) comes from the repos' own git history as of December 13, 2026. Generated pages and third-party libraries aren't counted in the line totals.

## How it's built

- One `index.html`: plain HTML, CSS and a little JavaScript. No framework, no build step.
- Frosted-glass panels with `backdrop-filter`, a pointer-following shine, count-up numbers, a language ring and sparklines drawn from real data.
- Respects reduced-motion settings, works from 320px phones up, keyboard focus visible everywhere.
- Fonts: Geist and Geist Mono by Vercel, self-hosted under the SIL Open Font License (`fonts/LICENSE-Geist.txt`).

## Updating it

Edit the numbers in `index.html` (they're plain text in the stat cards, the ring's `data-p` values, the calendar's `counts` object and the sparklines' `data-v`). Push to `main` and GitHub Pages republishes.
