# Third-Party Notices

zASR-SenseVoice is released under the Apache License 2.0 (see `LICENSE`). It uses or references the following third-party components.

## Vendored source

### LingoFuse Python binding and HTTP Bridge

- Location: `vendor/lingofuse/`
- Copyright: LingoFuse authors
- License: MIT
- License text: `LICENSES/lingofuse-MIT.txt`
- Notes: The Python package is vendored so the service and demos can call the native LingoFuse runtime without a separate pip package. Native shared libraries are not included in this repository.

### LingoFuse Pascal bindings

- Location: `clients/pascal/lingofuse_helper.pas`, `clients/pascal/lingofuse_import.pas`
- License: MIT (same LingoFuse project)
- Notes: Included to let the Pascal client compile against LingoFuse.

## Model weights and upstream model code

### SenseVoiceSmall model

- Upstream repository: https://github.com/FunAudioLLM/SenseVoice
- Model repository: `FunAudioLLM/SenseVoiceSmall`
- Project download mirror: https://www.modelscope.cn/models/PassByYou888/SenseVoiceSmall
- Code license: MIT; a copy is provided in `LICENSES/SenseVoice-MIT.txt`.
- Model card license: Apache License 2.0; a copy is provided in `LICENSES/SenseVoiceSmall-Apache-2.0.txt`.
- Notes: Model weights are not included in the Git repository. They are downloaded by the user from ModelScope or Hugging Face. The ModelScope mirror is provided only for convenient download access and claims no new copyright over the weights.

### FunASR runtime

- Upstream: https://github.com/modelscope/FunASR
- License: MIT
- License text: `LICENSES/FunASR-MIT.txt`
- Notes: Installed as a Python dependency in the worker virtual environment; source is not vendored into this repository.

## Python dependencies installed by the user

The worker and bridge environments install third-party packages from PyPI or the PyTorch wheel index. These packages are not redistributed by this repository. Their licenses remain with their respective authors, including but not limited to:

- PyTorch and torchaudio (BSD-style license)
- FunASR (MIT)
- Flask (BSD-3-Clause)
- soundfile, cffi, NumPy, SciPy, librosa and related audio dependencies (their respective open-source licenses)
- huggingface_hub, modelscope, requests (their respective open-source licenses)

Review each package's license before redistribution in commercial or regulated environments.

## Native runtime binaries not included

The following native components are required at runtime on Windows x64 but are not committed to this repository:

- `LingoFuse64.dll`
- `z_ipc_64.dll`
- `mimalloc64.dll`
- `mimalloc-redirect.dll`

On other platforms, `liblingofuse.so` or the corresponding native library from LingoFuse must be supplied by the user. Obtain these files from the upstream LingoFuse distribution and comply with its license.

## Sample audio

- `samples/en.mp3` and `samples/zh.mp3` are the English and Chinese example clips shipped with the SenseVoiceSmall model repository, used here for demonstration and demos. Their use follows the upstream model repository terms. See `samples/README.md`.