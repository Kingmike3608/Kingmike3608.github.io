# Kingmike3608 · Projects

My portfolio. Live at **https://kingmike3608.github.io/**

![Screenshot of the portfolio dashboard](img/screenshot.webp)

## What's on it

| Project | What it is | Links |
|---|---|---|
| The Algorithm | A journal web app for what you let in and what you leave alone, created by Risi Marie. Installs to a phone's home screen, works offline, keeps entries in the browser. | [Try the beta](https://kingmike3608.github.io/the-algorithm/) · [Code](the-algorithm/) |
| kalshi-arb-scanner | Scans every open Kalshi market for risk-free combinations, props already clinched in live games and tennis walkover value, with dry-run-by-default trading and spending caps. | code is private |
| Obsidian neural theme | A CSS snippet that turns Obsidian's graph view into a glowing brain with a cerebellum and spinal cord. | code is private |
| Callbright Web Studio | A web studio for local trades. A Python build turns a business's public listing into a preview site in four motion styles (GSAP, Lenis), hosted on Cloudflare Workers. | [Live site](https://callbright-previews.callbright.workers.dev/) · code is private |
| kalshi-streaks | Kalshi lines each player or team has hit in every recent game, from ESPN game logs, with a parlay builder, ladder challenges, injuries and live scores. Rebuilt every 15 minutes by GitHub Actions. | [Live page](https://kingmike3608.github.io/kalshi-streaks/) · [Code](https://github.com/Kingmike3608/kalshi-streaks) |
| Strike Report | Pose-estimation analyzer for soccer shots and passes (MediaPipe, OpenCV, FastAPI). | [Code](https://github.com/Kingmike3608/StrikeReport) |

Every number on the page (commits, lines of code, languages, the December commit calendar) comes from the repos' own git history as of December 23, 2026: every tracked Python, HTML, CSS, JavaScript and YAML line. Generated pages, minified files and third-party libraries aren't counted. The Algorithm's commits are the ones under `the-algorithm/`.

## How it's built

- One `index.html`: plain HTML, CSS and a little JavaScript. No framework, no build step.
- Frosted-glass panels with `backdrop-filter`, a pointer-following shine, count-up numbers, a language ring and sparklines drawn from real data.
- Respects reduced-motion settings, works from 320px phones up, keyboard focus visible everywhere.
- Fonts: Geist and Geist Mono by Vercel, self-hosted under the SIL Open Font License (`fonts/LICENSE-Geist.txt`).

## Updating it

Edit the numbers in `index.html` (they're plain text in the stat cards, the ring's `data-p` values, the calendar's `counts` object and the sparklines' `data-v`). Push to `main` and GitHub Pages republishes.
