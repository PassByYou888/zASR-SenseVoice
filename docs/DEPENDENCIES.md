# Dependencies

zASR-SenseVoice separates the lightweight control process from the heavy machine-learning runtime. This keeps the LingoFuse service, the Pascal client, and the demo servers easy to install and keeps the model worker reproducible.

## Python version and environment groups

### 1. Control service and tools

Used by `asr_lf_service.py`, `src/zasr/config.py`, `src/zasr/lfbridge.py`, `src/zasr/engine.py`, `src/zasr/proto.py`, `demos/web/_1701_ZASR_SenseVoice_WebUI/serve_web_demo.py`, and `demos/file_batch/_1702_ZASR_SenseVoice_FileReader/transcribe_files.py`.

- Python 3.10 or newer. Verified with Python 3.13 for the control service and Python 3.12 for workers.
- Standard library only, plus the vendored `vendor/lingofuse` Python package.
- No NumPy, Torch, or FunASR installation is required in this interpreter.
- On Windows the service loads the native LingoFuse DLLs from `deploy/`; copy them with `scripts\fetch_runtime.ps1` before starting the service.

### 2. SenseVoiceSmall inference worker

Used only by the subprocess started from `src/zasr/workers/worker_main.py`, which imports `src/zasr/workers/sensevoice.py`.

- Python 3.12 is recommended and was used for all CPU and CUDA checks.
- Install `requirements/model.txt`:
  - `funasr>=1.2.0` (tested with FunASR 1.4.30)
  - `torch>=2.2.0` (tested with PyTorch 2.16.0 CPU wheel and PyTorch 2.10.0+cu126)
  - `torchaudio>=2.2.0` (matching the selected PyTorch build)
  - `soundfile>=0.12.1`
  - `huggingface_hub>=0.23.0`
  - `modelscope>=1.20.0`
  - `requests>=2.31.0`
- The worker loads model weights from the local `model_dir` with `trust_remote_code=True`; no model download happens at transcription time.

### 3. LingoFuse HTTP Bridge and optional downloader SDK

Used by `vendor/lingofuse/bridge.py` and the optional ModelScope SDK path in `scripts/download_models.py`.

Install into the control-process Python when you need the WebUI or file-batch demo:

```powershell
python -m pip install -r requirements\service.txt
```

`requirements/service.txt` contains `flask>=3.0` for the HTTP Bridge, plus `requests` and `modelscope` for the optional SDK download route. The downloader also has a standard-library HTTPS fallback that only needs Python itself.

## CPU installation

The CPU path is the recommended first installation. A CPU-only PyTorch wheel is sufficient and is smaller than the CUDA wheel.

```powershell
# From the repository root after setting ASR_LAB_ROOT to your data root
& "<python>" -m venv "$env:ASR_LAB_ROOT\envs\sensevoice"
& "$env:ASR_LAB_ROOT\envs\sensevoice\Scripts\python.exe" -m pip install --upgrade pip
& "$env:ASR_LAB_ROOT\envs\sensevoice\Scripts\python.exe" -m pip install --index-url https://download.pytorch.org/whl/cpu torch torchaudio
& "$env:ASR_LAB_ROOT\envs\sensevoice\Scripts\python.exe" -m pip install -r requirements\model.txt
```

On Linux or macOS the same virtual environment is addressed through `envs/sensevoice/bin/python`. When the configured `Scripts\python.exe` path does not exist, `src/zasr/config.py` automatically checks `bin/python` and `bin/python3` in the same environment directory.

Verify CPU inference after downloading the model:

```powershell
$env:ASR_DEVICE = 'cpu'
python -X utf8 asr_lf_service.py --selftest --audio samples\en.mp3
```

## GPU installation and checks

Install the PyTorch and torchaudio wheels that match your NVIDIA driver and CUDA runtime, then install the remaining packages from `requirements/model.txt`. The project does not pin one CUDA wheel version.

```powershell
# Example: install CUDA-enabled PyTorch from the official selector or your internal mirror
& "<data-root>\envs\sensevoice\Scripts\python.exe" -m pip install torch torchaudio
& "<data-root>\envs\sensevoice\Scripts\python.exe" -m pip install -r requirements\model.txt

# Check CUDA before running the service
& "<data-root>\envs\sensevoice\Scripts\python.exe" -c "import torch; print(torch.__version__, torch.cuda.is_available()); print((torch.zeros(1, device='cuda')).device)"
```

Enable GPU inference in one of two ways:

- Set `"device": "cuda"` in `config/service.json` for the `sensevoice-small` entry, or
- Set the environment variable `ASR_DEVICE=cuda` before starting the service or running `--selftest`.

When `device` is `"auto"`, the worker checks `torch.cuda.is_available()` and uses CUDA when available, otherwise CPU. If `ASR_DEVICE` is set, it overrides the config value. If CUDA is requested but `torch.cuda.is_available()` is `False`, model load fails with a clear CUDA-unavailable error instead of silently falling back to CPU.

