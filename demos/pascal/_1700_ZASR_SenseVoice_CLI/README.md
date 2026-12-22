# 1700 — zASR-SenseVoice Pascal CLI Demo

`zasr_demo_cli.lpr` is the reference Object Pascal client and command-line demo for the zASR-SenseVoice service (App `ASR`, endpoint `ipc:asr`). It compiles with FPC 3.2.2 in Delphi mode and uses the shared Pascal units in `clients/pascal/`.

## What it demonstrates

- Launching or attaching to the Python ASR service through `ASR.Service.Manager.pas`.
- Connecting a Pascal LingoFuse client to `ipc:asr`.
- Calling `asr.info`, `asr.list_models`, `asr.list_languages`, and `asr.transcribe`.
- Handling service errors (`UNKNOWN_MODEL`, `AUDIO_NOT_FOUND`).
- Writing a JSON result file and plain-text run log beside the executable.
- Clean shutdown of a privately launched service.

## Build

From the repository root:

```powershell
$env:Z_CORE_DIR = '<libs>\zCore\src'
$env:LINGOFUSE_PASCAL_DIR = '<libs>\LingoFuse\pascal'
powershell -ExecutionPolicy Bypass -File scripts\build_pascal_demo.ps1
```

The script compiles `zasr_demo_cli.lpr` with `fpc -Mdelphi` and copies the four LingoFuse DLLs from `deploy/` to `demos\pascal\Binary\`.

## Run

```powershell
$env:ASR_LAB_ROOT = '<data-root>'
$env:ASR_SERVICE_PYTHON = '<control-python>\python.exe'
.\demos\pascal\Binary\_1700_ZASR_SenseVoice_CLI.exe --auto
```

Options:

- `--auto`: run the full 10-check self-test and exit.
- `--transcribe`: transcribe one file using an existing or started service.
- `--audio=<path>`: input audio file.
- `--language=<code>`: `auto`, `zh`, `en`, `yue`, `ja`, `ko`, or `nospeech`.
- `--model=<id>`: default `sensevoice-small`.
- `--no-itn`: disable inverse text normalization.
- `--endpoint=<endpoint>`: default `ipc:asr`.
- `--keep-service`: do not stop the service after the run.

Set `$env:ASR_DEVICE = 'cuda'` or `'cpu'` to select the worker device for this run. If `ASR_SERVICE_PYTHON` is unset, the demo looks for a Python interpreter in the service configuration and environment.

## Outputs

- `demos\pascal\Binary\_1700_ZASR_SenseVoice_CLI_result.json`: structured run summary with `passed`, `total`, `ok`, each check, and transcription metadata.
- `demos\pascal\Binary\_1700_ZASR_SenseVoice_CLI_run.log`: human-readable PASS/FAIL log.
- Console output ends with `RESULT: 10/10 PASS` on success; exit code is 0.

## The 10 checks

- `service_ready`
- `client_connect`
- `info`
- `list_models`
- `list_languages`
- `transcribe_sensevoice`
- `error_unknown_model`
- `error_missing_audio`
- `model_ready`
- `service_stopped`

## Verified evidence

- CPU: `10/10 PASS`, device `cpu`, 7.18-second sample transcribed in 0.581 s (RTF 0.081). See `source-data/demo/_1700_ZASR_SenseVoice_CLI_result_cpu.json`.
- CUDA: `10/10 PASS`, device `cuda`, same sample transcribed in 0.744 s (RTF 0.104). See `source-data/demo/_1700_ZASR_SenseVoice_CLI_result_gpu_cuda.json`.
- Screenshot: `demos/screenshots/1700_pascal_cli.jpg`.

## Troubleshooting

- If the demo cannot find `asr_lf_service.py`, run the executable from the repository layout under `demos\pascal\Binary\`; the service manager searches upward from the executable directory.
- If the service fails to start, inspect `demos\pascal\Binary\asr_service_stdout.log` and `logs\asr_service.log`.
- If the worker reports missing files or a missing Python environment, run `python scripts\download_models.py --check` and verify `envs\sensevoice\Scripts\python.exe` exists under your `ASR_LAB_ROOT`.
- The demo writes raw local paths into its result JSON and log. Sanitize any copied evidence before committing it to a public repository.