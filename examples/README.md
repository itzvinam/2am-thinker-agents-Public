# 🖼️ Examples — quote + scenery pairings

Text-only examples (no media binaries in this repo). Each one is a real
pairing in the house style: the scenery is chosen from the quote's feeling,
the quote sits centred and reveals word by word over the full-bleed art.
See [docs/STYLE.md](../docs/STYLE.md) for the rules behind these.

## 1. Hopeful / healing — sunrise hill
- **Quote:** "don't carry it all tonight. give it time — even the heaviest days learn how to pass."
- **Art:** seedling-style illustration; a youth on a small grassy hill watching golden sunrise break through parting grey-blue clouds, tiny birds and wildflowers.
- **Mood:** golden dust, warm pad. *A heavy night passing; light coming with time.*

## 2. Sad / bitter — cracked stone
- **Quote:** "people will see your aggression, ignorance and selfishness but will not understand who made you like this"
- **Art:** One Colour of Feeling; grey pencil sketch of a youth drawn like cracked stone, blurred judging silhouettes behind him — only the warm amber glow from the crack over his heart is coloured.
- **Mood:** slow rain. *They judge the wall, never ask who built it.*

## 3. Love / letting go — prayer flags
- **Quote:** "this year taught me: the tighter you hold people, the faster your peace slips away."
- **Art:** One Colour of Feeling; quiet grey mountain valley with a winding river, prayer flags strung across the foreground — only the flags are in soft watercolour.
- **Mood:** wind-blown dust. *Let the river move; don't grip.*

## 4. Bitter truth — sunset sea
- **Quote:** "stop begging to matter in places that would move on fine without you."
- **Art:** seedling-style watercolour; vast sea at dusk filling the frame, orange-rose sky, tiny boats on the horizon, one lone boat sailing away leaving a wake.
- **Mood:** golden dust. *The world is wide; your worth isn't decided by one shore.*

## 5. Comfort / staying — red thread
- **Quote:** "some people don't fix you. they stay until you heal."
- **Art:** One Colour of Feeling; grey sketch of two hands, only the red thread stitching between them coloured, soft warm glow breathing around it.
- **Mood:** glow. *Mending takes time, and someone stays for all of it.*

## 6. Quiet growth — winter flower
- **Quote:** "some hearts heal like winter flowers — quietly, and in their own time."
- **Art:** seedling-style illustration; one pink flower blooming through snow, sunlight, frosty butterflies.
- **Mood:** dust. *Healing on its own schedule, not the world's.*

---

### Make one yourself

```bash
python beautify_reel.py --image your-art.png \
  --quote "your quote here." --out reel.mp4
```

Bring original art whose scenery matches your quote's feeling — the
beautifier handles the full-bleed layout, word-by-word reveal, unique
particle mood and ambient sound.
