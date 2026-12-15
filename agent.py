#!/usr/bin/env python3
"""
Quote Video Finder — Vinam's first AI agent 🌙
================================================
Goal: find videos (reels) related to our quotes page @the2amthinker_
      (relatable, sad-but-real quotes, poetry, overthinker / love / healing).

How an agent works — the loop:
    1. GOAL     -> we tell the agent what we want (themes below)
    2. PLAN     -> it turns themes into search queries
    3. COLLECT  -> it gathers candidate videos
    4. REMEMBER -> it checks its memory (memory_store.py, ChromaDB) so
                   it never shows Vinam the same video twice, then
                   saves the new finds into memory for tomorrow
    5. SCORE    -> it ranks them for fit with our page style
    6. REPORT   -> it writes a clean report we can read

New senses added 2026-12-15:
    👂 EARS   — transcribe.py (Whisper): listens to a quote video and
                writes down the spoken words, so spoken reels can be
                studied too, not just captions.
    🧠 MEMORY — memory_store.py (ChromaDB): remembers every video seen,
                so daily runs bring only fresh ideas.

Honest note about COLLECT:
    Searching Instagram live needs either an API key or Muse's own
    search tools. So this script does NOT fake results. Instead it
    reads candidate videos from a file called results.json (Muse fills
    that file when she runs the search, or you can paste links in
    yourself). Later we can plug in a real API key — see the marked
    OPTIONAL step in collect_videos().
"""

import json
import sys
from datetime import date
from pathlib import Path

# ----------------------------------------------------------------------
# 1. GOAL — change these themes any time to change what the agent hunts
# ----------------------------------------------------------------------
THEMES = [
    "relatable sad quotes",
    "overthinker love",
    "healing poetry",
    "anime life quotes",
    "sketch quote art",
]

# Words that make a video a good fit for our page.
# Our style: relatable original lines, sketch art, one colour of feeling,
# soft illustration. Famous-philosopher-only content scores lower,
# because our own insights showed relatable posts pull 2-3x more views.
GOOD_FIT_WORDS = {
    "relatable": 3, "overthinker": 3, "healing": 2, "sketch": 3,
    "poetry": 2, "sad": 2, "love": 2, "anime": 2, "moon": 2,
    "chosen": 2, "heart": 1, "alone": 2, "night": 1, "illustration": 3,
}

HERE = Path(__file__).parent


# ----------------------------------------------------------------------
# 2. PLAN — turn each theme into search queries
# ----------------------------------------------------------------------
def make_queries(themes):
    queries = []
    for theme in themes:
        queries.append(f"Instagram reel {theme}")
        queries.append(f"{theme} quotes viral reel")
    return queries


# ----------------------------------------------------------------------
# 3. COLLECT — get candidate videos
# ----------------------------------------------------------------------
def collect_videos():
    """
    Reads candidates from results.json next to this script.
    Each item needs: url, creator, theme, why_it_fits, idea_to_take,
    and optionally likes (only if really seen — never guess numbers).

    OPTIONAL FUTURE STEP: with a search API key (e.g. in a .env file),
    this function could call the API directly with make_queries(THEMES)
    and build the same list automatically. Until then, Muse runs the
    search with her tools and writes results.json for the agent.
    """
    results_file = HERE / "results.json"
    if not results_file.exists():
        print("No results.json found yet.")
        print("Ask Muse to run a search, or create results.json yourself.")
        print("Search queries the agent would use:")
        for q in make_queries(THEMES):
            print("  -", q)
        sys.exit(0)
    return json.loads(results_file.read_text(encoding="utf-8"))


# ----------------------------------------------------------------------
# 4. SCORE — rank videos by how well they fit our page
# ----------------------------------------------------------------------
def score_video(video):
    text = (video.get("theme", "") + " " + video.get("why_it_fits", "")).lower()
    score = sum(points for word, points in GOOD_FIT_WORDS.items() if word in text)
    return score


