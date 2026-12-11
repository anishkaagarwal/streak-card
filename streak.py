"""Render a GitHub contribution streak card as an SVG file.

Reads the user's contribution calendar (the last year) from the GitHub GraphQL
API and writes a card with the current streak, and optionally the longest
streak and total contributions. Standard library only.

Environment:
    STREAK_USERNAME  GitHub login to render (required)
    STREAK_TOKEN     token used for the GraphQL call (required)
    STREAK_OUTPUT    output path (default: streak.svg)
    STREAK_THEME     one of THEMES (default: tokyonight)
    STREAK_LAYOUT    "compact" (current streak only) or "full" (default: compact)
"""
import datetime as dt
import json
import os
import sys
import urllib.request

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""

THEMES = {
    "tokyonight": {"bg": "#1a1b27", "num": "#bf91f3", "lbl": "#8a5cf5", "date": "#38bdae",
                   "ring": "#8a5cf5", "fire": "#e9459b", "line": "#3b3d58"},
    "dark": {"bg": "#0d1117", "num": "#e6edf3", "lbl": "#f78166", "date": "#8b949e",
             "ring": "#f78166", "fire": "#f78166", "line": "#30363d"},
    "light": {"bg": "#ffffff", "num": "#1f2328", "lbl": "#0969da", "date": "#59636e",
              "ring": "#0969da", "fire": "#cf222e", "line": "#d1d9e0"},
}

FONT = "'Segoe UI', Ubuntu, sans-serif"

FIRE = (
    '<path d="M12 0c.6 4.3-1.4 6.6-3.4 9C6.6 11.4 4.5 13.8 4.5 17.5 4.5 22 8 25.5 12 25.5'
    's7.5-3.5 7.5-8c0-3-1.5-5.3-3-7.2-.3 1.6-1.2 2.8-2.4 3.4.6-4.3-.4-9.8-2.1-13.7z"/>'
    '<path d="M12 23c-2 0-3.5-1.5-3.5-3.4 0-1.9 1.4-3 2.4-4.2.2 1 .8 1.6 1.6 1.9.1-1.2.7-2.4 '
    '1.8-3.3.3 1.5 1.2 2.6 1.2 4.2 0 2.4-1.5 4.8-3.5 4.8z" fill="{bg}"/>'
)


def fetch_days(login, token):
    """Return [(date, count)] for the user's contribution calendar."""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "streak-card"},
    )
    with urllib.request.urlopen(req) as r:
        payload = json.load(r)
    if payload.get("errors"):
        raise SystemExit(f"GitHub API error: {payload['errors']}")
    user = payload["data"]["user"]
    if user is None:
        raise SystemExit(f"GitHub user not found: {login}")
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [(dt.date.fromisoformat(d["date"]), d["contributionCount"])
            for w in weeks for d in w["contributionDays"]]


def current_streak(days):
    """Consecutive days with contributions ending today, or yesterday if today
    has none yet, so the streak doesn't drop to 0 every morning.

    Returns (count, start, end); start and end are None when count is 0.
    """
    days = sorted(days)
    if days and days[-1][1] == 0:
        days = days[:-1]
    count, start, end = 0, None, None
    for date, n in reversed(days):
        if n == 0:
            break
        count += 1
        start = date
        end = end or date
    return count, start, end


def longest_streak(days):
    """Longest run of consecutive days with contributions: (count, start, end)."""
    best = (0, None, None)
    count, start = 0, None
    for date, n in sorted(days):
        if n > 0:
            if count == 0:
                start = date
            count += 1
            if count > best[0]:
                best = (count, start, date)
        else:
            count = 0
    return best


def fmt(d):
    return f"{d:%b} {d.day}"


def range_label(count, start, end, empty):
    if count == 0:
        return empty
    if start == end:
        return fmt(end)
    return f"{fmt(start)} - {fmt(end)}"


