from __future__ import annotations

import importlib.util
import re
import shutil
from pathlib import Path


def rapidocr_available() -> bool:
    return importlib.util.find_spec("rapidocr") is not None


def tesseract_available(tesseract_cmd: str | None = None) -> bool:
    if importlib.util.find_spec("pytesseract") is None:
        return False
    return _tesseract_binary(tesseract_cmd) is not None


def apply_ocr_to_metadata(
    media_dir: Path,
    metadata: dict,
    *,
    ocr_mode: str = "auto",
    engine: str | None = None,
    tesseract_cmd: str | None = None,
) -> dict:
    if ocr_mode == "off":
        return metadata

    eligible = [
        frame
        for frame in metadata.get("frames", [])
        if isinstance(frame, dict)
        and frame.get("should_ocr")
        and isinstance(frame.get("filename"), str)
        and frame["filename"]
    ]
    if not eligible:
        return metadata

    results: dict[str, dict]
    engine_used: str
    if engine == "tesseract":
        if not tesseract_available(tesseract_cmd):
            raise RuntimeError(
                "Tesseract OCR requested but unavailable. Install the ocr-cpu extra and the system tesseract binary."
            )
        results = run_tesseract(media_dir, eligible, tesseract_cmd=tesseract_cmd)
        engine_used = "tesseract"
    elif engine == "rapidocr":
        if not rapidocr_available():
            raise RuntimeError(
                "RapidOCR requested but unavailable. Reinstall the repo dependencies and retry."
            )
        results = run_rapidocr(media_dir, eligible)
        engine_used = "rapidocr"
    else:
        if rapidocr_available():
            try:
                results = run_rapidocr(media_dir, eligible)
                engine_used = "rapidocr"
            except Exception:
                if not tesseract_available(tesseract_cmd):
                    raise
                results = run_tesseract(
                    media_dir, eligible, tesseract_cmd=tesseract_cmd
                )
                engine_used = "tesseract"
        elif tesseract_available(tesseract_cmd):
            results = run_tesseract(media_dir, eligible, tesseract_cmd=tesseract_cmd)
            engine_used = "tesseract"
        else:
            raise RuntimeError(
                "No OCR engine available. Reinstall the repo dependencies, install the ocr-cpu extra with the system tesseract binary, or rerun with --ocr off."
            )

    _apply_results(metadata, results, engine=engine_used)

    if (
        engine is None
        and engine_used == "rapidocr"
        and tesseract_available(tesseract_cmd)
    ):
        blank = [frame for frame in eligible if not _frame_text(frame)]
        if eligible and len(blank) / len(eligible) > 0.5:
            retry_results = run_tesseract(media_dir, blank, tesseract_cmd=tesseract_cmd)
            _apply_results(metadata, retry_results, engine="tesseract-fallback")

    return metadata


# Settings and filter from docs/architecture/spikes/ocr-rapidocr-wide-results.md:
# RapidOCR reads icons and textures as low-score or letterless boxes.
_MIN_BOX_SCORE = 0.6
_HAS_ALNUM = re.compile(r"[A-Za-z0-9]")


def run_rapidocr(media_dir: Path, frames: list[dict]) -> dict[str, dict]:
    from rapidocr import EngineType, ModelType, OCRVersion, RapidOCR

    params = {"Global.use_cls": False, "Global.log_level": "error"}
    for part in ("Det", "Rec"):
        params[f"{part}.engine_type"] = EngineType.ONNXRUNTIME
        params[f"{part}.ocr_version"] = OCRVersion.PPOCRV6
        params[f"{part}.model_type"] = ModelType.SMALL
    engine = RapidOCR(params=params)
    results = {}
    for frame in frames:
        output = engine(str(media_dir / str(frame["filename"])))
        texts = output.txts or ()
        scores = output.scores or ()
        kept = [
            (text, float(score))
            for text, score in zip(texts, scores, strict=True)
            if score >= _MIN_BOX_SCORE and _HAS_ALNUM.search(text)
        ]
        confidence = sum(score for _, score in kept) / len(kept) if kept else 0.0
        results[str(frame["filename"])] = {
            "text": " ".join(text for text, _ in kept).strip(),
            "confidence": round(confidence, 3),
        }
    return results


def run_tesseract(
    media_dir: Path,
    frames: list[dict],
    *,
    tesseract_cmd: str | None = None,
) -> dict[str, dict]:
    import pytesseract
    from PIL import Image

    binary = _tesseract_binary(tesseract_cmd)
    if binary is None:
        raise RuntimeError("Tesseract binary not found on PATH")
    pytesseract.pytesseract.tesseract_cmd = binary

    results = {}
    for frame in frames:
        frame_path = media_dir / str(frame["filename"])
        with Image.open(frame_path) as image:
            text = pytesseract.image_to_string(image, lang="eng")
            data = pytesseract.image_to_data(
                image,
                lang="eng",
                output_type=pytesseract.Output.DICT,
            )
        results[str(frame["filename"])] = {
            "text": text.strip(),
            "confidence": _average_confidence(data),
        }
    return results


def _average_confidence(data: dict) -> float:
    confidences = []
    for value in data.get("conf", []):
        try:
            confidence = float(value)
        except (TypeError, ValueError):
            continue
        if confidence >= 0:
            confidences.append(confidence)
    if not confidences:
        return 0.0
    return round(sum(confidences) / len(confidences) / 100, 3)


def _apply_results(metadata: dict, results: dict[str, dict], *, engine: str) -> None:
    for frame in metadata.get("frames", []):
        if not isinstance(frame, dict):
            continue
        filename = frame.get("filename")
        if not isinstance(filename, str):
            continue
        result = results.get(filename)
        if result is None:
            continue
        frame["ocr_text"] = str(result.get("text", "")).strip()
        frame["ocr_confidence"] = round(float(result.get("confidence", 0.0)), 3)
        frame["ocr_engine"] = engine


def _frame_text(frame: dict) -> str:
    text = frame.get("ocr_text")
    return text.strip() if isinstance(text, str) else ""


def _tesseract_binary(value: str | None = None) -> str | None:
    if value:
        candidate = Path(value).expanduser()
        if candidate.exists():
            return str(candidate)
        resolved = shutil.which(value)
        if resolved is not None:
            return resolved
    binary = shutil.which("tesseract")
    if binary is not None:
        return binary
    win_default = Path("C:/Program Files/Tesseract-OCR/tesseract.exe")
    if win_default.exists():
        return str(win_default)
    return None
