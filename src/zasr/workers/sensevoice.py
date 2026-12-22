# -*- coding: utf-8 -*-
"""SenseVoiceSmall adapter (FunAudioLLM SenseVoice via FunASR, PyTorch).

The worker owns one loaded ``funasr.AutoModel`` instance and serves
``transcribe`` commands one at a time.  Everything runs offline from the local
model directory: ``model.pt``, ``config.yaml``, ``am.mvn``, ``tokens.json`` and
the BPE vocabulary are read from ``spec["model_dir"]``.

Official upstream: https://github.com/FunAudioLLM/SenseVoice
Runtime upstream:  https://github.com/modelscope/FunASR
"""

from __future__ import annotations

import os
import re
import time
import wave

_state = {}
_TAG_RE = re.compile(r"<\|([^|]*)\|>")
_ALLOWED_LANGS = ("auto", "zh", "en", "yue", "ja", "ko", "nospeech")


def _audio_duration(path: str):
    """Return (duration_s, sample_rate, channels) using local decoders."""
    try:
        import soundfile as sf  # noqa: WPS433

        info = sf.info(path)
        return float(info.duration), int(info.samplerate), int(info.channels)
    except Exception:  # noqa: BLE001
        pass
    try:
        with wave.open(path, "rb") as wf:
            frames = wf.getnframes()
            rate = wf.getframerate() or 1
            return frames / float(rate), int(rate), int(wf.getnchannels())
    except Exception:  # noqa: BLE001
        pass
    try:
        import torchaudio  # noqa: WPS433

        meta = torchaudio.info(path)
        return float(meta.num_frames) / float(meta.sample_rate or 1), int(meta.sample_rate), int(meta.num_channels)
    except Exception:  # noqa: BLE001
        return 0.0, 0, 0


def _resolve_device(requested: str) -> str:
    requested = (requested or "auto").strip().lower()
    import torch  # noqa: WPS433

    if requested == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    if requested.startswith("cuda") and not torch.cuda.is_available():
        raise RuntimeError("CUDA device requested but torch.cuda.is_available() is False")
    return requested


def init(spec, cfg):
    model_dir = spec.get("model_dir") or ""
    if not model_dir or not os.path.isdir(model_dir):
        raise FileNotFoundError("SenseVoiceSmall model directory not found: %s" % model_dir)

    os.environ.setdefault("DISABLE_UPDATE_CHECK", "1")
    from funasr import AutoModel  # noqa: WPS433
    import torch  # noqa: WPS433

    requested = os.environ.get("ASR_DEVICE") or spec.get("device") or "auto"
    device = _resolve_device(requested)
    t0 = time.time()
    model = AutoModel(
        model=model_dir,
        trust_remote_code=True,
        device=device,
        disable_update=True,
        disable_dashboard=True,
        disable_pbar=True,
    )
    load_s = round(time.time() - t0, 3)

    try:
        import funasr as _funasr

        funasr_version = getattr(_funasr, "__version__", "unknown")
    except Exception:  # noqa: BLE001
        funasr_version = "unknown"
    try:
        import sys as _sys

        runtime_python = _sys.version.split()[0]
    except Exception:  # noqa: BLE001
        runtime_python = "unknown"

    _state.update(
        {
            "model": model,
            "model_dir": os.path.abspath(model_dir),
            "device": device,
            "model_id": "sensevoice-small",
        }
    )
    cuda_name = ""
    if device.startswith("cuda"):
        try:
            cuda_name = torch.cuda.get_device_name(0)
        except Exception:  # noqa: BLE001
            cuda_name = ""
    return {
        "model_id": "sensevoice-small",
        "backend": "funasr.AutoModel",
        "upstream_model": "FunAudioLLM/SenseVoiceSmall",
        "runtime": "FunASR %s / PyTorch %s" % (funasr_version, getattr(torch, "__version__", "?")),
        "runtime_python": runtime_python,
        "device": device,
        "cuda_device": cuda_name,
        "languages": list(_ALLOWED_LANGS),
        "features": ["multilingual-asr", "language-id", "inverse-text-normalization", "emotion-tag", "audio-event-tag"],
        "load_s": load_s,
        "notes": "Offline local weights; 16 kHz mono WAV recommended; best for clips up to about 30 seconds.",
    }


def info():
    return {
        "model_id": _state.get("model_id", "sensevoice-small"),
        "device": _state.get("device", "unknown"),
        "languages": list(_ALLOWED_LANGS),
    }


def _parse_tags(raw: str):
    tags = _TAG_RE.findall(raw or "")
    tags_l = [t.strip() for t in tags]
    language = ""
    emotion = ""
    event = ""
    itn = None
    for t in tags_l:
        low = t.lower()
        if low in ("zh", "en", "yue", "ja", "ko", "nospeech"):
            language = low
        elif low in ("neutral", "happy", "sad", "angry", "fearful", "disgusted", "surprised", "other"):
            emotion = low
        elif low in ("withitn", "woitn"):
            itn = low == "withitn"
        elif low in ("speech", "bgm", "applause", "laughter", "crying", "cough", "sneeze", "breath", "noise"):
            event = low
    text = _TAG_RE.sub("", raw or "").strip()
    return text, {
        "language": language,
        "emotion": emotion,
        "event": event,
        "itn": itn,
        "tags": tags_l,
    }


def transcribe(q):
    model = _state.get("model")
    if model is None:
        raise RuntimeError("SenseVoiceSmall model is not initialised")
    audio_path = os.path.abspath(str(q.get("audio_path") or ""))
    if not os.path.isfile(audio_path):
        raise FileNotFoundError("audio file not found: %s" % audio_path)

    language = str(q.get("language") or "auto").strip().lower()
    if language in ("", "detect", "auto-detect"):
        language = "auto"
    if language not in _ALLOWED_LANGS:
        raise ValueError("language %r is not supported (choose from: %s)" % (language, ", ".join(_ALLOWED_LANGS)))
    use_itn = bool(q.get("use_itn", True))

    duration_s, sr, channels = _audio_duration(audio_path)
    t0 = time.perf_counter()
    res = model.generate(
        input=audio_path,
        cache={},
        language=language,
        use_itn=use_itn,
        batch_size_s=0,
        merge_vad=False,
    )
    elapsed_s = time.perf_counter() - t0
    raw = ""
    if res and isinstance(res, list) and isinstance(res[0], dict):
        raw = str(res[0].get("text") or "")
    text, meta = _parse_tags(raw)
    if duration_s <= 0.0:
        duration_s = 0.0
    rtf = elapsed_s / duration_s if duration_s > 0 else 0.0
    return {
        "text": text,
        "raw_text": raw,
        "language": meta["language"] or (language if language != "auto" else ""),
        "requested_language": language,
        "emotion": meta["emotion"],
        "event": meta["event"],
        "itn": use_itn if meta["itn"] is None else meta["itn"],
        "tags": meta["tags"],
        "duration_s": round(duration_s, 3),
        "sample_rate": sr,
        "channels": channels,
        "elapsed_s": round(elapsed_s, 3),
        "rtf": round(rtf, 4),
        "device": _state.get("device", "unknown"),
        "audio_path": audio_path,
        "audio_bytes": os.path.getsize(audio_path),
    }