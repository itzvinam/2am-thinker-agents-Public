#!/usr/bin/env python3
"""
beautify_reel.py — the Reel Beautifier ✨🌙

Takes OUR OWN art + a quote and makes a prettier reel than a plain still:
  1. gentle image enhancement (OpenCV, already installed — Apache-2.0)
  2. soft vignette + living film grain (drawn in code)
  3. slow rain streaks drifting down (drawn in code, no clips)
  4. the quote revealing WORD BY WORD — this holds the eye to the end,
     and finishing a reel (completion) is what Instagram rewards most
  5. an original ambient sound bed made in code: soft rain noise +
     a warm piano-like pad chord, shaped with SciPy filters
     (SciPy = BSD-3 licence, free). No copyrighted music, ever —
     Vinam's copyright rule: we recreate originally.

No zooming-forward (Vinam doesn't like it). Art stays still.

Run it (from this folder):
    .venv/bin/python beautify_reel.py
        -> sample: red umbrella art + its quote, rain + word reveal
           -> ~/workspace/your_files/sample-beautified-reel.mp4 (+ cover)

    .venv/bin/python beautify_reel.py --quote "your quote here." \
        --image ~/workspace/proactivity/some-art.jpg --crop-top 0 \
        --out ~/workspace/your_files/my-beautified-reel.mp4

DEFAULT STYLE (Vinam, 2026-12-15): fullbleed — scenic background built
from the quote's context covers the ENTIRE 1080x1920 reel, quote centred
in the middle revealing word by word, quiet original ambient sound.
Every video is unique: particle mood (dust/rain/glow), panel opacity,
quote height and ambient chord vary per --seed (random if not given,
printed so a liked look can be reproduced exactly).

Knobs: --crop-top 0.28 (drop painted words at top of art; 0 = keep all)
       --crop-bottom 0.07 (drop painted signature at bottom)
       --duration 6  --no-audio  --style auto|rain|dust|glow|none
       --seed 42   (same seed = same unique variation)
       --layout fullbleed|card
           fullbleed = DEFAULT. Art covers whole reel, quote centred.
           card      = art card on paper, quote below (older look)
"""

import argparse
import math
import os
import random
import sys
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "vendor", "moviepy"))  # cloned MoviePy

import cv2                      # OpenCV: enhancement, vignette, grain
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from moviepy import AudioArrayClip, VideoClip

# --- Defaults: edit these to change the sample ------------------------------
DEFAULT_IMAGE = os.path.expanduser(                                   # <-- CHANGE ME
    "~/workspace/proactivity/one-colour-umbrella-post.jpg")
DEFAULT_QUOTE = ("in a world full of people, "                        # <-- CHANGE ME
                 "my eyes will always search for you.")
DEFAULT_SIGNATURE = "— the 2am thinker"                               # <-- CHANGE ME

WIDTH, HEIGHT, FPS = 1080, 1920, 30
FONT = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"
TEXT_COLOUR = (59, 51, 42)          # warm dark brown on cream
SAMPLE_RATE = 44100


# ---------------------------------------------------------------------------
# 1) Enhance the art a little (never change what it IS, just help it shine)
# ---------------------------------------------------------------------------
def enhance_art(image_path, crop_top, crop_bottom):
    """Crop painted words, then mild contrast/detail lift with OpenCV."""
    img = Image.open(image_path).convert("RGB")
    w, h = img.size
    img = img.crop((0, int(h * crop_top), w, int(h * (1 - crop_bottom))))
    arr = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
    # CLAHE = gentle local contrast; clipLimit low so pencil stays soft.
    lab = cv2.cvtColor(arr, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    l = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8)).apply(l)
    arr = cv2.cvtColor(cv2.merge((l, a, b)), cv2.COLOR_LAB2BGR)
    # Unsharp mask: a whisper of detail back into the sketch lines.
    blur = cv2.GaussianBlur(arr, (0, 0), 3)
    arr = cv2.addWeighted(arr, 1.25, blur, -0.25, 0)
    return Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGR2RGB))


def paper_colour(art):
    """Sample the cream paper colour from the art's corners."""
    small = np.array(art.resize((60, 60))).astype(float)
    corners = np.concatenate([small[:6, :6].reshape(-1, 3),
                              small[:6, -6:].reshape(-1, 3),
                              small[-6:, :6].reshape(-1, 3)])
    return tuple(int(c) for c in np.median(corners, axis=0))


