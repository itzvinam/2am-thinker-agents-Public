# 🎬 Video Style Guide — The 2AM Thinker

The confirmed house style for every reel. The **style stays the same**;
the **background changes with the quote**. That is the whole secret:
people recognise the page in one second, but never see the same video twice.

## The recipe

| Element | Rule |
|---|---|
| Canvas | 1080×1920 (9:16), full-bleed — art covers the entire reel, edge to edge |
| Background | Original scenic art built from the quote's context/feeling; fresh scenery, people and place every time — never repeat a scene |
| Art styles | (1) *One Colour of Feeling*: grey pencil sketch on warm cream, exactly **one** element in soft watercolour, no corner marks. (2) Seedling-style soft colourful illustration on light beige |
| People | Youth around 19–23 when people appear; artwork imperfect and human-made looking, not obviously AI-generated |
| Quote | Centred in the middle, elegant serif italic, revealing **word by word**; divider + `— the 2am thinker` signature beneath |
| Readability | Soft cream panel + light text shadow behind the quote, so it reads over any scenery |
| Motion | Still art; gentle motion only *around* it (particles, glow). **No zooming-forward, no camera moves** |
| Particles | One mood per video, seeded-unique: golden **dust**, slow **rain**, or breathing **glow** (`--style auto`) |
| Sound | Quiet ambient bed generated in code (SciPy): soft rain/wind + warm pad chord. Never copyrighted music |
| Duration | ~6–7 seconds — long enough to read twice, short enough to loop |
| Caption | Tiny: `real 🌙` + a few reach tags. The quote does the work |

## Scenery by feeling

Pick the landscape from the quote's emotion, not from a fixed template.
The illustration itself should tell the quote before a word is read.

| Feeling | Scenery ideas | Particle mood | Example quote |
|---|---|---|---|
| Sad / heavy | Rain over the sea, grey valley, empty platform at dusk | rain | "people will see your aggression, ignorance and selfishness but will not understand who made you like this" |
| Hopeful / healing | Sunrise breaking over a hill, flower pushing through snow, light through parting clouds | dust | "don't carry it all tonight. give it time — even the heaviest days learn how to pass." |
| Love / longing | Prayer flags over a mountain river, two lights across water, red thread between hands | glow | "this year taught me: the tighter you hold people, the faster your peace slips away." |
| Bitter truth / letting go | Vast sunset sea with tiny boats, one boat sailing away, empty road | dust | "stop begging to matter in places that would move on fine without you." |
| Comfort / staying | A small lamp in a window, a scarf shared in snow, hands mending a torn heart | glow | "some people don't fix you. they stay until you heal." |
| Quiet growth | Seedling through cracked earth with one small rain cloud, winter flower in snow | dust | "some hearts heal like winter flowers — quietly, and in their own time." |

## Uniqueness, mechanically

`beautify_reel.py` varies each render by seed: particle mood and placement,
panel opacity, quote height around centre, film grain, ambient chord and
rain level. No seed → a fresh variation, printed after rendering.
Pass `--seed <n>` to reproduce a look you loved, exactly.

```bash
python beautify_reel.py --image art.png --quote "your quote here." --out reel.mp4
# defaults: --layout fullbleed --style auto · older card look: --layout card
# art with a painted quote at the top? add --crop-top 0.30
```

## Hard rules (never break)

1. **Original everything** — found videos are for ideas, feeling and format
   only. Never cut, copy or re-upload anyone's footage, words or music.
2. **Preview first** — a human approves every post; agents never post alone.
3. **One post at a time** — quality over batches.
4. **Relatable over famous** — a real line people feel beats a famous line
   people scroll past.