CPU and CUDA both passed the project checks. For the 7.18-second English sample, CPU RTF was 0.081 (Pascal CLI) and CUDA RTF was 0.104 (Pascal CLI), so do not assume a short single clip is faster on GPU.

## LingoFuse native runtime

The Python `vendor/lingofuse` package is included in the repository, but the native LingoFuse library is not.

- **Windows x64:** copy `LingoFuse64.dll`, `z_ipc_64.dll`, `mimalloc64.dll`, and `mimalloc-redirect.dll` into `deploy/`:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\fetch_runtime.ps1 -Source "<LingoFuse-root>\Binary"
```

- **Linux:** place `liblingofuse.so` and its dependent shared libraries in `deploy/` (or make them discoverable through `LD_LIBRARY_PATH`). The Python binding uses `ctypes.CDLL` with the standard library name `liblingofuse.so`.
- **Pascal build:** the Pascal bindings and Z core units are compile-time inputs; see `docs/BUILD_AND_RUN.md`.

## Optional audio tools

- `soundfile` and `torchaudio` decode WAV and common compressed audio such as MP3. The sample `samples/en.mp3` decoded successfully without an external `ffmpeg` executable.
- If your platform lacks decoders for a particular format, install `ffmpeg` and ensure it is on `PATH`, or convert input audio to 16 kHz mono WAV first.
- SenseVoiceSmall is intended for clips up to roughly 30 seconds; segment longer recordings before sending them to this single-request service.

## Configuration reference

`config/service.json` controls the single model entry:

- `app`: LingoFuse application name, default `ASR`.
- `endpoint`: default `ipc:asr`.
- `out_dir`: service output directory, default `${ASR_LAB_ROOT}/out`.
- `log_dir`: log directory relative to the repository root, default `logs`.
- `default_model`: `sensevoice-small`.
- `max_audio_bytes`: 268,435,456 bytes (256 MB).
- `worker_start_timeout_s`: 240 seconds; `worker_call_timeout_s`: 300 seconds.
- `models.sensevoice-small.python`: worker interpreter path, default `${ASR_LAB_ROOT}/envs/sensevoice/Scripts/python.exe`.
- `models.sensevoice-small.model_dir`: model directory, default `${ASR_LAB_ROOT}/models/SenseVoiceSmall`.
- `models.sensevoice-small.device`: `auto`, `cpu`, or `cuda`; overridden by `ASR_DEVICE`.
- `models.sensevoice-small.required_files`: five files checked before the worker starts.

Environment overrides:

- `ASR_LAB_ROOT`: data root for models, environments, and outputs.
- `ASR_DEVICE`: `cpu`, `cuda`, or `auto`.
- `ASR_LF_CONFIG`: alternate `service.json` path.
- `ASR_SERVICE_PYTHON` / `ASR_LF_PYTHON`: Python launcher used by helper scripts.
- `LF_SRC`: alternate directory containing the Python `lingofuse` package.

## Troubleshooting

- **`list_models` shows `python_missing`:** the worker interpreter path in `config/service.json` does not exist. Create the virtual environment at the configured path, or update `python` in the config. On Linux ensure `envs/sensevoice/bin/python` exists.
- **`list_models` shows `model_incomplete`:** one or more required files are missing or empty. Run `python scripts/download_models.py --check` and re-run the downloader.
- **`list_models` shows `stopped`:** the model is installed but the worker starts lazily on the first `asr.transcribe` call. Run a transcription to start it.
- **`MODEL_LOAD_FAILED` with CUDA error:** verify `torch.cuda.is_available()` in the worker environment and confirm the CUDA wheel matches the driver. Test with `ASR_DEVICE=cpu` to isolate GPU issues.
- **`AUDIO_UNSUPPORTED`:** use one of `.wav`, `.mp3`, `.flac`, `.m4a`, `.ogg`, `.opus`, `.aac`, `.wma`, `.webm`, or update the caller. The extension is checked before the worker runs.
- **`AUDIO_NOT_FOUND` or `AUDIO_EMPTY`:** the caller passed a missing or zero-byte path. All paths are local to the machine running the service.
- **`MODEL_NOT_READY`:** model directory exists but the worker failed during startup. Check `logs/worker_sensevoice-small.log` and `logs/asr_service.log`.
- **`BRIDGE_UNREACHABLE` in the WebUI:** start the LingoFuse HTTP Bridge on port 8082 and confirm `http://127.0.0.1:8082/ASR/asr.ping` responds. Flask must be installed in the Python that runs the bridge.
- **Missing LingoFuse DLL or shared library:** copy the native runtime into `deploy/` and restart the service. On Windows run `scripts\fetch_runtime.ps1`; on Linux supply `liblingofuse.so`.
- **Port already in use:** change the WebUI/bridge ports with `-BridgePort` / `-WebPort` on PowerShell or `--bridge-port` / `--web-port` on Unix, then update `--bridge` for the file-batch demo if needed.