# ---------------------------------------------------------------------------
# 2) Original ambient sound: rain + warm pad, shaped by SciPy filters
# ---------------------------------------------------------------------------
def make_ambient_audio(duration, style, seed=7, calm=False):
    """Rain = filtered noise. Pad = soft sine chord (A minor add9).
    100% generated in code, so it is ours — no music copyright at all."""
    from scipy.signal import butter, sosfilt  # SciPy, BSD-3 licence

    n = int(duration * SAMPLE_RATE)
    t = np.arange(n) / SAMPLE_RATE
    rng = np.random.default_rng(seed)

    # Rain: white noise through a low-pass filter sounds like soft rain.
    noise = rng.standard_normal(n)
    sos = butter(4, 1400, btype="lowpass", fs=SAMPLE_RATE, output="sos")
    rain = sosfilt(sos, noise)
    rain_level = (0.02 if calm else 0.16 if style == "rain" else 0.05) * float(rng.uniform(0.8, 1.15))
    rain = rain / (np.max(np.abs(rain)) + 1e-9) * rain_level
    # Slow swells so the rain breathes instead of hissing flat.
    rain *= 0.75 + 0.25 * np.sin(2 * math.pi * 0.07 * t)

    # Pad: one sad-but-warm chord, chosen by seed so no two vids sound
    # identical. A-minor add9 / F-major add9 / D-minor add9 / C-major add9.
    chords = [[110.0, 164.81, 246.94, 261.63, 329.63],
              [87.31, 130.81, 196.0, 220.0, 261.63],
              [73.42, 110.0, 164.81, 174.61, 220.0],
              [98.0, 146.83, 196.0, 246.94, 293.66]]
    chord = chords[int(rng.integers(0, len(chords)))]
    pad = np.zeros(n)
    for i, freq in enumerate(chord):
        swell = 0.6 + 0.4 * np.sin(2 * math.pi * (0.05 + 0.017 * i) * t + i)
        pad += np.sin(2 * math.pi * freq * t) * swell / (i + 2)
    pad = pad / (np.max(np.abs(pad)) + 1e-9) * (0.10 if calm else 0.20)

    mix = rain + pad
    # Gentle fade in/out so the loop point is invisible.
    fade = int((1.4 if calm else 0.9) * SAMPLE_RATE)
    env = np.ones(n)
    env[:fade] = np.linspace(0, 1, fade)
    env[-fade:] = np.linspace(1, 0, fade)
    mix *= env
    # Stereo: right ear a hair later/softer = width.
    right = np.roll(mix, 900) * 0.92
    return np.column_stack([mix, right]).astype(np.float32)


# ---------------------------------------------------------------------------
# 3) Paint every frame: paper, art, vignette, grain, rain, word reveal
# ---------------------------------------------------------------------------
def build_canvas(art, bg):
    """Static base: cream paper + art with soft shadow + vignette."""
    canvas = Image.new("RGB", (WIDTH, HEIGHT), bg)
    art_w = WIDTH - 110
    art_h = int(art.height * art_w / art.width)
    art_r = art.resize((art_w, art_h), Image.LANCZOS)
    x, y = (WIDTH - art_w) // 2, 300
    shadow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        [x + 8, y + 16, x + art_w + 8, y + art_h + 16], 26, fill=(60, 45, 30, 90))
    canvas.paste(Image.alpha_composite(
        canvas.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(22))
    ).convert("RGB"), (0, 0))
    mask = Image.new("L", (art_w, art_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, art_w, art_h], 26, fill=255)
    canvas.paste(art_r, (x, y), mask)
    # Vignette: darken edges very softly (OpenCV gaussian mask).
    arr = np.array(canvas).astype(np.float32)
    kx = cv2.getGaussianKernel(WIDTH, WIDTH / 2.4)
    ky = cv2.getGaussianKernel(HEIGHT, HEIGHT / 2.4)
    vig = ky @ kx.T
    vig = vig / vig.max()
    arr *= (0.82 + 0.18 * vig)[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), y + art_h


