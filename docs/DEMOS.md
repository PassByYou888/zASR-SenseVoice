# Demos

The repository ships three independent demos that all drive the same resident service (App `ASR`, endpoint `ipc:asr`).

```mermaid
flowchart LR
  C["1700 Pascal CLI (FPC / LingoFuse client)"] -->|"ipc:asr"| S["ASR service"]
  W["1701 WebUI (browser, phone or desktop)"] --> H["serve_web_demo.py :8092"]
  F["1702 File Batch (transcribe_files.py)"] -->|"POST /ASR/asr.transcribe"| B["LingoFuse HTTP Bridge :8082"]
  H -->|"POST /ASR/asr.transcribe"| B
  B --> S
  S --> M["SenseVoiceSmall worker (CPU or CUDA)"]
```

## 1700 — Pascal CLI demo

Location: `demos/pascal/_1700_ZASR_SenseVoice_CLI/zasr_demo_cli.lpr`

Purpose: a single-binary self-test and transcription client for Windows, written in Object Pascal and compiled with FPC in Delphi mode. It is the reference client for the Pascal `ASR.*` units.

How to run:

```powershell
$env:ASR_LAB_ROOT = '<data-root>'
$env:ASR_SERVICE_PYTHON = '<control-python>\python.exe'   # optional override
.\demos\pascal\Binary\_1700_ZASR_SenseVoice_CLI.exe --auto
```

Default behavior (`--auto`):

1. Locates `asr_lf_service.py` relative to the executable/repository layout and starts it on a private LingoFuse endpoint unless a service is already reachable.
2. Waits for the service to publish `asr.info`.
3. Runs 10 checks: `service_ready`, `client_connect`, `info`, `list_models`, `list_languages`, `transcribe_sensevoice`, `error_unknown_model`, `error_missing_audio`, `model_ready`, `service_stopped`.
4. Writes `_1700_ZASR_SenseVoice_CLI_result.json` and `_1700_ZASR_SenseVoice_CLI_run.log` beside the executable.
5. Returns exit code 0 only on 10/10 PASS.

Single-file mode:

```powershell
.\demos\pascal\Binary\_1700_ZASR_SenseVoice_CLI.exe --transcribe --audio=samples\en.mp3 --language=en
```

Useful options: `--model=sensevoice-small`, `--language=auto`, `--no-itn`, `--endpoint=ipc:asr`, `--keep-service`.

Verified evidence:

- CPU: `10/10 PASS`, transcript returned in 0.581 s for 7.18 s of audio, RTF 0.081. Evidence: `source-data/demo/_1700_ZASR_SenseVoice_CLI_result_cpu.json` and `_1700_ZASR_SenseVoice_CLI_run_cpu.log`.
- CUDA (`ASR_DEVICE=cuda`): `10/10 PASS`, transcript returned in 0.744 s, RTF 0.104. Evidence: `source-data/demo/_1700_ZASR_SenseVoice_CLI_result_gpu_cuda.json` and `_1700_ZASR_SenseVoice_CLI_run_gpu_cuda.log`.

The Pascal demo requires the four LingoFuse DLLs beside the executable; `scripts\build_pascal_demo.ps1` copies them from `deploy/`.

See `demos/pascal/_1700_ZASR_SenseVoice_CLI/README.md` and `demos/pascal/LEDGER.md`.

## 1701 — Responsive WebUI / mobile web demo

Location: `demos/web/_1701_ZASR_SenseVoice_WebUI/`

Purpose: let a desktop or phone browser submit an audio upload or a built-in sample and view the transcript plus language, emotion, audio-event, timing, RTF, and model details. The page is a single self-contained HTML file with inline CSS and JavaScript and does not use external CDNs.

Components:

- `index.html`: responsive UI with drag-and-drop upload, mobile layout, sample buttons, language selector, ITN toggle, transcript card, copy and download buttons.
- `serve_web_demo.py`: standard-library HTTP server on port 8092 by default. Serves the page, proxies `/api/health`, `/api/sample`, and raw upload `/api/transcribe` to the HTTP Bridge on port 8082, and persists uploads under `<out_dir>/uploads/`.
- `start_web_demo.ps1`: Windows launcher that starts the ASR service, the LingoFuse HTTP Bridge, and the WebUI server, prints local and LAN URLs, and supports `-Stop`.
- `start_web_demo.sh`: Linux/macOS launcher with the same three processes and `--stop`.

