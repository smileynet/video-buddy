"""Local speaker diarization, independent of the transcription engine."""

from __future__ import annotations

from collections import defaultdict
from copy import deepcopy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

from .. import progress
from .pipeline import download_audio

_RELEASES = "https://github.com/k2-fsa/sherpa-onnx/releases/download"
_SEGMENTATION = "sherpa-onnx-pyannote-segmentation-3-0"
_EMBEDDING = "nemo_en_titanet_small.onnx"


def _download(url: str, target: Path) -> None:
    import requests

    temporary = target.with_suffix(target.suffix + ".part")
    try:
        with requests.get(url, stream=True, timeout=(30, 180)) as response:
            response.raise_for_status()
            progress.step(
                "Downloading speaker model",
                total=int(response.headers.get("Content-Length", 0)) or None,
                unit="bytes",
            )
            received = 0
            with temporary.open("wb") as stream:
                for chunk in response.iter_content(1024 * 1024):
                    stream.write(chunk)
                    received += len(chunk)
                    progress.advance(received)
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)


def ensure_models(
    model_cache: Path,
    segmentation_model: Path | None = None,
    embedding_model: Path | None = None,
) -> tuple[Path, Path]:
    """Cache public upstream models, or use explicitly supplied ONNX files."""
    for model in (segmentation_model, embedding_model):
        if model is not None and not model.is_file():
            raise FileNotFoundError(f"Diarization model not found: {model}")
    root = model_cache / "diarization"
    root.mkdir(parents=True, exist_ok=True)
    if segmentation_model is None:
        segmentation_model = root / "segmentation.onnx"
        if not segmentation_model.is_file():
            print("Downloading speaker segmentation model...", file=sys.stderr)
            with tempfile.TemporaryDirectory(dir=root) as directory:
                archive = Path(directory) / "segmentation.tar.bz2"
                _download(
                    f"{_RELEASES}/speaker-segmentation-models/{_SEGMENTATION}.tar.bz2",
                    archive,
                )
                with tarfile.open(archive) as bundle:
                    # Read named regular files only; never extract archive paths.
                    for name, destination in (
                        ("model.onnx", segmentation_model),
                        ("LICENSE", root / "segmentation-LICENSE"),
                        ("README.md", root / "segmentation-README.md"),
                    ):
                        member = bundle.getmember(f"{_SEGMENTATION}/{name}")
                        if not member.isfile():
                            raise RuntimeError(f"Invalid model archive entry: {name}")
                        with bundle.extractfile(member) as source:
                            temporary = Path(directory) / name
                            with temporary.open("wb") as output:
                                shutil.copyfileobj(source, output)
                        temporary.replace(destination)
    if embedding_model is None:
        embedding_model = root / _EMBEDDING
        if not embedding_model.is_file():
            print("Downloading speaker embedding model...", file=sys.stderr)
            _download(
                f"{_RELEASES}/speaker-recongition-models/{_EMBEDDING}", embedding_model
            )
    return segmentation_model, embedding_model


def detect_speakers(
    media_path: Path,
    *,
    model_cache: Path,
    ffmpeg_bin: str = "ffmpeg",
    num_speakers: int | None = None,
    threshold: float = 0.5,
    num_threads: int = 2,
    segmentation_model: Path | None = None,
    embedding_model: Path | None = None,
) -> list[dict]:
    """Return acoustic speaker turns with stable, first-appearance speaker IDs."""
    if num_speakers is not None and num_speakers < 1:
        raise ValueError("num_speakers must be positive")
    if not 0 < threshold <= 1 or num_threads < 1:
        raise ValueError("threshold must be in (0, 1] and num_threads must be positive")
    if not media_path.is_file():
        raise FileNotFoundError(f"Media not found: {media_path}")
    try:
        import sherpa_onnx
    except ImportError as error:
        raise RuntimeError(
            "Speaker diarization requires: uv sync --extra diarization"
        ) from error
    segmentation_model, embedding_model = ensure_models(
        model_cache, segmentation_model, embedding_model
    )
    config = sherpa_onnx.OfflineSpeakerDiarizationConfig(
        segmentation=sherpa_onnx.OfflineSpeakerSegmentationModelConfig(
            pyannote=sherpa_onnx.OfflineSpeakerSegmentationPyannoteModelConfig(
                model=str(segmentation_model)
            ),
            num_threads=num_threads,
            provider="cpu",
        ),
        embedding=sherpa_onnx.SpeakerEmbeddingExtractorConfig(
            model=str(embedding_model), num_threads=num_threads, provider="cpu"
        ),
        clustering=sherpa_onnx.FastClusteringConfig(
            num_clusters=num_speakers if num_speakers is not None else -1,
            threshold=threshold,
        ),
        min_duration_on=0.3,
        min_duration_off=0.5,
    )
    if not config.validate():
        raise RuntimeError("Invalid speaker diarization model configuration")
    diarizer = sherpa_onnx.OfflineSpeakerDiarization(config)
    # Decode through ffmpeg so input containers/channels/rates are handled uniformly.
    process = subprocess.run(
        [
            ffmpeg_bin,
            "-v",
            "error",
            "-i",
            str(media_path),
            "-vn",
            "-ac",
            "1",
            "-ar",
            str(diarizer.sample_rate),
            "-f",
            "f32le",
            "pipe:1",
        ],
        capture_output=True,
        check=False,
    )
    if process.returncode:
        raise RuntimeError(
            f"Audio decoding failed: {process.stderr.decode(errors='replace')}"
        )
    import numpy as np

    samples = np.frombuffer(process.stdout, dtype="<f4").copy()
    if not len(samples):
        raise RuntimeError("Media contains no audio samples")
    last_progress = -1
    progress.step("Separating speakers", unit="chunks")

    def report(done, total):
        nonlocal last_progress
        progress.advance(done, total)
        percent = int(100 * done / total) if total else 100
        if percent // 5 > last_progress // 5:
            print(f"Speaker diarization: {percent}%", file=sys.stderr, flush=True)
            last_progress = percent
        return 0

    result = diarizer.process(samples, callback=report).sort_by_start_time()
    labels = {}
    turns = []
    for turn in result:
        label = labels.setdefault(turn.speaker, f"SPEAKER_{len(labels):02d}")
        turns.append(
            {"start": float(turn.start), "end": float(turn.end), "speaker": label}
        )
    if not turns:
        raise RuntimeError("No speech detected; transcript has not been changed")
    return turns


