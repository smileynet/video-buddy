"""Ticket 64: synthetic speech with word timing known by construction.

Kokoro 0.9.4 reports each token's start/end from its own duration predictor, so
the word intervals are exact for the audio it generates. This is synthetic
speech: it qualifies timing on clean TTS, not on real tutorial audio.

Usage: make_fixture.py OUT_DIR   (writes clip_XX.wav at 16 kHz mono + reference.json)
"""

import json
import subprocess
import sys
from pathlib import Path

import misaki.espeak
import numpy as np
import soundfile as sf
from kokoro import KPipeline


class _NoEspeak:
    def __init__(self, *args, **kwargs):
        raise RuntimeError("espeak fallback disabled")


# The bundled espeak-ng (misaki's fallback for out-of-vocabulary words) ignores
# its data path here and exits the process. Disable the fallback; any word it
# would have voiced gets no token timestamp and is left out of the reference.
misaki.espeak.EspeakFallback = _NoEspeak

SENTENCES = [
    "First run git add with the dot, then run git status to check the index.",
    "Set the port to 8080 and the timeout to 30 seconds before you start the server.",
    "Do not set the retry count to zero, or the job will fail silently.",
    "Install Python 3.12, then create a virtual environment called venv.",
    "Open the file index dot html and change the title to Hello World.",
    "Run npm install, wait for it to finish, and then run npm test.",
    "The function takes two arguments: the source path and the destination path.",
    "Press control C to stop the process, then restart it with the verbose flag.",
    "Make a new directory named pset2 and copy the starter files into it.",
    "Scale the image to 50 percent, rotate it 90 degrees, and export it as PNG.",
    "In Blender, add a camera, set the focal length to 35 millimeters, and render.",
    "Commit with a short message, push to the main branch, and open a pull request.",
]
VOICES = ["af_heart", "am_michael"]


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    pipeline = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
    clips = []
    for i, text in enumerate(SENTENCES):
        voice = VOICES[i % 2]
        results = list(pipeline(text, voice=voice))
        if len(results) != 1:
            raise SystemExit(f"clip {i}: expected one chunk, got {len(results)}")
        result = results[0]
        audio = result.audio.numpy()
        lead = 0.5  # seconds of silence before speech, so starts are not at 0
        pad = np.zeros(int(24000 * lead), dtype=audio.dtype)
        audio = np.concatenate([pad, audio, pad])
        raw = out / f"clip_{i:02d}_24k.wav"
        sf.write(raw, audio, 24000)
        wav = out / f"clip_{i:02d}.wav"
        subprocess.run(
            [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-i",
                str(raw),
                "-ac",
                "1",
                "-ar",
                "16000",
                str(wav),
            ],
            check=True,
        )
        raw.unlink()
        words = [
            {"word": t.text, "start": t.start_ts + lead, "end": t.end_ts + lead}
            for t in result.tokens
            if any(ch.isalnum() for ch in t.text) and t.start_ts is not None
        ]
        clips.append(
            {
                "clip": wav.name,
                "voice": voice,
                "text": text,
                "duration": len(audio) / 24000,
                "words": words,
            }
        )
    (out / "reference.json").write_text(json.dumps(clips, indent=2) + "\n")
    print(sum(len(c["words"]) for c in clips), "words in", len(clips), "clips")


main()
