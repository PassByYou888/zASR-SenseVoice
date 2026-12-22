# Platform Compatibility

## Verified scope

The following combinations were executed end to end for this release:

- **Operating system:** Windows x64 (tested on Windows with PowerShell).
- **Control process:** Python 3.13 standard library with the vendored LingoFuse Python binding; Flask installed for the HTTP Bridge.
- **Model worker:** Python 3.12 virtual environment, FunASR 1.4.30, `soundfile`, and PyTorch.
- **CPU inference:** PyTorch 2.16.0 CPU wheel; one-shot self-test, Pascal CLI 10-check self-test, WebUI sample, and three-file batch transcription all passed.
- **CUDA inference:** PyTorch 2.10.0+cu126 on a CUDA-enabled NVIDIA GPU; one-shot self-test and Pascal CLI 10-check self-test passed with device `cuda`.
- **Pascal compilation:** FPC 3.2.2 in Delphi mode (`-Mdelphi`) produced `_1700_ZASR_SenseVoice_CLI.exe`.
- **Pascal runtime:** the compiled executable passed 10/10 checks on both CPU and CUDA worker configurations.
- **WebUI:** desktop-width and narrow/mobile-width layouts rendered and transcribed real audio through the LingoFuse HTTP Bridge.
- **Audio formats actually exercised:** MP3 (48 kHz mono sample from the model repository) and WAV (16 kHz mono evaluation clips). The service whitelist also accepts `.flac`, `.m4a`, `.ogg`, `.opus`, `.aac`, `.wma`, and `.webm`, but those formats were not individually verified in this release.

## Included but not runtime-verified

- **Linux and macOS:** the Python control service, worker, downloader, WebUI proxy, and file-batch client are written with portable Python and include `scripts/start_service.sh`, `scripts/run_selftest.sh`, and `demos/web/_1701_ZASR_SenseVoice_WebUI/start_web_demo.sh`. These scripts were not executed as part of the verified release. On Linux the native LingoFuse shared library `liblingofuse.so` and the worker virtual environment layout `envs/sensevoice/bin/python` are required.
- **Pascal on Linux/macOS:** the Pascal source uses Delphi mode and conditional Windows units where applicable, but only the Windows x64 executable was compiled and run.
- **ARM and macOS Apple Silicon:** not tested. PyTorch and FunASR wheel availability on those targets must be checked separately.
- **Python versions other than 3.12/3.13:** the declared minimum is Python 3.10+ for the control code and model environment, but only 3.12 and 3.13 were exercised.

## Compiler compatibility

- Pascal source targets FPC 3.2.2 or newer in Delphi mode. The provided build script invokes `fpc -Mdelphi` and includes the repository's `clients/pascal` units, a directory containing `Z.Core.pas`, and the LingoFuse Pascal binding directory.
- Delphi compatibility was not verified for this repository. The previous Pascal demo template was written for FPC/Delphi-style Object Pascal, but no Delphi build was run here.
- Python code avoids platform-specific modules except guarded Windows DLL directory setup in `asr_lf_service.py`; config path resolution adds POSIX virtual-environment fallbacks automatically.

## Hardware notes

- CPU inference is the default fallback when CUDA is not available. A CPU-only PyTorch wheel is enough for the CPU path.
- GPU inference requires a CUDA-enabled PyTorch build visible to the worker environment. The worker verifies `torch.cuda.is_available()` at load time and reports an error rather than silently falling back if CUDA is explicitly requested but unavailable.
- For the short 7.18-second sample, CPU RTF was slightly better than CUDA RTF. GPU performance depends on clip length, batching, and driver/runtime versions; measure on your target workload.

## Port and local-network behavior

- Default service endpoint: LingoFuse `ipc:asr` (local IPC, not a TCP port).
- Default HTTP Bridge port: 8082.
- Default WebUI port: 8092, listening on `0.0.0.0` so devices on the same LAN can connect. Only expose this demo port on trusted networks; the demo has no authentication.
- The WebUI upload limit is 128 MB. The service-level audio limit is 256 MB. Both are configurable in code/config where applicable.

## Tested feature checklist

- Model download verification: five required files, 937,033,832 bytes.
- Resident LingoFuse service: starts, exposes all `asr.*` APIs, handles unknown model and missing audio errors, stops cleanly.
- Worker lifecycle: starts lazily on first transcription, stays resident, reports device and model readiness through `asr.list_models` and `asr.health`.
- Transcript metadata: language, emotion, event, ITN, duration, sample rate, channels, elapsed time, RTF.
- Pascal client: service launch, info, model list, language list, transcription, error paths, shutdown.
- WebUI: health probe, built-in sample transcription, upload proxy logic (used with the built-in sample path in the documented evidence), desktop and mobile responsive rendering.
- File batch: directory scan, three-file transcription, JSON and Markdown report generation, error accounting fields.