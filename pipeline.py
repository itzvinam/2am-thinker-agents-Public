#!/usr/bin/env python3
"""
pipeline.py — the Full Pipeline 🚀🌙

One command: quote -> feeling -> background plan -> full-bleed reel
-> caption -> preview summary. Everything smooth, preview-first:
this NEVER posts. Vinam approves the preview, then posting happens
separately at the time he chooses.

    .venv/bin/python pipeline.py \
        --quote "you were my whole story. i was just a page in yours." \
        --art ~/workspace/proactivity/some-art.webp \
        --out ~/workspace/your_files/my-reel.mp4

Without --art it prints the background plan + image prompt only
(generate the art from that prompt, then re-run with --art).
Add --register to mark the background used forever (single-use rule)
once Vinam approves the preview.
"""

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import background_painter as bp

CAPTION = ("real 🌙 #the2amthinker #poetry #relatable #deepquotes "
           "#nightthoughts #fyp #viral #reels #trendingreels #explorepage")
SIGNATURE = "— the 2am thinker"


def run_pipeline(quote, art=None, out=None, feeling=None, seed=None,
                 register=False, duration=7.0):
    plan = bp.plan_background(quote, feeling=feeling, seed=seed)
    summary = {"plan": plan, "caption": CAPTION, "posted": False,
               "next_step": "show preview to Vinam; post only on his yes"}
    if not art:
        summary["next_step"] = ("generate art from plan.image_prompt, "
                                "then re-run with --art <file>")
        return summary
    import beautify_reel as br  # needs .venv deps (moviepy/opencv/scipy)
    out = os.path.expanduser(out or "~/workspace/your_files/pipeline-reel.mp4")
    cover = os.path.splitext(out)[0] + "-cover.jpg"
    br.make_beautified_reel(
        os.path.expanduser(art), quote, SIGNATURE, out, cover,
        crop_top=0.0, crop_bottom=0.0, duration=duration,
        style=plan["particles"], with_audio=True,
        layout="fullbleed", seed=seed, calm=True)
    summary.update({"reel": out, "cover": cover})
    if register:
        bp.register(plan)
        summary["background_registered_used_forever"] = plan["scenery_key"]
    return summary


def main():
    ap = argparse.ArgumentParser(description="Full Pipeline 🚀")
    ap.add_argument("--quote", required=True)
    ap.add_argument("--art", help="art file (omit to get the plan/prompt only)")
    ap.add_argument("--out", default="~/workspace/your_files/pipeline-reel.mp4")
    ap.add_argument("--feeling", choices=list(bp.SCENES))
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--duration", type=float, default=7.0)
    ap.add_argument("--register", action="store_true",
                    help="mark background used forever (after Vinam approves)")
    args = ap.parse_args()
    summary = run_pipeline(args.quote, args.art, args.out, args.feeling,
                           args.seed, args.register, args.duration)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
