#!/usr/bin/env python3
"""
make_video_reel.py — our quote reel with a MOVING background 🌙✨

make_reel.py makes a still, quiet reel. This file is its sister: the
background itself is alive — soft golden dust / tiny warm lights drift
slowly upward over warm cream paper, like a quiet night breathing —
while OUR OWN artwork sits in the middle and the quote fades in below.

Where does the moving background come from? We draw it ourselves, in
code, frame by frame (Pillow + numpy). No downloaded clips, nobody
else's video — Vinam's copyright rule: found videos are for ideas
only, we always recreate originally. The video assembly is MoviePy,
the free public GitHub repo we already cloned into vendor/:
    https://github.com/Zulko/moviepy   (MIT licence — free to use)

No zooming-forward effect (Vinam doesn't like that). The art stays
still; only the background dust drifts, gently.

How Vinam runs it (from this folder):
    .venv/bin/python make_video_reel.py
        -> makes the sample: red-thread art + its quote, drifting dust

    .venv/bin/python make_video_reel.py --quote "your new quote here." \\
        --image ~/workspace/proactivity/some-art.jpg \\
        --out ~/workspace/your_files/my-video-reel.mp4

Handy knobs:
    --style dust    golden dust drifting up        (default)
    --style rain    soft slow rain streaks falling
    --style glow    only a slow warm glow breathing, no particles
    --crop-top 0.27 drop the top 27% of the art (use when the picture
                    already has words painted at the top, like the
                    red-thread art; use 0 to keep the whole picture)
    --duration 5    seconds

To change the default quote or picture, edit the three lines
marked  <-- CHANGE ME  below. That's it.
"""

import argparse
import math
import os
import random
import sys
import textwrap

# --- Use the MoviePy copy we cloned from GitHub (vendor/moviepy) ----------
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "vendor", "moviepy"))

import numpy as np
from moviepy import CompositeVideoClip, ImageClip, TextClip, VideoClip
from moviepy.video import fx as vfx
from PIL import Image, ImageDraw, ImageFilter

# --- Defaults: edit these three lines to change the sample -----------------
DEFAULT_IMAGE = os.path.expanduser(                                   # <-- CHANGE ME
    "~/workspace/proactivity/"
    "media-generation-2am-thinker-red-thread-preview-0-"
    "a8c616f0-154c-41bd-9000-b82536a2ce09.webp")
DEFAULT_QUOTE = "some people don't fix you. they stay until you heal."  # <-- CHANGE ME
DEFAULT_SIGNATURE = "— the 2am thinker"                               # <-- CHANGE ME

# Reel shape: 1080 wide x 1920 tall is Instagram's full-screen 9:16.
WIDTH, HEIGHT = 1080, 1920
DURATION = 5.0          # seconds — long enough to read, short like our reels
FPS = 30
FONT = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"  # elegant serif
TEXT_COLOUR = "#3b332a"  # warm dark brown, soft on cream