# ----------------------------------------------------------------------
# 5. REMEMBER — check the agent's memory before reporting
# ----------------------------------------------------------------------
def split_new_and_seen(videos):
    """
    Ask the memory (memory_store.py / ChromaDB) which of these videos
    we have already seen on earlier days. Returns (new, seen_before).

    If ChromaDB is not available (e.g. agent run with plain python3
    instead of .venv/bin/python), we say so honestly and treat
    everything as new rather than pretending to remember.
    """
    try:
        import memory_store
    except ImportError:
        print("🧠 Memory not available (run with .venv/bin/python) — "
              "treating everything as new.")
        return videos, []
    new = [v for v in videos if not memory_store.is_seen(v["url"])]
    seen = [v for v in videos if v not in new]
    print(f"🧠 Memory remembers {memory_store.count()} video(s): "
          f"{len(new)} new today, {len(seen)} seen before.")
    return new, seen


def remember_new(videos):
    """Save today's new finds into memory so tomorrow skips them."""
    try:
        import memory_store
    except ImportError:
        return
    added = memory_store.remember(videos, source="agent-run")
    print(f"🧠 Saved {added} new video(s) to memory "
          f"(now remembers {memory_store.count()} in total).")


# ----------------------------------------------------------------------
# 6. REPORT — write the final report as a markdown file
# ----------------------------------------------------------------------
def _video_lines(lines, i, v):
    lines.append(f"## {i}. {v['creator']}  (fit score: {score_video(v)})")
    lines.append(f"- Link: {v['url']}")
    if v.get("likes"):
        lines.append(f"- Likes seen: {v['likes']}")
    lines.append(f"- Quote / theme: {v['theme']}")
    if v.get("transcript"):
        # Words the agent's ears (transcribe.py / Whisper) heard spoken.
        lines.append(f"- Heard spoken (Whisper): {v['transcript']}")
    lines.append(f"- Why it fits our page: {v['why_it_fits']}")
    lines.append(f"- Idea we can take (not copy): {v['idea_to_take']}")
    lines.append("")


def write_report(new_videos, seen_videos):
    ranked_new = sorted(new_videos, key=score_video, reverse=True)
    ranked_seen = sorted(seen_videos, key=score_video, reverse=True)
    today = date.today().isoformat()
    lines = [
        f"# Quote videos for @the2amthinker_ — {today}",
        "",
        "Found by Vinam's Quote Video Finder agent.",
        f"Themes hunted: {', '.join(THEMES)}",
        f"New today: {len(ranked_new)} · Seen before (skipped): {len(ranked_seen)}",
        "",
    ]
    if ranked_new:
        lines += ["# 🆕 New finds", ""]
        for i, v in enumerate(ranked_new, start=1):
            _video_lines(lines, i, v)
    else:
        lines += ["No new videos today — everything found was already "
                  "in the agent's memory. Fresh hunt tomorrow 🌙", ""]
    if ranked_seen:
        lines += ["# ↩️ Seen before — already in memory, skipped", ""]
        for i, v in enumerate(ranked_seen, start=1):
            _video_lines(lines, i, v)
    report_path = HERE / f"report-{today}.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path, ranked_new


def main():
    print("🌙 Quote Video Finder starting...")
    print("Goal: find quote videos for @the2amthinker_")
    print("Queries planned:")
    for q in make_queries(THEMES):
        print("  -", q)
    videos = collect_videos()
    print(f"Collected {len(videos)} candidate videos. Checking memory...")
    new_videos, seen_videos = split_new_and_seen(videos)
    print("Scoring the new ones...")
    report_path, ranked_new = write_report(new_videos, seen_videos)
    remember_new(new_videos)
    print(f"Done! Report written to {report_path}")
    print("Top new finds:")
    for v in ranked_new[:3]:
        print(f"  {v['creator']} — {v['url']}")
    if not ranked_new:
        print("  (none — all already remembered)")


if __name__ == "__main__":
    main()
