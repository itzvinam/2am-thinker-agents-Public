#!/usr/bin/env python3
"""
memory_store.py — the agent's MEMORY 🧠 (added 2026-12-15)
===========================================================
Before today, the agent forgot everything between runs, so it could
show Vinam the same video again and again. Now it remembers.

The memory is a small local database called ChromaDB
(https://github.com/chroma-core/chroma, Apache-2.0 licence — free).
It lives in the `memory/` folder next to this file. Nothing leaves
this computer.

How it works, in plain words:
    - Every video the agent has seen is stored as its quote/theme text
      plus its link, creator and the date first seen.
    - ChromaDB turns that text into numbers ("embeddings") that capture
      MEANING, so the agent can also ask "have we seen something that
      *feels* like this quote before?" — not just the exact same link.
    - agent.py checks this memory before writing its report, puts
      already-seen videos in a separate "seen before" section, and
      adds the new finds to memory afterwards.

Things Vinam can change:
    - MEMORY_DIR below: where the memory folder lives.
    - To wipe the memory and start fresh, delete the `memory/` folder.
      (The agent will simply start remembering from zero again.)
    - Run `.venv/bin/python memory_store.py` any time to see how many
      videos the agent remembers, and to re-seed it from results.json
      and the old report files (safe to run again — no duplicates).
"""

import hashlib
import json
import re
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
MEMORY_DIR = HERE / "memory"          # <-- CHANGE ME if you want it elsewhere
COLLECTION_NAME = "seen_videos"


def _collection():
    """Open (or create) the memory. Imported here so agent.py still
    runs with plain python3 for a quick look, even without the venv."""
    import chromadb

    client = chromadb.PersistentClient(path=str(MEMORY_DIR))
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


def _video_id(url):
    """One stable ID per link, so the same video is never stored twice."""
    return hashlib.sha256(url.strip().lower().encode()).hexdigest()[:24]


def _document(video):
    """The text ChromaDB 'reads' to understand what a video is about."""
    return " ".join(
        str(video.get(k, "")) for k in ("theme", "why_it_fits", "idea_to_take")
    ).strip() or video.get("url", "")


def is_seen(url):
    """True if this exact link is already in memory."""
    found = _collection().get(ids=[_video_id(url)])
    return len(found["ids"]) > 0


def similar(text, n=3):
    """Find remembered videos whose meaning is closest to `text`.
    Returns a list of (creator, url, theme). Handy for checking
    'have we done a quote that feels like this already?'"""
    col = _collection()
    if col.count() == 0:
        return []
    res = col.query(query_texts=[text], n_results=min(n, col.count()))
    out = []
    for meta in res["metadatas"][0]:
        out.append((meta.get("creator", "?"), meta.get("url", ""), meta.get("theme", "")))
    return out


def remember(videos, source="agent-run"):
    """Add videos to memory. Returns how many were genuinely new."""
    col = _collection()
    today = date.today().isoformat()
    new = [v for v in videos if not is_seen(v["url"])]
    if new:
        col.add(
            ids=[_video_id(v["url"]) for v in new],
            documents=[_document(v) for v in new],
            metadatas=[
                {
                    "creator": v.get("creator", "?"),
                    "url": v["url"],
                    "theme": v.get("theme", "")[:500],
                    "first_seen": today,
                    "source": source,
                }
                for v in new
            ],
        )
    return len(new)


def count():
    return _collection().count()


# ----------------------------------------------------------------------
# Seeding: teach the memory everything we already found before today,
# by reading results.json + every report-YYYY-MM-DD.md in this folder.
# ----------------------------------------------------------------------
def _videos_from_report(path):
    """Pull (creator, link, theme...) back out of an old report file."""
    videos, current = [], {}
    for line in path.read_text(encoding="utf-8").splitlines():
        head = re.match(r"## \d+\. (\S+)", line)
        if head:
            if current.get("url"):
                videos.append(current)
            current = {"creator": head.group(1)}
        elif line.startswith("- Link: "):
            current["url"] = line.removeprefix("- Link: ").strip()
        elif line.startswith("- Quote / theme: "):
            current["theme"] = line.removeprefix("- Quote / theme: ").strip()
        elif line.startswith("- Why it fits"):
            current["why_it_fits"] = line.split(": ", 1)[-1].strip()
        elif line.startswith("- Idea we can take"):
            current["idea_to_take"] = line.split(": ", 1)[-1].strip()
    if current.get("url"):
        videos.append(current)
    return videos


def seed():
    """Remember everything in results.json and the old reports.
    Safe to run again — videos already remembered are skipped."""
    total_new = 0
    results = HERE / "results.json"
    if results.exists():
        total_new += remember(
            json.loads(results.read_text(encoding="utf-8")), source="seed:results.json"
        )
    for report in sorted(HERE.glob("report-*.md")):
        total_new += remember(_videos_from_report(report), source=f"seed:{report.name}")
    return total_new


if __name__ == "__main__":
    added = seed()
    print(f"🧠 Memory seeded: {added} new video(s) added.")
    print(f"🧠 The agent now remembers {count()} video(s) in {MEMORY_DIR}")
