#!/usr/bin/env python3
"""
transcribe.py — the agent's EARS 👂 (added 2026-12-15)
=======================================================
Many quote reels are spoken, not written. Before today the agent could
only read captions. Now it can LISTEN: give it an audio/video file and
it writes down the words that were spoken.

The ears are Whisper, OpenAI's speech-to-text model, in its light
"faster-whisper" form (https://github.com/SYSTRAN/faster-whisper,
MIT licence — free). It runs fully on this computer; no audio is sent
anywhere. The small "tiny" model (~75 MB) downloads once, the first
time you run this, into ~/.cache/huggingface.

How Vinam uses it (from this folder):
    .venv/bin/python transcribe.py some-audio.mp3
    .venv/bin/python transcribe.py some-video.mp4
    .venv/bin/python transcribe.py "https://…public video link…"

That last form uses yt-dlp (https://github.com/yt-dlp/yt-dlp, free /
Unlicense) to fetch ONLY the audio of a public video so we can study
its words and format. Our copyright rule still stands: this is for
inspiration and learning the feeling/hook — we never repost or cut
other people's clips; we recreate originally in our own style.

Things Vinam can change:
    - MODEL_SIZE below: "tiny" is fastest. "base" or "small" hear
      better (especially Hindi/Hinglish) but download more and run
      slower. Try "base" if tiny keeps mishearing.
    - LANGUAGE below: None = auto-detect. Set "en" or "hi" to force.
"""

import os
import sys
import tempfile
from pathlib import Path

# The model downloads once from Hugging Face. Their fast "xet"
# transfer broke on this machine, so use the plain download path.
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

MODEL_SIZE = "tiny"     # <-- CHANGE ME: tiny / base / small
LANGUAGE = None         # <-- CHANGE ME: None (auto) / "en" / "hi"


def _decode_audio(path):
    """Turn any audio/video file into raw sound numbers Whisper can hear.

    We use ffmpeg (already on this computer) to convert to 16kHz mono,
    the exact shape Whisper expects. (faster-whisper's built-in decoder
    broke against the newest PyAV library, so we do this step ourselves
    — one less thing to break.)
    """
    import subprocess

    import numpy as np

    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "audio.wav"
        subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
             "-i", str(path), "-ar", "16000", "-ac", "1",
             "-c:a", "pcm_s16le", str(wav)],
            check=True,
        )
        raw = wav.read_bytes()
    # Skip the 44-byte WAV header; the rest is 16-bit sound samples.
    samples = np.frombuffer(raw[44:], dtype=np.int16)
    return samples.astype(np.float32) / 32768.0


def transcribe_file(path):
    """Listen to an audio/video file, return the spoken words as text."""
    from faster_whisper import WhisperModel

    # int8 = the light, fast way to run the model on a normal CPU.
    model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")
    segments, info = model.transcribe(_decode_audio(path), language=LANGUAGE)
    text = " ".join(seg.text.strip() for seg in segments).strip()
    return text, info.language


def transcribe_url(url):
    """Fetch only the audio of a public video (yt-dlp), then listen.
    The audio is deleted right after — we keep the words, not the clip."""
    import yt_dlp

    with tempfile.TemporaryDirectory() as tmp:
        opts = {
            "format": "bestaudio/best",
            "outtmpl": str(Path(tmp) / "audio.%(ext)s"),
            "quiet": True,
            "no_warnings": True,
        }
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])
        audio = next(Path(tmp).glob("audio.*"))
        return transcribe_file(audio)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    target = sys.argv[1]
    if target.startswith(("http://", "https://")):
        text, lang = transcribe_url(target)
    else:
        text, lang = transcribe_file(target)
    print(f"👂 Heard (language: {lang}):")
    print(text or "(no speech found)")
