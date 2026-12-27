#!/usr/bin/env python3
"""Rebuilds the portfolio's numbers, calendar, project cards, activity feed and README from GitHub.

Lists the owner's repos (all of them with PORTFOLIO_TOKEN, public ones otherwise), reads each one's git
history and counts its lines, then rewrites the <!-- auto:NAME --> regions of index.html and README.md.
Text for each card comes from tools/projects.json; a public repo that isn't listed there gets a card from
its GitHub description and README. Stdlib only. Run: python tools/build_portfolio.py
"""
import calendar, datetime as dt, html, json, os, re, shutil, subprocess, sys, tempfile, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, "tools", "projects.json")))
CACHE_PATH = os.path.join(ROOT, "tools", "stats-cache.json")
OWNER = CFG["owner"]
TOKEN = os.environ.get("PORTFOLIO_TOKEN") or os.environ.get("GH_TOKEN") or ""
LANG = {".py": "Python", ".html": "HTML & CSS", ".css": "HTML & CSS", ".js": "JavaScript", ".mjs": "JavaScript",
        ".jsx": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript", ".yml": "YAML", ".yaml": "YAML",
        ".sh": "Shell", ".ps1": "PowerShell", ".swift": "Swift", ".go": "Go", ".rs": "Rust"}
COLORS = ["var(--coral)", "var(--plum)", "var(--amber)", "var(--ink-2)"]
RING = ["#fff", "#FFD2A8", "#FFB067", "rgba(43,22,18,.55)"]
TRIVIAL = re.compile(r"^(initial commit|merge |add files via upload|update [\w./-]+$|create [\w./-]+$)", re.I)
esc = lambda s: html.escape(str(s), quote=True)
num = lambda n: f"{n:,}"


