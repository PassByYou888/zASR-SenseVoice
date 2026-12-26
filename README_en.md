# zASR-SenseVoice

> **Z-series open-source navigation**: this project is part of the Z-series open-source ecosystem. Project entry [zpascal.net/capability/asr-sensevoice.html](https://zpascal.net/capability/asr-sensevoice.html) · Capability and download overview [zpascal.net](https://zpascal.net/) · Desktop workbench [Z-Studio](https://zpascal.net/zstudio.html) · GitHub [@PassByYou888](https://github.com/PassByYou888) · Feedback [Issues](https://github.com/PassByYou888/zASR-SenseVoice/issues)

> Chinese version: [README.md](README.md) | English version: [README_en.md](README_en.md)

**Standalone single-backend speech-to-text (ASR) project: SenseVoiceSmall (FunAudioLLM, PyTorch/FunASR, Apache-2.0) + LingoFuse service + Pascal client and CLI demo + responsive WebUI / mobile web demo + audio-file batch transcription demo.**

The zASR series splits every speech-recognition backend into its own downloadable, runnable, independently published open-source repository. This is project 1 of the series: `zASR-SenseVoice`. It contains only the SenseVoiceSmall backend, loads model weights offline from a local directory, and can download those weights from the dedicated ModelScope repository `PassByYou888/SenseVoiceSmall`. It does not depend on a multi-engine bundle. The naming convention is strict: `zTTS-<backend>` is used only for text-to-speech projects and `zASR-<backend>` is used only for speech-to-text projects.

## Highlights

- **Single-model Python service:** `asr_lf_service.py` exposes LingoFuse App `ASR` (endpoint `ipc:asr`) and registers only the `sensevoice-small` model. Model loading and transcription are implemented in `src/zasr/workers/sensevoice.py`.
- **SenseVoiceSmall via FunASR:** multilingual speech recognition with automatic language detection, inverse text normalization (ITN), emotion tags, and audio-event tags. CPU inference is the default; CUDA is selected automatically when PyTorch sees a GPU, or forced with `ASR_DEVICE=cuda`.
- **Standalone model downloader:** `download_models.py` / `scripts/download_models.py` verifies the five files required by the worker and downloads the model from `PassByYou888/SenseVoiceSmall` (ModelScope SDK first, standard-library HTTPS fallback). Hugging Face `FunAudioLLM/SenseVoiceSmall` is available as an alternate source.
- **Pascal client and CLI demo (1700):** client units live in `clients/pascal/`; `demos/pascal/_1700_ZASR_SenseVoice_CLI/zasr_demo_cli.lpr` is a single-backend, 10-check self-test. It compiles with FPC 3.2.2 in Delphi mode and has been tested with both CPU and CUDA workers.
- **Responsive WebUI / mobile web demo (1701):** `demos/web/_1701_ZASR_SenseVoice_WebUI/` lets desktop and mobile browsers upload an audio file or run a built-in sample through the LingoFuse HTTP Bridge (`POST /ASR/asr.transcribe`), then shows transcript, language, emotion, event, timing, and RTF.
- **Audio-file batch transcription demo (1702):** `demos/file_batch/_1702_ZASR_SenseVoice_FileReader/transcribe_files.py` transcribes one file or a folder of audio files and writes `batch_report.json` and `batch_report.md`.
- **PyTorch/FunASR runtime is installed separately:** the worker lives in its own virtual environment so heavy ML dependencies stay isolated from the standard-library control service and Pascal clients.
- **Verified on Windows x64:** FPC 3.2.2 build succeeds; Pascal CLI reports `10/10 PASS` on CPU and CUDA; service self-tests pass on CPU and CUDA; WebUI and file-batch demos transcribe real audio; model verification reports `5/5` required files.

## Can it run on CPU and GPU?

- **CPU: yes, and it is the default choice when no CUDA GPU is visible.** A CPU-only PyTorch wheel is sufficient. The CPU self-test, Pascal CLI, WebUI, and file-batch demo were all run on CPU. For the 7.18-second English sample, Pascal CLI reported RTF 0.081 and the one-shot service self-test reported RTF 0.0962.
- **GPU: yes, and it has been verified.** Install the CUDA build of PyTorch and set `"device": "cuda"` in `config/service.json`, or pass `ASR_DEVICE=cuda`. With a CUDA-enabled PyTorch build, the worker loads the same local weights onto the GPU. Both the one-shot self-test and the Pascal CLI 10-check self-test passed on CUDA.
- **Which is faster?** For a short 7.18-second clip, CPU RTF 0.081 was slightly faster than CUDA RTF 0.104 because GPU kernel-launch and memory-transfer overhead dominate. GPU execution becomes useful for longer clips, batched files, or busier workloads; benchmark with representative audio before choosing.
- For installation steps, dependency groups, and troubleshooting, see [`docs/DEPENDENCIES.md`](docs/DEPENDENCIES.md).

## Python dependencies

The project uses three separate Python environments. Do not mix them into one environment.

1. **Control service and tools** (`asr_lf_service.py`, `src/zasr/`, `serve_web_demo.py`, `transcribe_files.py`): Python 3.10+ (tested with Python 3.13 for the control process and Python 3.12 for the worker), standard library plus the vendored `vendor/lingofuse` Python binding. No third-party packages are required for the resident service, the WebUI proxy, or the file-batch client.
2. **SenseVoiceSmall inference worker** (`src/zasr/workers/sensevoice.py`): Python 3.12 is recommended. Install `requirements/model.txt`: `funasr>=1.2.0`, `torch>=2.2.0`, `torchaudio>=2.2.0`, `soundfile>=0.12.1`, `huggingface_hub>=0.23.0`, `modelscope>=1.20.0`, and `requests>=2.31.0`. Verified with FunASR 1.4.30 and PyTorch 2.16.0 (CPU wheel); CUDA was verified with PyTorch 2.10.0+cu126.
3. **LingoFuse HTTP Bridge and optional downloader helpers:** install `requirements/service.txt` into the control-process Python, which provides `flask>=3.0` for `vendor/lingofuse/bridge.py` and `requests` / `modelscope` for the optional SDK download path. The WebUI proxy, file-batch demo, and Pascal demo use only the standard library plus the vendored runtime.

CPU and GPU worker installation commands:

```powershell
# CPU worker (recommended first)
& "<worker-python>" -m venv "<data-root>\envs\sensevoice"
& "<data-root>\envs\sensevoice\Scripts\python.exe" -m pip install --index-url https://download.pytorch.org/whl/cpu torch torchaudio
& "<data-root>\envs\sensevoice\Scripts\python.exe" -m pip install -r requirements\model.txt

# GPU worker: install the default PyTorch wheel for your CUDA driver instead
& "<data-root>\envs\sensevoice\Scripts\python.exe" -m pip install torch torchaudio
& "<data-root>\envs\sensevoice\Scripts\python.exe" -m pip install -r requirements\model.txt
```

On Linux the virtual environment uses `bin/python` instead of `Scripts\python.exe`. The service automatically falls back to `envs/sensevoice/bin/python` when the configured Windows interpreter path does not exist.

## Where are the models downloaded from?

- Dedicated ModelScope repository: https://www.modelscope.cn/models/PassByYou888/SenseVoiceSmall (a mirror of upstream `FunAudioLLM/SenseVoiceSmall`, collected for this project).
- Upstream model: `FunAudioLLM/SenseVoiceSmall`; upstream code: https://github.com/FunAudioLLM/SenseVoice ; runtime: FunASR https://github.com/modelscope/FunASR .
- Model license: Apache-2.0 (as declared on the model card).
- Required files, stored by default under `<data-root>/models/SenseVoiceSmall/`: `model.pt` (936,291,369 bytes), `config.yaml`, `am.mvn`, `tokens.json`, and `chn_jpn_yue_eng_ko_spectok.bpe.model`. Total required size: 937,033,832 bytes. Optional files `configuration.json` and `README.md` are downloaded when absent.
- Download and verify:

```powershell
$env:ASR_LAB_ROOT = (Join-Path (Get-Location) 'data')
python scripts\download_models.py                  # ModelScope SDK, then HTTPS fallback
python scripts\download_models.py --check          # verify local files only, no download
python scripts\download_models.py --target "<model-dir>" --check
python scripts\download_models.py --source huggingface
```

Expected verification result: `ok: true` with all five required files marked `ok: true` and `model.pt` at least 900,000,000 bytes. The downloader checks file presence and minimum size; it does not verify a cryptographic hash. Model weights are never committed to Git. See [`docs/MODELS.md`](docs/MODELS.md) for details.

## Quick start (Windows x64)

### 1. Prepare the data root

The service uses `ASR_LAB_ROOT` as its data root for models, the worker virtual environment, and output files. If it is not set, the default is `<repository>/data`. The examples below use a `data` folder inside the repository:

```powershell
cd <repository>
$env:ASR_LAB_ROOT = (Join-Path (Get-Location) 'data')
```

### 2. Download and verify the models

```powershell
python scripts\download_models.py
python scripts\download_models.py --check
```

If the model already exists in an existing data root, point `ASR_LAB_ROOT` at that root and run `--check`.

### 3. Prepare the worker Python environment

Create `<data-root>\envs\sensevoice` and install the worker dependencies as shown in the Python dependencies section. In `config\service.json`, the model worker `python` defaults to `${ASR_LAB_ROOT}\envs\sensevoice\Scripts\python.exe` and `model_dir` defaults to `${ASR_LAB_ROOT}\models\SenseVoiceSmall`; change them if your paths differ.

### 4. Start the service and run a self-test

The control process only needs the Python standard library:

```powershell
python -X utf8 asr_lf_service.py --info
python -X utf8 asr_lf_service.py --models
python -X utf8 asr_lf_service.py --selftest --audio samples\en.mp3 --language auto
# Force CPU or CUDA for the self-test / worker:
$env:ASR_DEVICE = 'cpu'     # or 'cuda'
# Resident service: registers LingoFuse App ASR / endpoint ipc:asr
python -X utf8 asr_lf_service.py --endpoint ipc:asr
# Or use the helper script
powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -Foreground
powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -Stop
```

A successful self-test prints JSON with `"ok": true`, the transcript, detected language, emotion, event, `duration_s`, `elapsed_s`, `rtf`, and `device`.

### 5. Start the LingoFuse HTTP Bridge (required by the WebUI and file-batch demos)

```powershell
python -m pip install -r requirements\service.txt
python -X utf8 vendor\lingofuse\bridge.py --endpoint ipc:asr --app ASR --port 8082 --timeout 300000 --no-precheck
```

The bridge translates HTTP `POST /ASR/asr.transcribe` into a LingoFuse Call to App `ASR` (`ipc:asr`).

### 6. Start the WebUI / mobile web demo in one command (service + bridge + web server)

```powershell
$env:ASR_LAB_ROOT = '<data-root>'
$env:ASR_SERVICE_PYTHON = '<Python>\python.exe'
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_SenseVoice_WebUI\start_web_demo.ps1
```

- On the PC, open `http://127.0.0.1:8092/`. On a phone connected to the same Wi-Fi network, open the `http://<PC-LAN-IP>:8092/` address printed by the script.
- Stop: append `-Stop` to the same command.
- Default ports are Bridge `8082` and WebUI `8092`; change them with `-BridgePort` or `-WebPort`. See [`demos/web/_1701_ZASR_SenseVoice_WebUI/README.md`](demos/web/_1701_ZASR_SenseVoice_WebUI/README.md).

### 7. Run the audio-file batch demo

```powershell
$env:ASR_LAB_ROOT = '<data-root>'
python -X utf8 demos\file_batch\_1702_ZASR_SenseVoice_FileReader\transcribe_files.py `
  --input samples --language auto --out-dir "<data-root>\out\file_demo_1702"
```

The command prints one status line per file and writes `batch_report.json` and `batch_report.md` to the output directory. Use `--recursive` for sub-folders, `--no-itn` to disable normalization, and `--bridge http://127.0.0.1:8082` to point at another bridge. See [`demos/file_batch/_1702_ZASR_SenseVoice_FileReader/README.md`](demos/file_batch/_1702_ZASR_SenseVoice_FileReader/README.md).

### 8. Prepare the LingoFuse runtime and build the Pascal demo

The Pascal demo requires four LingoFuse native DLLs (`LingoFuse64.dll`, `z_ipc_64.dll`, `mimalloc64.dll`, and `mimalloc-redirect.dll`). They are not distributed in the Git repository:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\fetch_runtime.ps1 -Source "<LingoFuse-root>\Binary"
powershell -ExecutionPolicy Bypass -File scripts\build_pascal_demo.ps1
```

> Pascal Make: the .lpi project is generated/corrected by `demos\pascal\pmmake.pms`; build with `pmmake demos\pascal\pmmake.pms --build --mode=Release` (Z core units must be on the global FPC path).

Building requires FPC 3.2.2 or newer (`<Lazarus>\fpc\3.2.2\bin\x86_64-win64\fpc.exe`), the Z core Pascal units (`Z.Core.pas` and related units), and the LingoFuse Pascal bindings (`lingofuse_import.pas` and related units). Set `Z_CORE_DIR` and `LINGOFUSE_PASCAL_DIR` or pass `-ZCoreDir` / `-LingoFusePascalDir`. See [`docs/BUILD_AND_RUN.md`](docs/BUILD_AND_RUN.md) for full build instructions.

### 9. Run the Pascal demo

```powershell
$env:ASR_LAB_ROOT = '<data-root>'
$env:ASR_SERVICE_PYTHON = '<Python>\python.exe'   # optional: overrides automatic control-Python discovery
.\demos\pascal\Binary\_1700_ZASR_SenseVoice_CLI.exe --auto
.\demos\pascal\Binary\_1700_ZASR_SenseVoice_CLI.exe --transcribe --audio=samples\en.mp3 --language=en
```

`--auto` starts the model service, runs 10 checks, and stops the service. Results are written to `demos\pascal\Binary\_1700_ZASR_SenseVoice_CLI_result.json` and `_run.log`. Expected result: `RESULT: 10/10 PASS` (exit code 0). Other options are `--model=`, `--language=`, `--no-itn`, `--endpoint=`, and `--keep-service`. For a CUDA run set `$env:ASR_DEVICE = 'cuda'` before starting the demo.

When `ASR_SERVICE_PYTHON` is omitted, `TASRServiceManager` probes project virtual environments and every `python.exe` on `PATH`, then selects the first interpreter that can `import lingofuse`. A model worker virtual environment can stay isolated without `lingofuse`.

## Quick start (Linux / macOS)

The Python service, worker, downloader, WebUI proxy, and file-batch demo use portable Python code and include shell helpers:

```bash
export ASR_LAB_ROOT="$HOME/asr-lab"
python3 scripts/download_models.py
# Create the worker virtual environment at $ASR_LAB_ROOT/envs/sensevoice
# and copy liblingofuse.so (plus its dependencies) into deploy/ first.
bash scripts/run_selftest.sh --audio samples/en.mp3 --language auto
bash scripts/start_service.sh                 # add --foreground to stay attached
bash demos/web/_1701_ZASR_SenseVoice_WebUI/start_web_demo.sh
bash demos/web/_1701_ZASR_SenseVoice_WebUI/start_web_demo.sh --stop
```

Linux and macOS runtime behavior was not verified in this release; see [`PLATFORM_COMPATIBILITY.md`](PLATFORM_COMPATIBILITY.md) for the exact tested scope.

## Architecture

```mermaid
flowchart LR
  P["Pascal CLI 1700"] -->|"LingoFuse ipc:asr (App ASR)"| S["asr_lf_service.py (Python control process)"]
  W["WebUI 1701 (desktop / mobile browser)"] --> H["serve_web_demo.py :8092"]
  F["File Batch 1702 (transcribe_files.py)"] -->|"POST /ASR/asr.transcribe"| B["LingoFuse HTTP Bridge :8082 (vendor/lingofuse/bridge.py)"]
  H -->|"POST /ASR/asr.transcribe"| B
  B --> S
  S --> C["worker sensevoice.py (sensevoice venv + FunASR + PyTorch, CPU default / CUDA optional)"]
  C --> E["models/SenseVoiceSmall (model.pt, config.yaml, am.mvn, tokens.json, BPE vocab)"]
  C --> O["UTF-8 JSON transcript, language, emotion, event, timing, RTF"]
```

## Repository layout

- `asr_lf_service.py`: service entry point (`--info`, `--models`, `--selftest --audio`, resident service).
- `src/zasr/`: service config, protocol, worker manager, LingoFuse transport, and the single worker `workers/sensevoice.py`.
- `config/service.json`: service config for the single `sensevoice-small` model (`device` defaults to `auto`; set `cuda` or `cpu` explicitly if desired).
- `download_models.py`, `scripts/download_models.py`: model downloader and verifier.
- `requirements/model.txt`: worker dependencies. `requirements/service.txt`: HTTP Bridge and optional downloader helpers.
- `vendor/lingofuse/`: vendored LingoFuse Python binding and HTTP Bridge (MIT; used by the service and WebUI to call the native library).
- `clients/pascal/`: Pascal client units (`ASR.Types.pas`, `ASR.Json.pas`, `ASR.Protocol.pas`, `ASR.Client.pas`, `ASR.Service.Manager.pas`, plus LingoFuse bindings).
- `demos/pascal/_1700_ZASR_SenseVoice_CLI/`: Pascal CLI demo source; build output goes to `demos/pascal/Binary/` (executables and native libraries are ignored by Git).
- `demos/web/_1701_ZASR_SenseVoice_WebUI/`: responsive WebUI / mobile web demo (`index.html`, `serve_web_demo.py`, Windows and Unix launch scripts).
- `demos/file_batch/_1702_ZASR_SenseVoice_FileReader/`: audio-file batch transcription demo (`transcribe_files.py`).
- `demos/screenshots/`: real-run JPG screenshots (embedded at the end of this README).
- `samples/`: built-in English and Chinese audio samples for the demos.
- `source-data/demo/`: sanitized real-run evidence (CLI results, CPU and CUDA self-test JSON, WebUI response, batch reports).
- `scripts/`: model download, runtime fetch, service start, self-test, Pascal build, and Unix shell helpers.
- `docs/`: dependency, model, demo, build/run, and API documentation.
- `LICENSES/`, `THIRD_PARTY_NOTICES.md`, `LICENSE`: licenses and third-party notices.

## Verified results

- **Pascal CLI on CPU:** `RESULT: 10/10 PASS` (exit code 0). The transcribe check returned the expected English sentence in 0.581 seconds for 7.18 seconds of audio (RTF 0.081, device `cpu`). Exact checks are in `source-data/demo/_1700_ZASR_SenseVoice_CLI_result_cpu.json` and `_1700_ZASR_SenseVoice_CLI_run_cpu.log`.
- **Pascal CLI on CUDA:** `RESULT: 10/10 PASS` (exit code 0). The transcribe check returned the same sentence in 0.744 seconds (RTF 0.104, device `cuda`). Exact checks are in `source-data/demo/_1700_ZASR_SenseVoice_CLI_result_gpu_cuda.json`.
- **Service self-test on CPU:** passes with `ok=true`; 7.18-second sample transcribed in 0.69 seconds (RTF 0.0962). See `source-data/demo/selftest_cpu_20261222.json`.
- **Service self-test on CUDA:** passes with `ok=true`; one-shot process transcribed in 2.144 seconds (RTF 0.2987). The one-shot includes process startup, model load, and first CUDA kernel initialization, so it is not a steady-state GPU throughput comparison. See `source-data/demo/selftest_cuda_20261222.json`.
- **WebUI demo:** `/api/health` returns `ok=true`; `/api/sample` transcribed `en.mp3` through the HTTP Bridge and resident service in 0.544 seconds (RTF 0.0758, device `cpu`). See `source-data/demo/webui_cpu_20261222.json` and the desktop/mobile screenshots below.
- **File-batch demo:** 3/3 English audio files succeeded; 19.24 seconds of audio was transcribed in 1.459 seconds of inference (0.511 s, 0.452 s, 0.496 s per file); total wall time 1.97 seconds. See `source-data/demo/batch_cpu_20261222.json` and `.md`.
- **Model verification:** `scripts/download_models.py --check` verifies all five required files, total 937,033,832 bytes, with `model.pt` at 936,291,369 bytes.
- **Prior FLEURS benchmark for this model family:** 100 Chinese and 100 English FLEURS clips (2250.5 seconds total) gave Chinese CER 8.53%, English WER 10.79%, and average CPU RTF 0.0444 for 200 clips. These numbers come from the earlier model evaluation in this workspace and are provided as context; the project results above are the reproducible single-project checks.

## Models and upstream

- Model: SenseVoiceSmall (`FunAudioLLM/SenseVoiceSmall`, Apache-2.0). Upstream code: https://github.com/FunAudioLLM/SenseVoice .
- Runtime: FunASR (MIT), https://github.com/modelscope/FunASR .
- Dedicated ModelScope repository: https://www.modelscope.cn/models/PassByYou888/SenseVoiceSmall (default download source for this repository; collected as a convenient mirror; no new copyright is claimed over third-party weights).
- This repository is the first standalone project of the zASR series. It contains the service, worker, model manifest and verifier, Pascal client and CLI demo, WebUI demo, file-batch demo, and English documentation. The Pascal demo was adapted from the author's existing Pascal service/demo template into a single-backend self-test; the WebUI and file-batch demos are new in this repository.

## Known scope

- Verified on Windows x64 only. Linux/macOS shell helpers are included but not runtime-verified.
- Contains only the SenseVoiceSmall (FunASR) backend; it does not include other ASR engines.
- Best suited to short clips up to about 30 seconds; very long recordings should be segmented by the caller before transcription.
- There is no native desktop GUI; the repository provides a Pascal CLI demo, a responsive WebUI for desktop/mobile browsers, and an audio-file batch demo.
- Model weights and LingoFuse native libraries are not distributed through Git; `vendor/lingofuse` Python code is vendored under MIT.
- Input audio extensions accepted by the service are `.wav`, `.mp3`, `.flac`, `.m4a`, `.ogg`, `.opus`, `.aac`, `.wma`, and `.webm`; default maximum file size is 256 MB for the service and 128 MB for the WebUI upload endpoint. WAV input at 16 kHz mono is recommended for best results.

## Documentation

- [`docs/DEPENDENCIES.md`](docs/DEPENDENCIES.md): dependencies, CPU/GPU support, installation, and troubleshooting.
- [`docs/MODELS.md`](docs/MODELS.md): model repository, file list, download, verification, and license.
- [`docs/DEMOS.md`](docs/DEMOS.md): architecture, startup, and verification for the 1700, 1701, and 1702 demos.
- [`docs/BUILD_AND_RUN.md`](docs/BUILD_AND_RUN.md): building from scratch, starting the service, and compiling/running the Pascal demo.
- [`docs/API.md`](docs/API.md): LingoFuse API, error codes, and HTTP Bridge/WebUI routes.
- [`PLATFORM_COMPATIBILITY.md`](PLATFORM_COMPATIBILITY.md): verified platform and compiler scope.
- [`demos/pascal/LEDGER.md`](demos/pascal/LEDGER.md): demo numbering and ownership ledger.

## License

- Original code and documentation in this repository: Apache-2.0, see `LICENSE`.
- Third-party source, model weights, and dependency licenses: see `THIRD_PARTY_NOTICES.md` and `LICENSES/`.

## Demo screenshots

### 1700 · Pascal CLI (`10/10 PASS`)

![Pascal CLI 10/10 PASS](demos/screenshots/1700_pascal_cli.jpg)

### 1701 · WebUI desktop (LingoFuse HTTP Bridge -> ipc:asr)

![WebUI desktop](demos/screenshots/1701_webui_desktop.jpg)

### 1701 · WebUI narrow / mobile layout

![WebUI mobile](demos/screenshots/1701_webui_mobile.jpg)

### 1702 · Audio-file batch transcription demo

![File batch demo](demos/screenshots/1702_file_batch.jpg)

<!-- ZMODELS:START -->
## Available Models (ModelScope PassByYou888)

The local models used by this project are hosted by [PassByYou888](https://www.modelscope.cn/organization/PassByYou888) on ModelScope (15 applicable models). See [MODELS.md](MODELS.md) for each model's role in this project, upstream origin, license and download command. Web archive: [zpascal.net/models.html](https://zpascal.net/models.html).

Applicable models: `campplus-3dspeaker-16k`, `frcrn-ans-cirm-16k`, `emotion2vec-plus-large`, `zipformer-audio-tagging`, `dolphin-cn-dialect-base`, `dolphin-small`, `tele-speech-asr1.0-base`, `seaco-paraformer-large`, `belle-whisper-large-v3-turbo-zh-ct2`, `glm-asr-nano-2512`, `dolphin-cn-dialect-small`, `chinese-wav2vec2-base`, `speech-eres2netv2-sv-zh-cn-16k`, `speech-campplus-speaker-diarization-common`, `tele-speech-asr1.0-large-kespeech`
<!-- ZMODELS:END -->
