#!/usr/bin/env python3
"""
make_reel.py — turn OUR OWN artwork + a quote into a quiet 9:16 reel 🌙

This is the second half of Vinam's agent. agent.py *finds* quote videos
for inspiration; this file *makes* our own original reel from our own art.
We never cut other people's clips (Vinam's rule: avoid copyright).

The video editing is done by MoviePy, a free public GitHub project:
    https://github.com/Zulko/moviepy   (MIT licence — free to use)
We cloned it into the vendor/ folder next to this file, so the code we
run is exactly the code from that repo.

How it works, in plain words:
    1. Open the artwork image.
    2. Put it on a tall 1080x1920 canvas (the reel / 9:16 shape),
       using the artwork's own background colour so it blends in.
    3. Write the quote under the art in an elegant serif font.
    4. Fade the art in gently, then fade the words in a moment later.
       No zooming, no shaking — still and quiet, like our page.
    5. Save an MP4 video + a cover JPG.

How Vinam runs it (from this folder):
    .venv/bin/python make_reel.py
        -> makes the sample reel with the default art + quote below

    .venv/bin/python make_reel.py --quote "your new quote here." \
        --image ~/workspace/proactivity/some-art.jpg \
        --out ~/workspace/your_files/my-reel.mp4

To change the default quote or picture, just edit the three lines
marked  <-- CHANGE ME  below. That's it.
"""

import argparse
import os
import sys
import textwrap

# --- Use the MoviePy copy we cloned from GitHub (vendor/moviepy) ----------
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "vendor", "moviepy"))

from moviepy import ColorClip, CompositeVideoClip, ImageClip, TextClip
from moviepy.video import fx as vfx
from PIL import Image

# --- Defaults: edit these three lines to change the sample -----------------
DEFAULT_IMAGE = os.path.expanduser(
    "~/workspace/proactivity/grow-through-post.jpg")          # <-- CHANGE ME
DEFAULT_QUOTE = "grow through what you go through."          # <-- CHANGE ME
DEFAULT_SIGNATURE = "— the 2am thinker"                      # <-- CHANGE ME

# Reel shape: 1080 wide x 1920 tall is Instagram's full-screen 9:16.
WIDTH, HEIGHT = 1080, 1920
DURATION = 5.0          # seconds — long enough to read, short like our reels
FPS = 30
FONT = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"  # elegant serif
TEXT_COLOUR = "#3b332a"  # warm dark brown, soft on cream


def background_colour(image_path):
    """Sample the artwork's corner colour so the canvas matches the art."""
    with Image.open(image_path) as im:
        return im.convert("RGB").getpixel((5, 5))


def prepare_art(image_path, keep_top_fraction, tmp_path):
    """
    Save a copy of the artwork, optionally keeping only its top part.

    Why? Some of our art already has the quote painted into the picture.
    keep_top_fraction=0.76 keeps the top 76% (the drawing) and drops the
    painted words, so this script can write the quote itself, cleanly.
    Use 1.0 to keep the whole picture.
    """
    with Image.open(image_path) as im:
        im = im.convert("RGB")
        if keep_top_fraction < 1.0:
            im = im.crop((0, 0, im.width, int(im.height * keep_top_fraction)))
        im.save(tmp_path, quality=95)
        return im.size  # (width, height) of the prepared art


def make_reel(image_path, quote, signature, out_path, cover_path,
              duration=DURATION, keep_top_fraction=1.0):
    """Build the reel and save it. Returns (out_path, cover_path)."""
    bg = background_colour(image_path)
    tmp_art = os.path.join(HERE, "_art_prepared.jpg")
    art_w, art_h = prepare_art(image_path, keep_top_fraction, tmp_art)

    # 1) The tall cream canvas everything sits on.
    canvas = ColorClip(size=(WIDTH, HEIGHT), color=bg, duration=duration)

    # 2) The artwork, stretched to the full width, placed in the upper half.
    scaled_h = int(WIDTH * art_h / art_w)  # art height once scaled to full width
    art = (
        ImageClip(tmp_art)
        .resized(width=WIDTH)
        .with_position(("center", 240))
        .with_duration(duration)
        .with_effects([vfx.CrossFadeIn(0.8)])       # gentle fade-in
    )

    # 3) The quote, wrapped onto short lines, fading in just after the art.
    wrapped = "\n".join(textwrap.wrap(quote, width=26))
    quote_clip = (
        TextClip(font=FONT, text=wrapped, font_size=64,
                 color=TEXT_COLOUR, size=(WIDTH - 160, None),
                 method="caption", text_align="center")
        .with_position(("center", 240 + scaled_h + 90))
        .with_start(0.6)
        .with_duration(duration - 0.6)
        .with_effects([vfx.CrossFadeIn(1.0)])
    )

    # 4) A tiny divider + signature under the quote (our house style).
    divider = (
        # DejaVu Sans for this line only: it has the ◆ diamond glyph,
        # the serif italic font above does not.
        TextClip(font="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 text="—  ◆  —", font_size=30,
                 color=TEXT_COLOUR, size=(WIDTH - 160, None),
                 method="caption", text_align="center")
        .with_position(("center", 240 + scaled_h + 90 + quote_clip.h + 36))
        .with_start(1.1)
        .with_duration(duration - 1.1)
        .with_effects([vfx.CrossFadeIn(1.0)])
    )
    sign = (
        TextClip(font=FONT, text=signature, font_size=40,
                 color=TEXT_COLOUR, size=(WIDTH - 160, None),
                 method="caption", text_align="center")
        .with_position(("center", 240 + scaled_h + 90 + quote_clip.h + 110))
        .with_start(1.1)
        .with_duration(duration - 1.1)
        .with_effects([vfx.CrossFadeIn(1.0)])
    )

    # 5) Stack canvas + art + words into one video and save it.
    reel = CompositeVideoClip(
        [canvas, art, quote_clip, divider, sign], size=(WIDTH, HEIGHT)
    ).with_duration(duration)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    reel.write_videofile(
        out_path, fps=FPS, codec="libx264", audio=False,
        ffmpeg_params=["-pix_fmt", "yuv420p"], logger=None,
    )
    # Cover image = the final, fully-faded-in frame.
    reel.save_frame(cover_path, t=duration - 0.1)
    os.remove(tmp_art)
    return out_path, cover_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Make a quiet quote reel.")
    parser.add_argument("--image", default=DEFAULT_IMAGE, help="artwork file")
    parser.add_argument("--quote", default=DEFAULT_QUOTE, help="quote text")
    parser.add_argument("--signature", default=DEFAULT_SIGNATURE)
    parser.add_argument("--out", default=os.path.expanduser(
        "~/workspace/your_files/sample-quote-reel.mp4"))
    parser.add_argument("--cover", default=os.path.expanduser(
        "~/workspace/your_files/sample-quote-reel-cover.jpg"))
    parser.add_argument("--duration", type=float, default=DURATION)
    parser.add_argument("--keep-top", type=float, default=0.76,
                        help="keep only this top fraction of the art "
                             "(0.76 drops words painted into the sample art; "
                             "use 1.0 to keep the whole picture)")
    args = parser.parse_args()

    print(f"Art:   {args.image}")
    print(f"Quote: {args.quote}")
    out, cover = make_reel(args.image, args.quote, args.signature,
                           args.out, args.cover, duration=args.duration,
                           keep_top_fraction=args.keep_top)
    print(f"Reel saved:  {out}")
    print(f"Cover saved: {cover}")