def _style(t):
    return (
        "<style>\n"
        f"    .num {{ font: 700 30px {FONT}; fill: {t['num']}; }}\n"
        f"    .side {{ font: 700 28px {FONT}; fill: {t['num']}; }}\n"
        f"    .lbl {{ font: 700 16px {FONT}; fill: {t['lbl']}; }}\n"
        f"    .slbl {{ font: 400 14px {FONT}; fill: {t['num']}; }}\n"
        f"    .date {{ font: 400 13px {FONT}; fill: {t['date']}; }}\n"
        "  </style>"
    )


def _current_column(t, cx, count, start, end):
    label = range_label(count, start, end, "No active streak")
    return f"""  <circle cx="{cx}" cy="71" r="40" fill="none" stroke="{t['ring']}" stroke-width="5"
          stroke-dasharray="225 26" stroke-dashoffset="-13" transform="rotate(-90 {cx} 71)"/>
  <g transform="translate({cx - 12} 18)" fill="{t['fire']}">{FIRE.format(bg=t['bg'])}</g>
  <text class="num" x="{cx}" y="82" text-anchor="middle">{count}</text>
  <text class="lbl" x="{cx}" y="146" text-anchor="middle">Current Streak</text>
  <text class="date" x="{cx}" y="174" text-anchor="middle">{label}</text>"""


def render(days, theme="tokyonight", layout="compact"):
    """Return the card's SVG markup."""
    if theme not in THEMES:
        raise SystemExit(f"Unknown theme {theme!r}; choose one of: {', '.join(THEMES)}")
    if layout not in ("compact", "full"):
        raise SystemExit(f"Unknown layout {layout!r}; choose 'compact' or 'full'")
    t = THEMES[theme]
    count, start, end = current_streak(days)

    if layout == "compact":
        return f"""<svg xmlns="http://www.w3.org/2000/svg" width="300" height="200" viewBox="0 0 300 200">
  {_style(t)}
  <rect width="300" height="200" rx="6" fill="{t['bg']}"/>
{_current_column(t, 150, count, start, end)}
</svg>
"""

    total = sum(n for _, n in days)
    first, last = (min(d for d, _ in days), max(d for d, _ in days)) if days else (None, None)
    total_label = f"{fmt(first)}, {first.year} - Present" if first else ""
    lcount, lstart, lend = longest_streak(days)
    longest_label = range_label(lcount, lstart, lend, "No streak yet")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="600" height="200" viewBox="0 0 600 200">
  {_style(t)}
  <rect width="600" height="200" rx="6" fill="{t['bg']}"/>
  <line x1="200" y1="28" x2="200" y2="172" stroke="{t['line']}" stroke-width="1"/>
  <line x1="400" y1="28" x2="400" y2="172" stroke="{t['line']}" stroke-width="1"/>
  <text class="side" x="100" y="82" text-anchor="middle">{total}</text>
  <text class="slbl" x="100" y="146" text-anchor="middle">Total Contributions</text>
  <text class="date" x="100" y="174" text-anchor="middle">{total_label}</text>
{_current_column(t, 300, count, start, end)}
  <text class="side" x="500" y="82" text-anchor="middle">{lcount}</text>
  <text class="slbl" x="500" y="146" text-anchor="middle">Longest Streak</text>
  <text class="date" x="500" y="174" text-anchor="middle">{longest_label}</text>
</svg>
"""


def main():
    login = os.environ.get("STREAK_USERNAME", "").strip()
    token = os.environ.get("STREAK_TOKEN", "").strip()
    if not login or not token:
        raise SystemExit("STREAK_USERNAME and STREAK_TOKEN must be set")
    out = os.environ.get("STREAK_OUTPUT", "").strip() or "streak.svg"
    theme = os.environ.get("STREAK_THEME", "").strip() or "tokyonight"
    layout = os.environ.get("STREAK_LAYOUT", "").strip() or "compact"

    days = fetch_days(login, token)
    svg = render(days, theme, layout)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    count, start, end = current_streak(days)
    print(f"{login}: current streak {count} ({start} -> {end}); wrote {out}")


if __name__ == "__main__":
    sys.exit(main())
