"""Ticket 64: produce word timings for the synthetic fixture with one engine.

Each engine runs in its own environment (see the results note). Output:
OUT_DIR/<name>.json = {"engine", "settings", "load_seconds", "run_seconds",
"peak_torch_bytes", "clips": {clip: [{"word", "start", "end"}]}}.

Usage: run_engine.py ENGINE FIXTURE_DIR OUT_DIR
ENGINE: fw-small | fw-turbo | wx-align-ref | wx-e2e-small | qwen-align-ref | parakeet
"""

import json
import sys
import time
from pathlib import Path


def faster_whisper(size, clips, fixture):
    from faster_whisper import WhisperModel

    began = time.perf_counter()
    model = WhisperModel(size, device="cuda", compute_type="float16")
    load = time.perf_counter() - began
    out = {}
    began = time.perf_counter()
    for c in clips:
        segments, _ = model.transcribe(
            str(fixture / c["clip"]),
            language="en",
            beam_size=5,
            temperature=0,
            word_timestamps=True,
            vad_filter=True,
        )
        out[c["clip"]] = [
            {"word": w.word.strip(), "start": w.start, "end": w.end}
            for s in segments
            for w in s.words
        ]
    settings = {
        "model": size,
        "device": "cuda",
        "compute_type": "float16",
        "beam_size": 5,
        "vad_filter": True,
        "word_timestamps": True,
    }
    return out, load, time.perf_counter() - began, settings


def whisperx_run(mode, clips, fixture):
    import torch
    import whisperx

    torch.cuda.reset_peak_memory_stats()
    began = time.perf_counter()
    align_model, metadata = whisperx.load_align_model(language_code="en", device="cuda")
    asr = None
    if mode == "e2e":
        asr = whisperx.load_model(
            "small", "cuda", compute_type="float16", language="en"
        )
    load = time.perf_counter() - began
    out = {}
    began = time.perf_counter()
    for c in clips:
        audio = whisperx.load_audio(str(fixture / c["clip"]))
        if mode == "ref":
            text = " ".join(w["word"] for w in c["words"])
            segments = [{"text": text, "start": 0.0, "end": len(audio) / 16000}]
        else:
            segments = asr.transcribe(audio, batch_size=8, language="en")["segments"]
        aligned = whisperx.align(segments, align_model, metadata, audio, "cuda")
        out[c["clip"]] = [
            {"word": w["word"], "start": w.get("start"), "end": w.get("end")}
            for w in aligned["word_segments"]
        ]
    settings = {
        "align_model": "whisperx default English (torchaudio WAV2VEC2_ASR_BASE_960H)",
        "text": "reference words" if mode == "ref" else "whisperx small transcript",
    }
    return out, load, time.perf_counter() - began, settings


def qwen_align(clips, fixture):
    import torch
    from qwen_asr import Qwen3ForcedAligner

    torch.cuda.reset_peak_memory_stats()
    began = time.perf_counter()
    model = Qwen3ForcedAligner.from_pretrained(
        "Qwen/Qwen3-ForcedAligner-0.6B", dtype=torch.bfloat16, device_map="cuda:0"
    )
    load = time.perf_counter() - began
    out = {}
    began = time.perf_counter()
    for c in clips:
        text = " ".join(w["word"] for w in c["words"])
        result = model.align(
            audio=str(fixture / c["clip"]), text=text, language="English"
        )[0]
        out[c["clip"]] = [
            {"word": i.text, "start": i.start_time, "end": i.end_time}
            for i in result.items
        ]
    settings = {
        "model": "Qwen/Qwen3-ForcedAligner-0.6B",
        "dtype": "bfloat16",
        "text": "reference words",
    }
    return out, load, time.perf_counter() - began, settings


def parakeet(clips, fixture):
    import onnxruntime
    import onnx_asr

    from huggingface_hub import snapshot_download

    onnxruntime.preload_dlls()
    began = time.perf_counter()
    # onnxruntime 1.32 rejects external weight files reached through the HF
    # cache's blob symlinks, so load from a plain directory.
    local = snapshot_download(
        "istupakov/parakeet-tdt-0.6b-v3-onnx",
        local_dir=Path(sys.argv[3]).parent / "parakeet-tdt-0.6b-v3-onnx",
    )
    model = onnx_asr.load_model(
        "nemo-parakeet-tdt-0.6b-v3", local, providers=["CUDAExecutionProvider"]
    ).with_timestamps()
    load = time.perf_counter() - began
    out = {}
    began = time.perf_counter()
    for c in clips:
        r = model.recognize(str(fixture / c["clip"]))
        # SentencePiece tokens: a leading space starts a new word. TDT gives
        # token start times only, so a word ends where the next token starts
        # (or, for the last token, one token-step later).
        words = []
        for tok, ts in zip(r.tokens, r.timestamps, strict=True):
            if tok.startswith(" ") or not words:
                words.append({"word": tok.strip(), "start": ts, "token_starts": [ts]})
            else:
                words[-1]["word"] += tok
                words[-1]["token_starts"].append(ts)
        starts = [w["start"] for w in words]
        all_ts = list(r.timestamps)
        for i, w in enumerate(words):
            last = w["token_starts"][-1]
            later = [t for t in all_ts if t > last]
            w["end"] = later[0] if later else last + 0.08
            del w["token_starts"]
        out[c["clip"]] = words
        assert starts == [w["start"] for w in words]
    settings = {
        "model": "nemo-parakeet-tdt-0.6b-v3 (onnx-asr)",
        "provider": "CUDA",
        "word_end": "next token start (TDT reports token starts only)",
    }
    return out, load, time.perf_counter() - began, settings


def main():
    engine, fixture, out_dir = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    clips = json.loads((fixture / "reference.json").read_text())
    peak = None
    if engine == "fw-small":
        result = faster_whisper("small", clips, fixture)
    elif engine == "fw-turbo":
        result = faster_whisper("large-v3-turbo", clips, fixture)
    elif engine in ("wx-align-ref", "wx-e2e-small"):
        result = whisperx_run(
            "ref" if engine == "wx-align-ref" else "e2e", clips, fixture
        )
    elif engine == "qwen-align-ref":
        result = qwen_align(clips, fixture)
    elif engine == "parakeet":
        result = parakeet(clips, fixture)
    else:
        raise SystemExit(f"unknown engine {engine}")
    if "torch" in sys.modules:
        peak = sys.modules["torch"].cuda.max_memory_allocated()
    hyp, load, run, settings = result
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{engine}.json").write_text(
        json.dumps(
            {
                "engine": engine,
                "settings": settings,
                "load_seconds": load,
                "run_seconds": run,
                "peak_torch_bytes": peak,
                "clips": hyp,
            },
            indent=2,
        )
        + "\n"
    )
    print(
        engine,
        f"load {load:.1f}s run {run:.1f}s",
        sum(len(v) for v in hyp.values()),
        "words",
    )


main()
