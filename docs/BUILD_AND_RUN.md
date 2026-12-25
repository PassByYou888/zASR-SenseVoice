# Build and Run

> **Z core units are bundled**: the complete Z core Pascal source copy ships in `demos\pascal\zcore`; `-ZCoreDir` / `Z_CORE_DIR` defaults to that folder, so no external Z core path is required.


This guide starts from a clean checkout, prepares the model and Python environments, runs the service and demos, and compiles the Pascal CLI with FPC.

## Prerequisites

- Windows x64 for the verified path (Windows 10/11 or Windows Server).
- Python 3.10+ for the control process (verified with 3.13) and Python 3.12 for the model worker.
- Git and PowerShell.
- FPC 3.2.2 or newer in Delphi mode (`{$mode delphi}`) for the Pascal demo; Lazarus 4.8 includes a suitable FPC.
- Z core Pascal units containing `Z.Core.pas` and related units.
- LingoFuse Pascal bindings containing `lingofuse_import.pas` and related units.
- LingoFuse native runtime libraries for the service and Pascal executable.
- Optional: CUDA-enabled PyTorch and an NVIDIA GPU for GPU inference.

## 1. Prepare the checkout and data root

```powershell
cd <repository>
$env:ASR_LAB_ROOT = (Join-Path (Get-Location) 'data')
New-Item -ItemType Directory -Force -Path $env:ASR_LAB_ROOT | Out-Null
```

The service resolves `${ASR_LAB_ROOT}` in `config/service.json` to this directory. If `ASR_LAB_ROOT` is unset, the service defaults to `<repository>/data`.

## 2. Download and verify the model

```powershell
python scripts\download_models.py
python scripts\download_models.py --check
```

The downloader writes to `$env:ASR_LAB_ROOT\models\SenseVoiceSmall`. It needs no third-party package for the HTTPS fallback path; ModelScope SDK is attempted first when installed. Expected result is `ok: true` with five required files and 937,033,832 bytes total.

## 3. Create the model worker environment

```powershell
& "<python>" -m venv "$env:ASR_LAB_ROOT\envs\sensevoice"
& "$env:ASR_LAB_ROOT\envs\sensevoice\Scripts\python.exe" -m pip install --upgrade pip
& "$env:ASR_LAB_ROOT\envs\sensevoice\Scripts\python.exe" -m pip install --index-url https://download.pytorch.org/whl/cpu torch torchaudio
& "$env:ASR_LAB_ROOT\envs\sensevoice\Scripts\python.exe" -m pip install -r requirements\model.txt
```

For CUDA, install the matching CUDA PyTorch and torchaudio wheels (or use the default PyTorch wheel that matches your driver) and then install `requirements\model.txt`. Check CUDA with:

```powershell
& "$env:ASR_LAB_ROOT\envs\sensevoice\Scripts\python.exe" -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

`config/service.json` points at `${ASR_LAB_ROOT}/envs/sensevoice/Scripts/python.exe`. If your environment lives elsewhere, edit the `python` field for `sensevoice-small`. On Linux/macOS, the fallback logic accepts `envs/sensevoice/bin/python`.

## 4. Install the LingoFuse native runtime (Windows)

The native runtime is not committed. Copy the four DLLs into `deploy/`:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\fetch_runtime.ps1 -Source "<LingoFuse-root>\Binary"
```

Required files: `LingoFuse64.dll`, `z_ipc_64.dll`, `mimalloc64.dll`, `mimalloc-redirect.dll`. `asr_lf_service.py` adds `deploy/` to the DLL search path on Windows. The Pascal executable also expects these DLLs beside the executable; `scripts\build_pascal_demo.ps1` copies them from `deploy/` after compiling.

On Linux, copy `liblingofuse.so` and its dependencies into `deploy/` or expose them through `LD_LIBRARY_PATH`.

## 5. Build the Pascal CLI demo

Set the locations of the Z core units and LingoFuse Pascal bindings:

```powershell
$env:Z_CORE_DIR = '<libs>\zCore\src'
$env:LINGOFUSE_PASCAL_DIR = '<libs>\LingoFuse\pascal'
$env:FPC = '<Lazarus>\fpc\3.2.2\bin\x86_64-win64\fpc.exe'
powershell -ExecutionPolicy Bypass -File scripts\build_pascal_demo.ps1
```

> Pascal Make: the .lpi project is generated/corrected by `demos\pascal\pmmake.pms`; build with `pmmake demos\pascal\pmmake.pms --build --mode=Release` (Z core units must be on the global FPC path).

Alternatively pass parameters directly:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build_pascal_demo.ps1 `
  -Fpc '<path-to-fpc.exe>' -ZCoreDir '<dir-with-Z.Core.pas>' -LingoFusePascalDir '<dir-with-lingofuse_import.pas>'
```

The build command is equivalent to:

```powershell
fpc -Mdelphi -Fu"<repo>\clients\pascal" -Fu"<zcore>" -Fu"<lingofuse-pascal>" -FU"<repo>\Temp\dcu" -o"<repo>\demos\pascal\Binary\_1700_ZASR_SenseVoice_CLI.exe" demos\pascal\_1700_ZASR_SenseVoice_CLI\zasr_demo_cli.lpr
```

