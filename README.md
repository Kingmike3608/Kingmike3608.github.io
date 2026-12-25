# Kingmike3608 · Projects

My portfolio. Live at **https://kingmike3608.github.io/**

![Screenshot of the portfolio dashboard](img/screenshot.webp)

## What's on it

<!-- auto:table -->
| Project | What it is | Links |
|---|---|---|
| Resale manager | Photograph your clothes, check what the AI found, and approve. It writes a listing for each marketplace, publishes where the marketplace allows it, watches for sales and takes sold items down everywhere else. | code is private |
| The Algorithm | A small journal for what you let in and what you leave alone. Tap Interested or Not interested, name it, and the week's insights show what you amplified and what you filtered out. | [Try the beta](https://kingmike3608.github.io/the-algorithm/) · [Code](https://github.com/Kingmike3608/Kingmike3608.github.io/tree/main/the-algorithm) |
| ULPOSE | Light, disposable environments for testing software on another operating system, for developers and AI coding agents. Linux, Windows programs through Wine, and sandboxed macOS, from one command. | [Code](https://github.com/Kingmike3608/ulpose) |
| open-antimalware | A small, open-source malware scanner for macOS, Windows and Linux: trojan checks, a sandbox for suspicious files, real-time protection with app and web blocking, a WireGuard VPN manager and leak checks, in plain Python. | [Code](https://github.com/Kingmike3608/open-antimalware) |
| Network Optimizer | A Claude Code skill that diagnoses a computer and its network on macOS, Windows or Linux, shows what changed since the last run, and applies only the fixes you approve. | [Code](https://github.com/Kingmike3608/network-optimizer) |
| kalshi-arb-scanner | Scans every open Kalshi market for risk-free combinations, props already clinched in live games, and tennis matches mispriced against the walkover rule. It reports honestly when nothing is there, which is most of the time. | code is private |
| Callbright Web Studio | A one-person studio that builds websites for local trades. A Python build turns a business's public listing into a preview site in four motion styles. | [Live site](https://callbright-previews.callbright.workers.dev/) · code is private |
| kalshi-streaks | Finds the highest Kalshi line each player or team has hit in every recent game, from ESPN game logs. Adds a parlay builder, longshots, a ladder challenge per sport with game-log charts and defense ranks, injuries, and live scores during games. | [Live page](https://kingmike3608.github.io/kalshi-streaks/) · [Code](https://github.com/Kingmike3608/kalshi-streaks) |
| Strike Report | Upload a clip of a soccer shot or pass. Pose estimation finds the contact frame and grades five checkpoints: plant foot, knee angle, hip rotation, follow-through and head position. | [Code](https://github.com/Kingmike3608/StrikeReport) |
<!-- /auto:table -->

Every number on the page (commits, lines of code, languages, this month's commit calendar) comes from the repos' own git history as of <!-- auto:asof -->December 25, 2026<!-- /auto:asof -->: every tracked line of source code (Python, TypeScript, HTML, CSS, JavaScript, YAML, shell and PowerShell). Generated pages, minified files and third-party libraries aren't counted. The Algorithm's commits are the ones under `the-algorithm/`.

## How it's built

- One `index.html`: plain HTML, CSS and a little JavaScript. No framework, no build step.
- Frosted-glass panels with `backdrop-filter`, a pointer-following shine, count-up numbers, a language ring and sparklines drawn from real data.
- Respects reduced-motion settings, works from 320px phones up, keyboard focus visible everywhere.
- Fonts: Geist and Geist Mono by Vercel, self-hosted under the SIL Open Font License (`fonts/LICENSE-Geist.txt`).

## Updating it

It updates itself. `.github/workflows/update-portfolio.yml` runs `tools/build_portfolio.py` every day at 07:23 UTC, and whenever `tools/` changes. The script lists the repos on the account, reads each one's git history, counts its lines and rewrites the `<!-- auto:… -->` parts of `index.html` and this README, then commits if anything changed. GitHub Pages republishes.

- **New public repos** get a card on their own, from the repo's GitHub description (or the first paragraph of its README) and its languages.
- **Private repos** only appear if they're listed in `tools/projects.json`, so nothing private gets published by accident. Their numbers update only if the repo has a `PORTFOLIO_TOKEN` secret (a fine-grained token with read-only Contents and Metadata access to all repos). Without it they keep the last numbers saved in `tools/stats-cache.json`.
- **To change a card's text, picture or links**, edit its entry in `tools/projects.json`. To leave a repo out, add it to `hidden`.
- **To run it now**, use the Run workflow button on the Actions tab, or `python3 tools/build_portfolio.py` locally.
