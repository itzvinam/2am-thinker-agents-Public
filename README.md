# 🌙 2AM Thinker Agents

Three small AI agents that run the [@the2amthinker_](https://www.instagram.com/the2amthinker_) quotes page — *verses whispered after midnight.*

The page posts relatable, sad-but-real quotes as short reels. These agents find the feeling, make it beautiful, and learn what works. **Every post is previewed and approved by a human before it goes live** — the agents prepare, the human decides.

## The three agents

### 🔎 Quote Video Finder — `agent.py`
Finds quote videos people already love, scores them for fit with the page's style, and writes a dated report of the best ideas.

- `memory_store.py` — a ChromaDB memory of every video already seen, so ideas never repeat
- `transcribe.py` — faster-whisper "ears" that transcribe spoken quote reels
- **Copyright rule:** found videos are for ideas, feeling and format only — never cut or copied. Everything posted is recreated originally.

### 🎬 Reel Beautifier — `beautify_reel.py`
Turns original quote art into an attractive 1080×1920 reel:

- **Full-bleed layout** — background art covers the whole reel, quote sits in the middle
- **Word-by-word quote reveal**, so viewers stay till the last word
- Gentle moving background (rain or golden dust), vignette + film grain
- Soft ambient sound generated in code with SciPy — no copyrighted audio

```bash
python beautify_reel.py --layout fullbleed --style dust --duration 7 \
  --image art.png --quote "your quote here" --out reel.mp4
```

`make_reel.py` and `make_video_reel.py` are the earlier card-style and moving-background makers.

### 📈 Reach Analyst — `reach_analyst.py`
Reads post insights, finds the pattern (which formats, themes and captions actually reach people), and draws reach charts with Matplotlib so the next post is smarter than the last.

## How a post happens

1. **Find** — Quote Video Finder surfaces a relatable feeling that's working
2. **Create** — original art in one of two house styles: *One Colour of Feeling* (grey pencil sketch, exactly one element in watercolour) or soft seedling-style illustration; background always built from the quote's meaning
3. **Beautify** — Reel Beautifier renders the word-by-word full-bleed video
4. **Approve** — human sees the preview first; nothing posts without a yes
5. **Learn** — Reach Analyst tracks views/shares/saves and feeds the pattern back

## Setup

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Run

```bash
.venv/bin/python agent.py            # score candidates in results.json, write today's report
.venv/bin/python beautify_reel.py --help
.venv/bin/python reach_analyst.py
```

Copy `results.example.json` to `results.json` and fill it with candidate videos to score.

## Built with

MoviePy · faster-whisper · ChromaDB · yt-dlp · Pillow · OpenCV · SciPy · Matplotlib — all free and open-source.

*Made by [itzvinam](https://github.com/itzvinam) with Muse. 🌙*

## House video style — fullbleed scenic (default since 2026-12-15) 🏔️
Inspired by viral quote reels (still scenic background, centred quote,
quiet music) — recreated **originally**, never copying anyone's
footage, words or music:

1. **Background covers the whole reel** (1080×1920, edge to edge).
   Scenery is built from the quote's context/feeling, in One Colour
   of Feeling or seedling art style — fresh scenery every time.
2. **Quote centred in the middle**, elegant serif italic, revealing
   **word by word** over a soft cream panel + text shadow for
   readability over scenic art. Divider + signature under it.
3. **Quiet ambient sound made in code** (SciPy): soft rain/wind +
   warm pad chord. No copyrighted music, ever.
4. **Every video unique**: `--style auto` (default) picks dust, rain
   or glow per video; panel opacity, quote height and ambient chord
   vary by `--seed` (same seed = same look; printed for reuse).
5. Still art, gentle motion only around it — no zooming-forward.

```
python beautify_reel.py --image <our-art> --crop-top 0.30 \
    --quote "your quote here." --out <reel.mp4>
# defaults: --layout fullbleed --style auto · older look: --layout card
```

### Which agent does what
- **Quote Video Finder** — finds relatable quote ideas/feeling/format
  inspiration, never repeats, never copies.
- **Reel Beautifier** — attractive, unique fullbleed video editing.
- **Reach Analyst** — learns from insights what works.
- Posting stays human-approved: preview first, post only on yes.