Build artifacts go to `demos\pascal\Binary\` and `Temp\dcu\`; both are ignored by Git. Compiled Pascal units used by the client are in `clients/pascal/`:

- `ASR.Types.pas`: transcript, model, service, and error types.
- `ASR.Json.pas`: small JSON helpers.
- `ASR.Protocol.pas`: request/response envelopes and error mapping.
- `ASR.Client.pas`: high-level `AsrClient` wrapper for `ipc:asr`.
- `ASR.Service.Manager.pas`: launches and attaches to the Python service from the exe/repository location.
- `lingofuse_helper.pas`, `lingofuse_import.pas`: vendored LingoFuse Pascal bindings.

## 6. Run the service manually

Check metadata without starting a resident service:

```powershell
python -X utf8 asr_lf_service.py --info
python -X utf8 asr_lf_service.py --models
```

Run one in-process transcription and exit:

```powershell
$env:ASR_DEVICE = 'cpu'     # or 'cuda'
python -X utf8 asr_lf_service.py --selftest --audio samples\en.mp3 --language auto
python -X utf8 asr_lf_service.py --selftest --audio samples\en.mp3 --language en --no-itn
```

Start the resident service:

```powershell
python -X utf8 asr_lf_service.py --endpoint ipc:asr
# or in the background with logs
powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1
powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -Stop
```

The service logs to stdout and `logs/asr_service.log`. The model worker starts on the first `asr.transcribe` call; the first call can take several seconds while FunASR loads `model.pt`. The resident service continues until `asr.shutdown` or process exit.

## 7. Run the Pascal CLI demo

With the service not already running, let the demo start its own service:

```powershell
$env:ASR_LAB_ROOT = '<data-root>'
$env:ASR_SERVICE_PYTHON = '<control-python>\python.exe'   # optional override
$env:ASR_DEVICE = 'cpu'
.\demos\pascal\Binary\_1700_ZASR_SenseVoice_CLI.exe --auto
```

`ASR_SERVICE_PYTHON` is optional. Without it, `TASRServiceManager` checks project virtual environments and every `python.exe` on `PATH`, and picks the first interpreter that can `import lingofuse`; only the worker virtual environment needs PyTorch and FunASR.

`--auto` starts a private service process, runs ten checks, stops the service, and writes `demos\pascal\Binary\_1700_ZASR_SenseVoice_CLI_result.json` and `_1700_ZASR_SenseVoice_CLI_run.log`. Exit code is 0 only when all checks pass.

Attach to an already-running service without spawning a new one:

```powershell
.\demos\pascal\Binary\_1700_ZASR_SenseVoice_CLI.exe --transcribe --audio=samples\en.mp3 --language=en --endpoint=ipc:asr
```

Option summary:

- `--auto`: run the full 10-check self-test (default if `--transcribe` is absent).
- `--transcribe`: transcribe one file using the running service.
- `--audio=<path>`: audio input; default is `samples\en.mp3` when launched from the repository layout.
- `--language=<code>`: `auto`, `zh`, `en`, `yue`, `ja`, `ko`, `nospeech`.
- `--model=<id>`: `sensevoice-small`.
- `--no-itn`: disable inverse text normalization.
- `--endpoint=<endpoint>`: default `ipc:asr`.
- `--keep-service`: leave an attached or launched service running after the demo.

The ten self-test checks are `service_ready`, `client_connect`, `info`, `list_models`, `list_languages`, `transcribe_sensevoice`, `error_unknown_model`, `error_missing_audio`, `model_ready`, and `service_stopped`.

## 8. Run the WebUI and file-batch demos

Install the HTTP Bridge dependency into the control Python:

```powershell
python -m pip install -r requirements\service.txt
```

Start the whole WebUI stack in one command:

```powershell
$env:ASR_LAB_ROOT = '<data-root>'
$env:ASR_SERVICE_PYTHON = '<python>\python.exe'
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_SenseVoice_WebUI\start_web_demo.ps1
```

That script starts the ASR service on `ipc:asr`, the HTTP Bridge on `127.0.0.1:8082`, and the WebUI server on `0.0.0.0:8092`, then prints the local and LAN URLs. Append `-Stop` to stop all three. Change ports with `-BridgePort` and `-WebPort`.

Run the file-batch demo against a running bridge:

```powershell
$env:ASR_LAB_ROOT = '<data-root>'
python -X utf8 demos\file_batch\_1702_ZASR_SenseVoice_FileReader\transcribe_files.py `
  --input samples --language auto --out-dir "$env:ASR_LAB_ROOT\out\file_demo_1702"
```

Open `batch_report.md` or `batch_report.json` in the output directory for results.

## 9. Linux and macOS startup

Shell helpers are provided for the Python components:

```bash
export ASR_LAB_ROOT="$HOME/asr-lab"
python3 scripts/download_models.py
bash scripts/run_selftest.sh --audio samples/en.mp3 --language auto
bash scripts/start_service.sh                  # --foreground to stay attached
bash demos/web/_1701_ZASR_SenseVoice_WebUI/start_web_demo.sh
bash demos/web/_1701_ZASR_SenseVoice_WebUI/start_web_demo.sh --stop
```

These scripts assume `python3` is available or `ASR_SERVICE_PYTHON` points to the control interpreter. The worker interpreter must exist at `$ASR_LAB_ROOT/envs/sensevoice/bin/python` or be configured explicitly in `config/service.json`. Linux runtime was not verified in this release.

## Rebuilding and checking the repository locally

- Re-run `scripts\build_pascal_demo.ps1` after changing Pascal sources.
- Re-run `python -X utf8 asr_lf_service.py --selftest --audio samples\en.mp3` after changing Python service code.
- Confirm the model layout before launching a demo: `python scripts\download_models.py --check`.
- Run the PowerShell syntax check or execute scripts with `-?`/`-h` help flags where supported; Unix scripts support `--help` for their primary options.
- The repository layout checks in this project require English-only Markdown and prohibit Markdown/HTML tables, tab characters, and ASCII box art in project documentation.