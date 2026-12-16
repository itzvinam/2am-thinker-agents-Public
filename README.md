# 🌙 2AM Thinker Agents

Five small AI agents that run the [@the2amthinker_](https://www.instagram.com/the2amthinker_) quotes page — *verses whispered after midnight.*

The page posts relatable, sad-but-real quotes as short reels. These agents find the feeling, make it beautiful, and learn what works. **Every post is previewed and approved by a human before it goes live** — the agents prepare, the human decides.

## ✨ The house style (our signature)

Inspired by viral quote reels — a still scenic background, a centred quote, quiet music — recreated **originally**, never copying anyone's footage, words or music:

1. **Full-bleed background** — the scenery covers the whole reel (1080×1920, edge to edge), and it **changes with the quote's feeling** every time. Sad → rain over the sea. Hopeful → sunrise on a hill. Bitter truth → a vast empty sky.
2. **Quote in the middle**, elegant serif italic, revealing **word by word** so viewers stay till the last word.
3. **Quiet ambient sound made in code** — soft rain/wind and a warm pad chord. No copyrighted audio, ever.
4. **Every video unique** — particle mood (golden dust / slow rain / breathing glow), panel, placement and chord vary per render; a seed can reproduce a liked look exactly.
5. **Still art, gentle motion only around it** — no zooming-forward.

Art is original, in one of two house styles: *One Colour of Feeling* (grey pencil sketch, exactly one element in soft watercolour) or soft seedling-style illustration on light beige. The background is always built from the quote's meaning, so the picture itself tells the quote.

📖 Full rules + scenery-by-feeling map: **[docs/STYLE.md](docs/STYLE.md)** · Worked pairings: **[examples/](examples/)**

## 🤖 The five agents

### 🔎 Quote Video Finder — `agent.py`
Finds quote videos people already love, scores them for fit with the page's style, and writes a dated report of the best ideas.

- `memory_store.py` — a ChromaDB memory of every video already seen, so ideas never repeat
- `transcribe.py` — faster-whisper "ears" that transcribe spoken quote reels
- **Copyright rule:** found videos are for ideas, feeling and format only — never cut or copied. Everything posted is recreated originally.

### 🎬 Reel Beautifier — `beautify_reel.py`
Turns original quote art into an attractive, unique 1080×1920 reel in the house style above. `make_reel.py` and `make_video_reel.py` are the earlier card-style and moving-background makers, kept for reference.

### 🎨 Background Painter — `background_painter.py`
Given a quote, detects its feeling (sad / hopeful / love / bitter / comfort / overthinking), plans fresh scenery in a house art style with an image prompt, picks the particle mood, and enforces the **single-use rule**: a background once used can never be used again (`used_backgrounds.json` registry; planning refuses repeats). Art generation itself is done by an image model from the prompt; the painter can also animate supplied art into a background loop.

### 🚀 Full Pipeline — `pipeline.py`
One command: quote → feeling → background plan → full-bleed centred word-by-word reel with calm ambient sound → caption with reach tags → preview summary. **Preview-first: it never posts.**

### 📈 Reach Analyst — `reach_analyst.py`
Reads post insights, finds the pattern (which formats, themes and captions actually reach people), and draws reach charts with Matplotlib so the next post is smarter than the last.

## 🔄 How a post happens

1. **Find** — Quote Video Finder surfaces a relatable feeling that's working
2. **Create** — an original quote + original art whose scenery matches its feeling
3. **Beautify** — Reel Beautifier renders the full-bleed, word-by-word video
4. **Approve** — a human sees the preview first; nothing posts without a yes
5. **Learn** — Reach Analyst tracks views/shares/saves and feeds the pattern back

## 🚀 Quickstart

```bash
git clone https://github.com/itzvinam/2am-thinker-agents-Public.git
cd 2am-thinker-agents-Public
python -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Make your first reel (bring your own art image):

```bash
.venv/bin/python beautify_reel.py \
  --image art.png \
  --quote "don't carry it all tonight. give it time — even the heaviest days learn how to pass." \
  --out reel.mp4
# defaults: --layout fullbleed --style auto (unique mood) --duration 6
# liked the look? reuse the printed --seed to reproduce it exactly
```

Run the other agents:

```bash
python3 background_painter.py --quote "you were my whole story. i was just a page in yours."
.venv/bin/python pipeline.py --quote "you were my whole story. i was just a page in yours." --art art.webp --out reel.mp4
.venv/bin/python agent.py            # score candidates in results.json, write today's report
.venv/bin/python reach_analyst.py    # insights patterns + reach chart
.venv/bin/python beautify_reel.py --help
```

Copy `results.example.json` to `results.json` and fill it with candidate videos to score.

## 🗺️ Roadmap ideas

- [x] Auto-pick scenery mood from quote sentiment (Background Painter + Full Pipeline)
- [ ] Caption/tag suggestions scored by Reach Analyst history
- [ ] A small gallery of past renders (seeds + quotes) to reuse winning looks
- [ ] Weekly reach digest the finder can learn from automatically
- [ ] More particle moods: snowfall, falling petals, starfield

## 🧰 Built with

MoviePy · faster-whisper · ChromaDB · yt-dlp · Pillow · OpenCV · SciPy · Matplotlib — all free and open-source.

*Made by [itzvinam](https://github.com/itzvinam) with Muse. 🌙*
