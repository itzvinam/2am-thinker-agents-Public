#!/usr/bin/env python3
"""
reach_analyst.py — the Reach Analyst 📈🌙

Reads our own insights log (the nightly numbers Muse already collects
for @the2amthinker_) and answers, in plain words:
  - which posts actually worked, and what they have in common
  - which format to make next, and when to post it
  - the ONE missing signal to chase (shares / saves / follows)

It also draws a simple chart (Matplotlib — PSF/BSD-style licence, free)
so Vinam can SEE it: views vs likes for every post.

Honest by design: our page is young (a handful of posts), so it says
"early signal", never fake certainty. It posts nothing, ever.

Run it (from this folder):
    .venv/bin/python reach_analyst.py
        -> prints the advice, writes reach-report.md here and
           ~/workspace/your_files/reach-chart.png
"""

import os
import re
from collections import defaultdict
from statistics import mean

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.expanduser(   # <-- CHANGE ME if the log ever moves
    "~/workspace/goals/philosopher-quotes-instagram-page/"
    "hidden_files/insights-log.md")
CHART = os.path.expanduser("~/workspace/your_files/reach-chart.png")
REPORT = os.path.join(HERE, "reach-report.md")


def latest_posts(log_text):
    """Parse the LAST ranked table in the log (the freshest numbers)."""
    # Only the LAST dated section: older tables have older numbers and
    # different columns, and mixing them double-counts posts.
    sections = re.split(r"\n## ", log_text)
    last = next((s for s in reversed(sections) if "| Rank |" in s), log_text)
    rows = re.findall(
        r"\|\s*\d+\s*\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|"
        r"\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|", last)
    posts = {}
    for name, views, likes, comments, shares, reposts in rows:
        clean = re.sub(r"https?://\S+", "", name).strip(" -")
        posts[clean] = dict(name=clean, views=int(views), likes=int(likes),
                            comments=int(comments), shares=int(shares),
                            reposts=int(reposts))
    return sorted(posts.values(), key=lambda p: -p["views"])


def format_of(name):
    """Group posts the way Vinam thinks about formats."""
    n = name.lower()
    if "static" in n:
        return "static post"
    if "cinematic" in n:
        return "famous cinematic"
    if "sketch" in n or "itachi" in n:
        return "sketch / anime"
    return "relatable illustration"


def analyse(posts):
    for p in posts:
        p["like_rate"] = 100 * p["likes"] / p["views"] if p["views"] else 0
        p["format"] = format_of(p["name"])
    by_format = defaultdict(list)
    for p in posts:
        by_format[p["format"]].append(p)
    # Ignore brand-new posts (<30 views) when judging a format: they
    # burst 6-8 hours after posting, so early numbers lie.
    mature = [p for p in posts if p["views"] >= 30]
    fmt_avg = {f: mean(p["views"] for p in ps if p["views"] >= 30)
               for f, ps in by_format.items()
               if any(p["views"] >= 30 for p in ps)}
    best_format = max(fmt_avg, key=fmt_avg.get) if fmt_avg else "sketch / anime"
    totals = {k: sum(p[k] for p in posts)
              for k in ("views", "likes", "shares", "reposts")}
    ceiling = max((p["views"] for p in mature), default=0)
    loved = max(posts, key=lambda p: p["likes"]) if posts else None
    return fmt_avg, best_format, totals, ceiling, loved


def draw_chart(posts):
    """Views (bars) vs likes (dots) — the 'watched vs loved' picture."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = [p["name"][:26] for p in posts][::-1]
    views = [p["views"] for p in posts][::-1]
    likes = [p["likes"] for p in posts][::-1]
    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor("#f5efe4"); ax.set_facecolor("#f5efe4")
    ax.barh(names, views, color="#b8a888", label="views")
    ax.scatter(likes, names, color="#a63d40", s=70, zorder=5, label="likes")
    ax.set_xlabel("@the2amthinker_ — views (bars) vs likes (red dots)")
    ax.legend(frameon=False)
    plt.tight_layout()
    os.makedirs(os.path.dirname(CHART), exist_ok=True)
    plt.savefig(CHART, dpi=150)
    return CHART


def main():
    with open(LOG, encoding="utf-8") as f:
        posts = latest_posts(f.read())
    if not posts:
        print("No post table found in the insights log yet.")
        return
    fmt_avg, best_format, totals, ceiling, loved = analyse(posts)
    chart = draw_chart(posts)

    lines = [
        "# Reach Analyst report 🌙", "",
        f"Posts analysed: {len(posts)} · total views {totals['views']} · "
        f"likes {totals['likes']} · shares {totals['shares']} · "
        f"reposts {totals['reposts']}", "",
        "## What the numbers say (early signal — page is young)",
        f"- View ceiling so far: ~{ceiling} views. Posts burst 6-8h after "
        "posting, then plateau — judge a post the NEXT morning, not at night.",
        f"- Best format by average views: **{best_format}** "
        + "(" + ", ".join(f"{f} ~{v:.0f}" for f, v in
                          sorted(fmt_avg.items(), key=lambda x: -x[1])) + ").",
        f"- Most loved post: {loved['name']} — {loved['likes']} likes "
        f"({loved['like_rate']:.1f}% of viewers). Views get us discovered; "
        "likes/shares are what make Instagram push further.",
        f"- Shares are the missing signal: only {totals['shares']} total. "
        "Instagram weights DM shares and saves far above likes, and "
        "completion (watching to the end) above everything for reels.",
        "", "## So, next post",
        f"1. Make a **{best_format}** piece (One Colour or seedling), "
        "relatable/original first — famous quotes only sometimes.",
        "2. Post **8:30pm IST** (5pm also works): the burst lands in the "
        "late-night scroll, which is our audience.",
        "3. Use the beautified reel (word-by-word reveal + original "
        "ambient sound): it gives people a reason to watch to the end "
        "and loop, which is the completion signal we are missing.",
        "", f"Chart: {chart}",
    ]
    report = "\n".join(lines)
    with open(REPORT, "w", encoding="utf-8") as f:
        f.write(report + "\n")
    print(report)
    print(f"\nSaved: {REPORT}")


if __name__ == "__main__":
    main()