def api(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={"Accept": "application/vnd.github+json", "User-Agent": "portfolio-build"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def list_repos():
    """Owner's repos. A personal token sees private ones too; the Actions token and no token see public ones."""
    for path in ([f"/user/repos?affiliation=owner&per_page=100"] if TOKEN else []) + [f"/users/{OWNER}/repos?per_page=100"]:
        try:
            repos = [r for r in api(path) if r["owner"]["login"].lower() == OWNER.lower()]
            if repos:
                return repos, "private" in path or any(r.get("private") for r in repos)
        except Exception as e:
            print(f"  repo list via {path.split('?')[0]} failed: {e}", file=sys.stderr)
    return [], False


def git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, errors="ignore", check=True).stdout


def read_repo(name, private, tmp):
    """Clone without file contents, then fetch only the source files that are counted."""
    url = f"https://github.com/{OWNER}/{name}.git"
    if TOKEN and private:
        url = f"https://x-access-token:{TOKEN}@github.com/{OWNER}/{name}.git"
    d = os.path.join(tmp, name)
    if not os.path.exists(d):
        git("clone", "-q", "--filter=blob:none", "--no-checkout", url, d)
    return d


def stats(d, path="", extra_exclude=(), include=()):
    excl = [re.compile(x) for x in CFG["exclude"] + list(extra_exclude)]
    keep = [re.compile(x) for x in include]
    files = [f for f in git("ls-tree", "-r", "--name-only", "HEAD", cwd=d).splitlines()
             if f.startswith(path) and os.path.splitext(f)[1].lower() in LANG
             and (any(k.search(f) for k in keep) or not any(x.search(f[len(path):]) or x.search(f) for x in excl))]
    loc = {}
    if files:
        git("checkout", "-q", "HEAD", "--", *files, cwd=d)
        for f in files:
            with open(os.path.join(d, f), errors="ignore") as fh:
                n = fh.read().count("\n")
            lang = LANG[os.path.splitext(f)[1].lower()]
            loc[lang] = loc.get(lang, 0) + n
    log = git("log", "--format=%ad\x1f%s", "--date=format:%Y-%m-%d", "HEAD", *(["--", path] if path else []), cwd=d)
    commits = [l.split("\x1f", 1) for l in log.splitlines() if "\x1f" in l]
    return dict(loc=loc, commits=[[a, s] for a, s in commits])


def readme_summary(d):
    try:
        text = git("show", "HEAD:README.md", cwd=d)
    except subprocess.CalledProcessError:
        return ""
    for para in re.split(r"\n\s*\n", text):
        p = para.strip()
        if p and not p.startswith(("#", "[!", "!", "<", "|", "```", "-", "*")):
            p = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", p)
            return re.sub(r"[*_`]", "", " ".join(p.split()))[:320]
    return ""


def scheduled_builds(repo, days=7):
    """How many scheduled builds GitHub really ran, and at which UTC hours. GitHub skips many scheduled runs, so
    the cron line says what was asked for, not what happened."""
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    d = api(f"/repos/{OWNER}/{repo}/actions/runs?event=schedule&status=success&created=%3E%3D{since}&per_page=100")
    hours = [0] * 24
    for r in d["workflow_runs"]:
        hours[int(r["created_at"][11:13])] += 1
    return dict(count=d["total_count"], hours=hours)


def month_label(day):
    return dt.date.fromisoformat(day).strftime("%b %Y")


def card(p, i):
    s = p["stats"]
    first = min(c[0] for c in s["commits"]) if s["commits"] else ""
    kind = " · ".join(x for x in [p.get("kind", "Project"), month_label(first) if first else "", p.get("credit", "")] if x)
    if p.get("shot_html"):
        shot = p["shot_html"]
    elif p.get("image"):
        corner = ' style="left:auto;right:10px;top:auto;bottom:10px"' if p.get("badge_corner") else ""
        badge = f'<span class="badge"{corner}>{esc(p["badge"])}</span>' if p.get("badge") else ""
        shot = f'<div class="shot"><img src="{esc(p["image"])}" alt="{esc(p.get("alt", ""))}" width="1280" height="800" loading="lazy">{badge}</div>'
    else:
        langs = sorted(s["loc"].items(), key=lambda kv: -kv[1])[:3]
        shot = (f'<div class="shot term" aria-hidden="true"><div class="cmd">{esc(OWNER)}/{esc(p["repo"])}</div>'
                + "".join(f'<div class="out"><b class="num">{num(n)}</b> lines of {esc(l)}</div>' for l, n in langs)
                + f'<div class="cap">{len(s["commits"])} commits</div></div>')
    arrow = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M7 17L17 7M9 7h8v8"/></svg>'
    links = list(p.get("links") or [])
    if not links and not p.get("private"):
        links = ([{"label": "Live page", "url": p["homepage"], "main": True}] if p.get("homepage") else []) + \
                [{"label": "Code", "url": f"https://github.com/{OWNER}/{p['repo']}", "main": not p.get("homepage")}]
    lk = "".join(f'<a class="link{" main" if l.get("main") else ""}" href="{esc(l["url"])}">{esc(l["label"])}{arrow if l.get("main") else ""}</a>' for l in links)
    if p.get("private"):
        lk += '<span class="link off" title="This repository is private">Code is private</span>'
    bullets = "".join(f"<li>{esc(b)}</li>" for b in p.get("bullets", []))
    chips = "".join(f'<span class="chip">{esc(c)}</span>' for c in p.get("chips", []))
    return f'''<article class="proj glass lit in" style="--i:{7 + i}">
        {shot}
        <div class="body">
          <h3>{esc(p["name"])}</h3>
          <div class="kind">{esc(kind)}</div>
          <p>{esc(p.get("summary", ""))}</p>
          {f"<ul>{bullets}</ul>" if bullets else ""}
          <div class="chips">{chips}</div>
          <div class="links">{lk}</div>
        </div>
      </article>
      '''


def replace(text, name, new):
    pat = re.compile(rf"(<!-- auto:{name} -->).*?(<!-- /auto:{name} -->)", re.S)
    if not pat.search(text):
        raise SystemExit(f"marker auto:{name} missing")
    return pat.sub(lambda m: m.group(1) + new + m.group(2), text, count=1)


def words(n):
    return ["zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve"][n] if n <= 12 else str(n)


def main(today=None):
    today = today or dt.date.today()
    cache = json.load(open(CACHE_PATH)) if os.path.exists(CACHE_PATH) else {"projects": {}, "history": {}}
    repos, sees_private = list_repos()
    meta = {r["name"]: r for r in repos}
    listed = {p["repo"] + "|" + p.get("path", ""): p for p in CFG["projects"]}
    hidden = {h.lower() for h in CFG["hidden"]}
    # public repos nobody listed get an automatic card
    for r in repos:
        key = r["name"] + "|"
        if r["name"].lower() in hidden or r.get("fork") or r.get("archived") or r.get("private") or key in listed:
            continue
        listed[key] = {"repo": r["name"], "name": r["name"], "auto": True, "homepage": r.get("homepage") or "",
                       "summary": r.get("description") or "", "chips": [r["language"]] if r.get("language") else []}
    projects = []
    tmp = tempfile.mkdtemp()
    try:
        for key, p in listed.items():
            p = dict(p)
            private = p.get("private") or bool(meta.get(p["repo"], {}).get("private"))
            try:
                d = read_repo(p["repo"], private, tmp)
                p["stats"] = stats(d, p.get("path", ""), p.get("exclude", ()), p.get("include", ()))
                if p.get("auto") and not p["summary"]:
                    p["summary"] = readme_summary(d)
                saved = dict(p["stats"])
                if private:  # the cache is public: keep only dates, plus messages for the few the feed can show
                    saved["commits"] = [[c[0], c[1] if i < 5 else ""] for i, c in enumerate(saved["commits"])]
                cache["projects"][key] = saved
                print(f"  {p['name']}: {sum(p['stats']['loc'].values())} lines, {len(p['stats']['commits'])} commits", file=sys.stderr)
            except Exception as e:
                if key not in cache["projects"]:
                    print(f"  skip {p['name']}: can't read it and nothing cached ({str(e).splitlines()[-1] if str(e) else e})", file=sys.stderr)
                    continue
                p["stats"] = cache["projects"][key]
                print(f"  {p['name']}: unreadable here, using last saved numbers", file=sys.stderr)
            if p["stats"]["commits"]:
                projects.append(p)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    projects.sort(key=lambda p: min(c[0] for c in p["stats"]["commits"]), reverse=True)
    try:
        cache["builds"] = scheduled_builds("kalshi-streaks")
    except Exception as e:
        print(f"  build count unavailable, using the last saved one: {e}", file=sys.stderr)
    builds = cache.get("builds") or dict(count=0, hours=[0] * 24)
    for p in projects:
        if p.get("shot_html"):
            p["shot_html"] = p["shot_html"].replace("{BUILDS}", num(builds["count"])).replace("{HOURS}", ",".join(map(str, builds["hours"])))

    loc = {}
    for p in projects:
        for l, n in p["stats"]["loc"].items():
            loc[l] = loc.get(l, 0) + n
    total = sum(loc.values())
    commits = [(c[0], c[1], p) for p in projects for c in p["stats"]["commits"]]
    month = today.strftime("%Y-%m")
    hist = dict(CFG.get("history", {}), **cache.get("history", {}))
    hist[month] = total
    cache["history"] = {k: v for k, v in hist.items() if k not in CFG.get("history", {})}
    months = []
    y, m = today.year, today.month
    for _ in range(6):
        months.append(f"{y}-{m:02d}")
        y, m = (y, m - 1) if m > 1 else (y - 1, 12)
    months.reverse()
    per_month = [sum(1 for c in commits if c[0].startswith(mo)) for mo in months]
    run, lines_series = None, []
    for mo in months:
        run = hist.get(mo, run if run is not None else 0)
        lines_series.append(run)
    langs = sorted(loc.items(), key=lambda kv: -kv[1])
    top, rest = langs[:3], langs[3:]
    segs = top + ([("Other", sum(n for _, n in rest))] if rest else [])
    pct = lambda n: round(n / total * 100, 1) if total else 0

    idx = open(os.path.join(ROOT, "index.html")).read()
    names = [p.get("hero") or p["name"] for p in projects]
    all_list = ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else (names[0] if names else "")
    shown = names[:4]
    hero_list = ", ".join(shown) + (f" and {len(names) - 4} more" if len(names) > 4 else "")
    if len(names) <= 4:
        hero_list = all_list
    hero_list = hero_list[0].upper() + hero_list[1:] if hero_list else ""
    n_proj = len(projects)
    idx = replace(idx, "desc", f'<meta name="description" content="{esc(f"Projects by {OWNER}: {all_list}.")}">')
    idx = replace(idx, "ogdesc", f'<meta property="og:description" content="{esc(all_list[0].upper() + all_list[1:] + ".")}">')
    idx = replace(idx, "hero", f'''<h2>{words(n_proj)} projects, <em>one habit:</em> ship it, then check it.</h2>
            <p>{esc(hero_list)}.</p>
            <div class="mini">
              <div><b class="num" data-to="{len(commits)}">{num(len(commits))}</b><span>commits</span></div>
              <div><b class="num" data-to="{total}">{num(total)}</b><span>lines written</span></div>
              <div><b class="num" data-to="{len(loc)}">{len(loc)}</b><span>languages</span></div>
            </div>
          </div>''')
    off, circles = 0.0, []
    for (l, n), col in zip(segs, RING):
        circles.append(f'<circle class="seg" cx="50" cy="50" r="42" stroke="{col}" data-p="{max(pct(n), 1)}" data-o="{round(off, 1)}"/>')
        off += pct(n)
    aria = ", ".join(f"{l.replace('&', 'and')} {round(pct(n))} percent" for l, n in segs)
    legend = [f'<span><i style="background:{RING[0]}"></i>{esc(segs[0][0])} {num(segs[0][1])}</span>'] if segs else []
    if len(segs) > 1:
        legend.append(f'<span><i style="background:{RING[1]}"></i>{esc(segs[1][0])} {num(segs[1][1])}</span>')
    if len(segs) > 2:
        legend.append(f'<span><i style="background:{RING[2]}"></i>' + " · ".join(f"{esc(l)} {num(n)}" for l, n in segs[2:]) + "</span>")
    idx = replace(idx, "ring", f'''<div class="ring" role="img" aria-label="Lines of code by language: {esc(aria)}">
              <svg viewBox="0 0 100 100" aria-hidden="true">
                <circle class="track" cx="50" cy="50" r="42"/>
                {"".join(circles)}
              </svg>
              <div class="c"><b class="num">{round(pct(segs[0][1])) if segs else 0}%</b><span>{esc(segs[0][0]) if segs else ""}</span></div>
            </div>
            <div class="legend" aria-hidden="true">
              {"".join(legend)}
            </div>
''')
    days = {}
    for c in commits:
        if c[0].startswith(month):
            days[int(c[0][8:10])] = days.get(int(c[0][8:10]), 0) + 1
    mname = today.strftime("%B")
    lead = calendar.monthrange(today.year, today.month)[0]
    ndays = calendar.monthrange(today.year, today.month)[1]
    ordinal = lambda d: f"{d}{'th' if 11 <= d <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(d % 10, 'th')}"
    cal_aria = f"{mname} {today.year} commit calendar: " + (", ".join(f"{n} on the {ordinal(d)}" for d, n in sorted(days.items())) or "no commits yet")
    idx = replace(idx, "cal", f'''<div class="cal-head"><span class="big num">{sum(days.values())}</span><div><b>commits in {mname}</b><small>{mname} {today.year} · all {words(n_proj).lower()} projects</small></div></div>
        <div class="days" role="img" aria-label="{esc(cal_aria)}" data-counts='{json.dumps(days)}' data-lead="{lead}" data-days="{ndays}">
          <span class="h">M</span><span class="h">T</span><span class="h">W</span><span class="h">T</span><span class="h">F</span><span class="h">S</span><span class="h">S</span>
        ''')
    first_month = month_label(min(c[0] for c in commits)).split()[0] if commits else ""
    span = f"{dt.date.fromisoformat(min(c[0] for c in commits)).strftime('%B')} to {mname} {today.year}" if commits else ""
    mabbr = lambda mo: calendar.month_abbr[int(mo[5:])]
    idx = replace(idx, "stats", f'''<div class="stat glass lit in" style="--i:3">
        <div class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/></svg></div>
        <b class="num" data-to="{n_proj}">{n_proj}</b><div class="l">Projects</div><div class="s">{esc(span)}</div>
      </div>
      <div class="stat glass lit in" style="--i:4">
        <div class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M3 12h6M15 12h6"/></svg></div>
        <span class="tag">+{per_month[-1]} in {calendar.month_abbr[today.month]}</span>
        <b class="num" data-to="{len(commits)}">{num(len(commits))}</b><div class="l">Commits</div><div class="s">Per month, {mabbr(months[0])}–{mabbr(months[-1])}</div>
        <svg class="spark" viewBox="0 0 96 34" aria-hidden="true" data-v="{",".join(map(str, per_month))}"><path/></svg>
      </div>
      <div class="stat glass lit hot in" style="--i:5">
        <div class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M8 6l-6 6 6 6M16 6l6 6-6 6"/></svg></div>
        <b class="num" data-to="{total}">{num(total)}</b><div class="l">Lines written by hand</div><div class="s">Running total. Libraries not counted</div>
        <svg class="spark" viewBox="0 0 96 34" aria-hidden="true" data-v="{",".join(map(str, lines_series))}"><path/></svg>
      </div>
      ''')
    idx = replace(idx, "builds", f'''<b class="num" data-to="{builds["count"]}">{num(builds["count"])}</b><div class="l">Automatic builds this week</div><div class="s">kalshi-streaks, last 7 days on GitHub Actions</div>''')
    idx = replace(idx, "projects", "".join(card(p, i) for i, p in enumerate(projects)).rstrip() + "\n    ")
    bar_rows = "".join(f'''
          <div class="bar"><span>{esc(l)}</span><span class="t"><i style="width:{max(pct(n), 1)}%;background:{COLORS[i % 4]}"></i></span><span class="v num">{num(n)}</span></div>'''
                       for i, (l, n) in enumerate(langs[:6]))
    idx = replace(idx, "bars", f'<div class="bars">{bar_rows}\n        ')
    feed = [c for c in sorted(commits, key=lambda c: c[0], reverse=True) if c[1] and not TRIVIAL.search(c[1])][:6]
    initials = lambda n: "".join(w[0] for w in re.findall(r"[A-Za-z0-9]+", n))[:2].upper() or "•"
    color = {p["name"]: COLORS[i % 4] for i, p in enumerate(projects)}
    items = "".join(f'''
          <li><span class="dot" style="background:{color[p["name"]]}">{esc(initials(p["name"]))}</span><div><b>{esc(s if len(s) <= 90 else s[:88].rsplit(" ", 1)[0] + "…")}</b><small>{esc(p["name"])}</small></div><time datetime="{d}">{dt.date.fromisoformat(d).strftime("%b")} {int(d[8:])}</time></li>'''
                    for d, s, p in feed)
    idx = replace(idx, "feed", f'<p class="sub">Latest commits across all {words(n_proj).lower()} projects</p>\n        <ol class="feed">{items}\n        </ol>')
    public = [p["name"] for p in projects if not p.get("private")]
    plist = ", ".join(public[:-1]) + " and " + public[-1] if len(public) > 1 else "".join(public)
    idx = replace(idx, "contact", f"<p>The code for {esc(plist)} is public on GitHub.</p>")
    open(os.path.join(ROOT, "index.html"), "w").write(idx)

    rows = "\n".join(f"| {p['name']} | {p.get('summary', '')} | " + (" · ".join(
        f"[{l['label']}]({l['url']})" for l in (p.get("links") or ([] if p.get("private") else [{"label": "Code", "url": f"https://github.com/{OWNER}/{p['repo']}"}])))
        + (" · code is private" if p.get("private") else "")).strip(" ·") + " |" for p in projects)
    readme = open(os.path.join(ROOT, "README.md")).read()
    readme = replace(readme, "table", f"\n| Project | What it is | Links |\n|---|---|---|\n{rows}\n")
    readme = replace(readme, "asof", today.strftime("%B %-d, %Y"))
    open(os.path.join(ROOT, "README.md"), "w").write(readme)
    with open(CACHE_PATH, "w") as f:
        json.dump(cache, f, indent=1, sort_keys=True)
    print(f"{n_proj} projects, {len(commits)} commits, {total} lines" + ("" if sees_private else " (private repos from projects.json and the cache)"), file=sys.stderr)


if __name__ == "__main__":
    main(dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else None)