def _speakers_for_interval(start: float, end: float, turns: list[dict]) -> list[str]:
    overlap = defaultdict(float)
    for turn in turns:
        amount = min(end, turn["end"]) - max(start, turn["start"])
        if amount > 0:
            overlap[turn["speaker"]] += amount
    return sorted(overlap, key=lambda speaker: (-overlap[speaker], speaker))


def label_transcript(transcript: list | dict, turns: list[dict]) -> dict:
    """Preserve text/timing; attach labels by total temporal overlap.

    Without aligned words, segment boundaries cannot be split accurately. Keep
    all intersecting speakers so a mixed segment is never presented as certain.
    """
    result = (
        deepcopy(transcript)
        if isinstance(transcript, dict)
        else {"segments": deepcopy(transcript)}
    )
    result["schema_version"] = "2.0"
    result.setdefault("metadata", {})["diarization"] = {
        "engine": "sherpa-onnx",
        "assignment": "temporal-overlap",
        "speaker_count": len({turn["speaker"] for turn in turns}),
    }
    result["speaker_turns"] = deepcopy(turns)
    for segment in result["segments"]:
        start = float(segment["start"])
        end = start + float(segment["duration"])
        speakers = _speakers_for_interval(start, end, turns)
        segment["speaker"] = speakers[0] if speakers else "UNKNOWN"
        segment["speakers"] = speakers
        for word in segment.get("words", []):
            speakers = _speakers_for_interval(
                float(word["start"]), float(word["end"]), turns
            )
            word["speaker"] = speakers[0] if speakers else "UNKNOWN"
            word["speakers"] = speakers
    return result


def diarize_video(
    video_json_path: Path,
    transcript: list | dict,
    *,
    media_dir: Path,
    model_cache: Path,
    media_path: Path | None = None,
    **options,
) -> dict:
    """Reuse retained media when available, otherwise download temporary audio."""
    if media_path is not None:
        turns = detect_speakers(media_path, model_cache=model_cache, **options)
    else:
        source = json.loads(video_json_path.read_text(encoding="utf-8"))
        video_id = source["video_id"]
        candidates = sorted(
            path
            for path in media_dir.glob(f"{video_id}.*")
            if path.suffix.lower() in {".mp4", ".webm", ".mkv", ".m4v", ".mov"}
        )
        if candidates:
            turns = detect_speakers(candidates[0], model_cache=model_cache, **options)
        else:
            with tempfile.TemporaryDirectory() as directory:
                audio = download_audio(
                    f"https://www.youtube.com/watch?v={video_id}",
                    Path(directory),
                    cookies_from_browser=source.get("cookies_from_browser") or None,
                )
                turns = detect_speakers(audio, model_cache=model_cache, **options)
    result = label_transcript(transcript, turns)
    result["metadata"]["diarization"].update(
        {
            "num_speakers": options.get("num_speakers"),
            "threshold": options.get("threshold", 0.5),
            "segmentation_model": str(
                options.get("segmentation_model") or _SEGMENTATION
            ),
            "embedding_model": str(options.get("embedding_model") or _EMBEDDING),
        }
    )
    return result