Start/stop on Windows:

```powershell
$env:ASR_LAB_ROOT = '<data-root>'
$env:ASR_SERVICE_PYTHON = '<control-python>\python.exe'   # optional override
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_SenseVoice_WebUI\start_web_demo.ps1
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_SenseVoice_WebUI\start_web_demo.ps1 -Stop
```

Then open `http://127.0.0.1:8092/` on the PC or the printed `http://<PC-LAN-IP>:8092/` on a phone connected to the same network. The default bridge port is 8082 and the WebUI port is 8092; customize with `-BridgePort` and `-WebPort` (Windows) or `--bridge-port` and `--web-port` (Unix).

Dependency note: the HTTP Bridge uses Flask. Install `requirements\service.txt` into the control Python before starting the stack. The proxy server itself uses only the standard library.

Verified evidence:

- `GET /api/health` returned `ok: true`, bridge HTTP 200, and a live `asr.ping` response.
- `POST /api/sample` with `en.mp3` returned the expected transcript in 0.544 s for 7.18 s audio, RTF 0.0758, device `cpu`.
- Desktop screenshot: `demos/screenshots/1701_webui_desktop.jpg` (1440x840 capture).
- Mobile screenshot: `demos/screenshots/1701_webui_mobile.jpg` (narrow layout, content cropped to remove empty space).
- JSON response: `source-data/demo/webui_cpu_20261222.json`.

Privacy behavior: uploaded audio is written to the local output directory and passed by local path to the local service. The page does not send audio to a third-party server. The service and bridge must run on the same machine because the bridge expects a local absolute audio path.

See `demos/web/_1701_ZASR_SenseVoice_WebUI/README.md` and `docs/API.md`.

## 1702 — Audio-file batch transcription demo

Location: `demos/file_batch/_1702_ZASR_SenseVoice_FileReader/transcribe_files.py`

Purpose: transcribe one audio file or a folder of audio files through the HTTP Bridge and produce machine-readable and human-readable reports. It is useful for batch testing, archive transcription, and proving throughput on multiple clips.

Requirements: a running ASR service and a running LingoFuse HTTP Bridge (see 1701 or start them manually). The script uses only the standard library.

Run:

```powershell
$env:ASR_LAB_ROOT = '<data-root>'
python -X utf8 demos\file_batch\_1702_ZASR_SenseVoice_FileReader\transcribe_files.py `
  --input samples --language auto --out-dir "$env:ASR_LAB_ROOT\out\file_demo_1702"
```

Options:

- `--input`: audio file or directory (required).
- `--recursive`: scan subdirectories.
- `--extensions`: comma-separated whitelist (default covers `.wav`, `.mp3`, `.flac`, `.m4a`, `.ogg`, `.opus`, `.aac`, `.wma`, `.webm`).
- `--language`: `auto`, `zh`, `en`, `yue`, `ja`, `ko`, `nospeech`.
- `--no-itn`: disable inverse text normalization.
- `--model`: default `sensevoice-small`.
- `--bridge`: bridge base URL, default `http://127.0.0.1:8082`.
- `--out-dir`: report directory; defaults to `<repo>/out/batch_<timestamp>`.
- `--timeout`: per-file timeout in seconds, default 330.

Outputs:

- Console summary with one line per file, audio duration, inference time, RTF, language/emotion/event tags, and transcript.
- `batch_report.json`: summary plus per-item transcript fields.
- `batch_report.md`: readable report with sections for each file.

Verified evidence: three English audio files (`01_greeting.mp3`, `02_moon.wav`, `03_atoms.wav`) succeeded 3/3; 19.24 s audio, 1.459 s total inference, 1.97 s wall time, device `cpu`. Evidence files: `source-data/demo/batch_cpu_20261222.json` and `batch_cpu_20261222.md`.

See `demos/file_batch/_1702_ZASR_SenseVoice_FileReader/README.md`.

## Demo numbering ledger

The numbering convention is maintained in `demos/pascal/LEDGER.md`:

- `_1700_ZASR_SenseVoice_CLI`: Pascal CLI self-test and transcription client.
- `_1701_ZASR_SenseVoice_WebUI`: responsive desktop/mobile WebUI demo.
- `_1702_ZASR_SenseVoice_FileReader`: audio-file batch transcription demo.

Keep numbers unique when adding demos; do not renumber existing demos or screenshots after publication.