# --------------------------------------------------------------------------
# 1) The animated background, drawn by us in code (no clips, no downloads)
# --------------------------------------------------------------------------
def make_background(style, base_colour, duration):
    """
    Return a MoviePy VideoClip of the moving background.

    MoviePy asks this function "what does time t look like?" for every
    frame, and we paint that frame with Pillow. Same seed every run,
    so the dust always drifts the same gentle way.
    """
    rng = random.Random(2)  # seed 2 — for 2am, obviously 🌙

    # Each dust mote: where it starts, how big, how fast, its colour.
    # Mostly warm gold; a few faint red ones echo the red thread.
    motes = []
    for _ in range(130):
        red = rng.random() < 0.12
        motes.append({
            "x": rng.uniform(0, WIDTH),
            "y": rng.uniform(0, HEIGHT),
            "r": rng.uniform(2.0, 7.5),
            "speed": rng.uniform(14, 42),        # pixels per second, upward
            "sway": rng.uniform(6, 26),          # sideways drift amount
            "phase": rng.uniform(0, math.tau),
            "colour": (196, 90, 82) if red else (214, 172, 106),
            "alpha": rng.uniform(70, 185),
        })
    # Rain streaks (only used by --style rain).
    drops = [{
        "x": rng.uniform(0, WIDTH),
        "y": rng.uniform(0, HEIGHT),
        "len": rng.uniform(26, 60),
        "speed": rng.uniform(320, 560),          # pixels per second, down
        "alpha": rng.uniform(35, 90),
    } for _ in range(110)]

    # The plain warm-cream paper everything is painted on, with a soft
    # vertical gradient so it never looks flat or digital.
    top = np.array(base_colour, dtype=float)
    bottom = np.clip(top * 0.94 + np.array([10, 4, -4]), 0, 255)
    gradient = np.linspace(0, 1, HEIGHT)[:, None, None]
    paper = (top[None, None, :] * (1 - gradient)
             + bottom[None, None, :] * gradient)
    paper = np.repeat(paper, WIDTH, axis=1)

    # Soft radial falloff for the breathing glow (1 in the middle,
    # fading smoothly to 0 at the edges — no hard circle outline).
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH]
    dist = np.sqrt(((xx - WIDTH / 2) / 620.0) ** 2
                   + ((yy - 760) / 520.0) ** 2)
    glow_falloff = np.clip(1.0 - dist, 0, 1) ** 2
    glow_colour = np.array([255, 216, 152], dtype=float)

    def paint_frame(t):
        """Paint one frame of the background at time t (seconds)."""
        # A slow warm glow that breathes behind the art (all styles).
        breathe = 0.5 + 0.5 * math.sin(t * math.tau / duration)
        glow_a = (0.10 + 0.09 * breathe) * glow_falloff[:, :, None]
        base = paper * (1 - glow_a) + glow_colour[None, None, :] * glow_a
        frame = Image.fromarray(
            np.clip(base, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
        layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        draw = ImageDraw.Draw(layer)

        if style == "dust":
            for m in motes:
                # Rise slowly, wrap around to the bottom, sway sideways,
                # and twinkle (fade in/out) so it feels alive, not busy.
                y = (m["y"] - m["speed"] * t) % HEIGHT
                x = m["x"] + m["sway"] * math.sin(m["phase"] + t * 0.5)
                twinkle = 0.55 + 0.45 * math.sin(m["phase"] * 3 + t * 1.6)
                a = int(m["alpha"] * twinkle)
                r = m["r"]
                draw.ellipse([x - r, y - r, x + r, y + r],
                             fill=m["colour"] + (a,))
        elif style == "rain":
            for d in drops:
                y = (d["y"] + d["speed"] * t) % (HEIGHT + 80) - 40
                draw.line([d["x"], y, d["x"] - 6, y + d["len"]],
                          fill=(120, 130, 145, int(d["alpha"])), width=2)
        # style == "glow": just the breathing glow above, nothing else.

        # Blur the particle layer a touch so every mote is soft-edged.
        layer = layer.filter(ImageFilter.GaussianBlur(3))
        frame.alpha_composite(layer)
        return np.array(frame.convert("RGB"))

    return VideoClip(paint_frame, duration=duration)


# --------------------------------------------------------------------------
# 2) Prepare our artwork (crop painted words off the top if asked)
# --------------------------------------------------------------------------
def background_colour(image_path):
    """Sample the artwork's corner colour so the canvas matches the art."""
    with Image.open(image_path) as im:
        return im.convert("RGB").getpixel((5, 5))


def prepare_art(image_path, crop_top_fraction, tmp_path):
    """
    Save a copy of the artwork, optionally dropping its top part.

    The red-thread art already has the quote painted at the top.
    crop_top_fraction=0.27 drops that painted text (top 27%) and keeps
    the drawing, so this script can write the quote itself, cleanly,
    below the art. Use 0 to keep the whole picture.
    """
    with Image.open(image_path) as im:
        im = im.convert("RGB")
        if crop_top_fraction > 0:
            im = im.crop((0, int(im.height * crop_top_fraction),
                          im.width, im.height))
        im.save(tmp_path, quality=95)
        return im.size  # (width, height) of the prepared art


# --------------------------------------------------------------------------
# 3) Stack background + art + quote + signature into one reel
# --------------------------------------------------------------------------
def make_video_reel(image_path, quote, signature, out_path, cover_path,
                    duration=DURATION, crop_top_fraction=0.27, style="dust"):
    """Build the reel and save it. Returns (out_path, cover_path)."""
    bg = background_colour(image_path)
    tmp_art = os.path.join(HERE, "_art_prepared_video.jpg")
    art_w, art_h = prepare_art(image_path, crop_top_fraction, tmp_art)

    # 1) The living background: drifting dust over warm cream.
    background = make_background(style, bg, duration)

    # 2) Our artwork, centred in the upper half. Sized so the quote,
    #    divider and signature all fit below it without crowding.
    art_display_w = 800
    scaled_h = int(art_display_w * art_h / art_w)
    if scaled_h > 1120:  # very tall art: shrink to leave room for words
        scaled_h = 1120
        art_display_w = int(scaled_h * art_w / art_h)
    art_top = 150
    art = (
        ImageClip(tmp_art)
        .resized(width=art_display_w)
        .with_position(("center", art_top))
        .with_duration(duration)
        .with_effects([vfx.CrossFadeIn(0.8)])       # gentle fade-in
    )

    # 3) The quote under the art, fading in just after it.
    wrapped = "\n".join(textwrap.wrap(quote, width=26))
    quote_top = art_top + scaled_h + 80
    quote_clip = (
        TextClip(font=FONT, text=wrapped, font_size=62,
                 color=TEXT_COLOUR, size=(WIDTH - 160, None),
                 method="caption", text_align="center")
        .with_position(("center", quote_top))
        .with_start(0.6)
        .with_duration(duration - 0.6)
        .with_effects([vfx.CrossFadeIn(1.0)])
    )

    # 4) Tiny divider + signature (our house style).
    divider = (
        # DejaVu Sans for this line only: it has the ◆ diamond glyph,
        # the serif italic font above does not.
        TextClip(font="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 text="—  ◆  —", font_size=30,
                 color=TEXT_COLOUR, size=(WIDTH - 160, None),
                 method="caption", text_align="center")
        .with_position(("center", quote_top + quote_clip.h + 34))
        .with_start(1.1)
        .with_duration(duration - 1.1)
        .with_effects([vfx.CrossFadeIn(1.0)])
    )
    sign = (
        TextClip(font=FONT, text=signature, font_size=40,
                 color=TEXT_COLOUR, size=(WIDTH - 160, None),
                 method="caption", text_align="center")
        .with_position(("center", quote_top + quote_clip.h + 108))
        .with_start(1.1)
        .with_duration(duration - 1.1)
        .with_effects([vfx.CrossFadeIn(1.0)])
    )

    # 5) Stack everything and save. The background moves; the art and
    #    words stay perfectly still — no zoom, no shake.
    reel = CompositeVideoClip(
        [background, art, quote_clip, divider, sign], size=(WIDTH, HEIGHT)
    ).with_duration(duration)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    reel.write_videofile(
        out_path, fps=FPS, codec="libx264", audio=False,
        ffmpeg_params=["-pix_fmt", "yuv420p"], logger=None,
    )
    # Cover image = a late frame, everything faded in, dust mid-drift.
    reel.save_frame(cover_path, t=duration - 0.4)
    os.remove(tmp_art)
    return out_path, cover_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Make a quote reel with an animated background.")
    parser.add_argument("--image", default=DEFAULT_IMAGE, help="artwork file")
    parser.add_argument("--quote", default=DEFAULT_QUOTE, help="quote text")
    parser.add_argument("--signature", default=DEFAULT_SIGNATURE)
    parser.add_argument("--style", default="dust",
                        choices=["dust", "rain", "glow"],
                        help="moving background: dust, rain or glow")
    parser.add_argument("--out", default=os.path.expanduser(
        "~/workspace/your_files/sample-video-background-reel.mp4"))
    parser.add_argument("--cover", default=os.path.expanduser(
        "~/workspace/your_files/sample-video-background-reel-cover.jpg"))
    parser.add_argument("--duration", type=float, default=DURATION)
    parser.add_argument("--crop-top", type=float, default=0.27,
                        help="drop this top fraction of the art "
                             "(0.27 removes words painted at the top of "
                             "the red-thread art; use 0 to keep it all)")
    args = parser.parse_args()

    print(f"Art:   {args.image}")
    print(f"Quote: {args.quote}")
    print(f"Background style: {args.style} (drawn in code, no clips)")
    out, cover = make_video_reel(
        args.image, args.quote, args.signature, args.out, args.cover,
        duration=args.duration, crop_top_fraction=args.crop_top,
        style=args.style)
    print(f"Reel saved:  {out}")
    print(f"Cover saved: {cover}")