def build_canvas_fullbleed(art, bg):
    """Art covers the whole 1080x1920 frame. If the art is too wide to
    cover-crop without losing its edges, scale to full width and extend
    the top with the art's own paper texture (sky) instead."""
    scale = max(WIDTH / art.width, HEIGHT / art.height)
    cover_w, cover_h = int(art.width * scale), int(art.height * scale)
    # Cover-crop would slice >18% off the width -> extend sky instead.
    if cover_w > WIDTH * 1.18:
        art_r = art.resize((WIDTH, int(art.height * WIDTH / art.width)),
                           Image.LANCZOS)
        canvas = Image.new("RGB", (WIDTH, HEIGHT), bg)
        canvas.paste(art_r, (0, HEIGHT - art_r.height))
        # Paper texture: stretch a clean strip from the art's top (sky),
        # feathered into the art so there is no visible seam.
        ext = HEIGHT - art_r.height
        strip = art_r.crop((0, 0, WIDTH, max(60, art_r.height // 12)))
        strip = strip.resize((WIDTH, ext + 180), Image.BILINEAR)
        strip = strip.filter(ImageFilter.GaussianBlur(6)).convert("RGBA")
        alpha = np.full((ext + 180, WIDTH), 255, np.uint8)
        alpha[ext:] = np.linspace(255, 0, 180, dtype=np.uint8)[:, None]
        strip.putalpha(Image.fromarray(alpha))
        canvas.paste(strip, (0, 0), strip)
    else:
        art_r = art.resize((cover_w, cover_h), Image.LANCZOS)
        x, y = (cover_w - WIDTH) // 2, (cover_h - HEIGHT) // 2
        canvas = art_r.crop((x, y, x + WIDTH, y + HEIGHT))
    # Vignette: darken edges very softly (OpenCV gaussian mask).
    arr = np.array(canvas).astype(np.float32)
    kx = cv2.getGaussianKernel(WIDTH, WIDTH / 2.4)
    ky = cv2.getGaussianKernel(HEIGHT, HEIGHT / 2.4)
    vig = ky @ kx.T
    vig = vig / vig.max()
    arr *= (0.82 + 0.18 * vig)[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def word_layout(quote, top_y):
    """Where each word sits, so we can reveal them one by one."""
    font = ImageFont.truetype(FONT, 60)
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    lines, line = [], ""
    for word in quote.split():
        trial = f"{line} {word}".strip()
        if probe.textlength(trial, font=font) > WIDTH - 220 and line:
            lines.append(line); line = word
        else:
            line = trial
    if line:
        lines.append(line)
    placed, y = [], top_y
    for ln in lines:
        x = (WIDTH - probe.textlength(ln, font=font)) / 2
        for word in ln.split():
            placed.append((word, x, y))
            x += probe.textlength(word + " ", font=font)
        y += 86
    return placed, font, y


def make_beautified_reel(image_path, quote, signature, out_path, cover_path,
                         crop_top, crop_bottom, duration, style, with_audio,
                         layout="fullbleed", seed=None, calm=False):
    if seed is None:
        seed = random.randrange(1, 10**9)
    rng = random.Random(seed)
    if style == "auto":   # mood picked per-video, reproducibly by seed
        style = rng.choice(["dust", "rain", "glow"])
    panel_alpha = rng.randint(150, 198)      # readability panel strength
    y_offset = rng.randint(-70, 70)          # quote sits near centre,
                                             # never in exactly same spot
    art = enhance_art(image_path, crop_top, crop_bottom)
    bg = paper_colour(art)
    if layout == "fullbleed":
        base = build_canvas_fullbleed(art, bg)
        # Centre the quote block (words + divider + signature) vertically.
        probe_words, font, probe_bottom = word_layout(quote, 0)
        block_h = probe_bottom + 34 + 58 + 52   # divider + signature zone
        top_y = (HEIGHT - block_h) // 2 + y_offset
        words, font, text_bottom = word_layout(quote, top_y)
        # Soft cream panel behind the centred quote, for readability.
        panel = (70, top_y - 56, WIDTH - 70, top_y + block_h + 6)
    else:
        base, art_bottom = build_canvas(art, bg)
        words, font, text_bottom = word_layout(quote, art_bottom + 70)
        panel = None
    sig_font = ImageFont.truetype(FONT, 40)
    drops = [(rng.uniform(0, WIDTH), rng.uniform(0, HEIGHT),
              rng.uniform(520, 820), rng.uniform(26, 60)) for _ in range(90)]
    motes = [(rng.uniform(0, WIDTH), rng.uniform(0, HEIGHT),
              rng.uniform(14, 34), rng.uniform(1.5, 3.6)) for _ in range(80)]
    orbs = [(rng.uniform(0, WIDTH), rng.uniform(0, HEIGHT),
             rng.uniform(90, 220), rng.uniform(0.05, 0.13),
             rng.uniform(0, 6.28)) for _ in range(7)]  # glow mood

    def paint(t):
        frame = base.copy()
        overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)
        if style == "rain":
            for x, y0, speed, length in drops:
                y = (y0 + speed * t) % (HEIGHT + 80) - 40
                d.line([x, y, x - 7, y + length], fill=(120, 130, 145, 70), width=2)
        elif style == "dust":
            for x, y0, speed, r in motes:
                y = (y0 - speed * t) % HEIGHT
                d.ellipse([x - r, y - r, x + r, y + r], fill=(212, 175, 105, 90))
        elif style == "glow":
            for x, y0, r, speed, phase in orbs:
                pulse = 0.65 + 0.35 * math.sin(2 * math.pi * speed * t + phase)
                y = y0 + 26 * math.sin(2 * math.pi * speed * 0.6 * t + phase)
                d.ellipse([x - r, y - r, x + r, y + r],
                          fill=(255, 214, 150, int(34 * pulse)))
            overlay = overlay.filter(ImageFilter.GaussianBlur(60))
            d = ImageDraw.Draw(overlay)
        frame = Image.alpha_composite(frame.convert("RGBA"), overlay).convert("RGB")
        if panel:  # fullbleed: cream panel fades in just before the words
            p = min(max(t / 0.7, 0.0), 1.0)
            sheet = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
            ImageDraw.Draw(sheet).rounded_rectangle(
                panel, 36, fill=bg + (int(panel_alpha * p),))
            frame = Image.alpha_composite(
                frame.convert("RGBA"),
                sheet.filter(ImageFilter.GaussianBlur(3))).convert("RGB")
        # Word-by-word reveal: each word fades in and settles 10px down.
        d = ImageDraw.Draw(frame, "RGBA")
        for i, (word, x, y) in enumerate(words):
            start = 0.55 + i * (2.6 / max(len(words), 1))
            p = min(max((t - start) / 0.45, 0.0), 1.0)
            if p > 0:
                yy = y + (1 - p) * 10
                # soft shadow first: text stays readable over scenic art
                d.text((x + 2, yy + 2), word, font=font,
                       fill=(255, 250, 238, int(140 * p)))
                d.text((x, yy), word, font=font,
                       fill=TEXT_COLOUR + (int(255 * p),))
        # Divider + signature fade in after the last word.
        p = min(max((t - 3.5) / 0.8, 0.0), 1.0)
        if p > 0:
            alpha = int(230 * p)
            d.line([WIDTH/2 - 70, text_bottom + 34, WIDTH/2 + 70, text_bottom + 34],
                   fill=TEXT_COLOUR + (alpha,), width=2)
            d.ellipse([WIDTH/2 - 5, text_bottom + 29, WIDTH/2 + 5, text_bottom + 39],
                      fill=TEXT_COLOUR + (alpha,))
            w = d.textlength(signature, font=sig_font)
            d.text(((WIDTH - w) / 2, text_bottom + 58), signature,
                   font=sig_font, fill=TEXT_COLOUR + (alpha,))
        # Living film grain: tiny random noise, different every frame.
        arr = np.array(frame).astype(np.int16)
        grain = np.random.default_rng(int(t * FPS) + 3 + seed % 100000).normal(0, 3.2, arr.shape[:2])
        arr = np.clip(arr + grain[..., None], 0, 255).astype(np.uint8)
        # Overall gentle fade in/out (loop-friendly).
        fade = min(t / 0.5, (duration - t) / 0.5, 1.0)
        return (arr * max(fade, 0.0)).astype(np.uint8)

    clip = VideoClip(paint, duration=duration)
    if with_audio:
        clip = clip.with_audio(AudioArrayClip(
            make_ambient_audio(duration, style, seed, calm=calm), fps=SAMPLE_RATE))
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    clip.write_videofile(out_path, fps=FPS, codec="libx264",
                         audio_codec="aac" if with_audio else None,
                         preset="medium", logger=None)
    Image.fromarray(paint(duration - 1.0)).save(cover_path, quality=92)
    print(f"Done 🌙 {out_path}\nCover: {cover_path}\n"
          f"layout={layout} style={style} seed={seed} "
          f"(reuse --seed {seed} for this exact look)")


def main():
    ap = argparse.ArgumentParser(description="Beautify a quote reel.")
    ap.add_argument("--image", default=DEFAULT_IMAGE)
    ap.add_argument("--quote", default=DEFAULT_QUOTE)
    ap.add_argument("--signature", default=DEFAULT_SIGNATURE)
    ap.add_argument("--out", default=os.path.expanduser(
        "~/workspace/your_files/sample-beautified-reel.mp4"))
    ap.add_argument("--crop-top", type=float, default=0.28)
    ap.add_argument("--crop-bottom", type=float, default=0.07)
    ap.add_argument("--duration", type=float, default=6.0)
    ap.add_argument("--style", choices=["auto", "rain", "dust", "glow", "none"],
                    default="auto", help="auto = seeded unique mood")
    ap.add_argument("--seed", type=int, default=None,
                    help="variation seed; random if omitted, printed after")
    ap.add_argument("--no-audio", action="store_true")
    ap.add_argument("--calm", action="store_true", help="calmer, quieter ambient bed, no rain hiss")
    ap.add_argument("--layout", choices=["fullbleed", "card"],
                    default="fullbleed", help="fullbleed is the house style")
    args = ap.parse_args()
    cover = os.path.splitext(args.out)[0] + "-cover.jpg"
    make_beautified_reel(os.path.expanduser(args.image), args.quote,
                         args.signature, os.path.expanduser(args.out), cover,
                         args.crop_top, args.crop_bottom, args.duration,
                         args.style, not args.no_audio, args.layout, args.seed, calm=args.calm)


if __name__ == "__main__":
    main()
