# Models

zASR-SenseVoice contains exactly one speech-recognition backend: SenseVoiceSmall, loaded through FunASR and PyTorch.

## Model identity

- Model family: SenseVoiceSmall (`FunAudioLLM/SenseVoiceSmall`).
- Upstream code: https://github.com/FunAudioLLM/SenseVoice .
- Runtime code: FunASR, https://github.com/modelscope/FunASR (MIT).
- Model license: Apache-2.0, as declared on the upstream model card. A copy of the license text is in `LICENSES/SenseVoiceSmall-Apache-2.0.txt`.
- Languages supported by this project: `auto`, `zh`, `en`, `yue`, `ja`, `ko`, `nospeech`.
- Features exposed by the worker: multilingual speech recognition, language identification, inverse text normalization, emotion tags, and audio-event tags.
- Recommended audio: 16 kHz mono WAV; clips up to about 30 seconds.

## Download repositories

- **Default source in this project:** https://www.modelscope.cn/models/PassByYou888/SenseVoiceSmall . This is a ModelScope mirror of the upstream model collected for convenient, reliable project downloads. It does not claim new copyright over third-party weights.
- **Alternate source:** Hugging Face `FunAudioLLM/SenseVoiceSmall` via `--source huggingface`.
- The downloader first checks the local target directory. If all required files are present and pass the minimum-size checks, it prints `[ok] model already complete` and exits without downloading.
- With `--source modelscope` the script tries the ModelScope SDK (`modelscope.snapshot_download`) and falls back to standard-library HTTPS downloads from `https://www.modelscope.cn/models/{repo}/resolve/{revision}/{path}` if the SDK is unavailable or fails. `--source huggingface` uses the standard-library HTTPS path directly.

## Files in the model directory

Default location: `<ASR_LAB_ROOT>/models/SenseVoiceSmall/`.

Required files checked by `scripts/download_models.py --check` and by the service worker:

- `model.pt` — 936,291,369 bytes (minimum accepted size in the verifier is 900,000,000 bytes).
- `config.yaml` — 1,855 bytes.
- `am.mvn` — 11,203 bytes.
- `tokens.json` — 352,064 bytes.
- `chn_jpn_yue_eng_ko_spectok.bpe.model` — 377,341 bytes.

Total of the five required files: 937,033,832 bytes.

Optional files downloaded when missing:

- `configuration.json` — 396 bytes.
- `README.md` — 15,989 bytes.

The local model directory may also contain a small `.gitattributes` file from the upstream snapshot; it is not required by the worker. Model weights are ignored by `.gitignore` and must never be committed to Git.

## Download and verify

```powershell
$env:ASR_LAB_ROOT = (Join-Path (Get-Location) 'data')

# Download from ModelScope (SDK first, HTTPS fallback), skipping complete files
python scripts\download_models.py

# Verify locally without network access
python scripts\download_models.py --check
python scripts\download_models.py --target "<model-dir>" --check

# Optional: force a fresh download or use the Hugging Face repository
python scripts\download_models.py --force
python scripts\download_models.py --source huggingface --revision main
```

Exit code is 0 when all required files exist and pass minimum-size checks, and 1 otherwise. The `--check` command prints JSON with `ok`, `target`, `total_bytes`, `files`, `missing`, and `undersized`.

The downloader provides presence and minimum-size checks and a `.part` resume path for HTTPS downloads. It does not store or verify a cryptographic SHA256 digest; if you need integrity verification in a regulated environment, add your own checksum step against the model repository artifacts.

## Offline loading

The worker loads the model directly from `model_dir` with `funasr.AutoModel(model=model_dir, trust_remote_code=True, device=device, disable_update=True, disable_dashboard=True, disable_pbar=True)`. No remote model lookup is performed during transcription. The service checks that all five required files exist and are non-empty before spawning the worker; if any are missing, it returns `MODEL_INCOMPLETE` or `MODEL_MISSING` rather than trying to download at runtime.

Environment variables that affect loading:

- `ASR_LAB_ROOT` selects the data root used by `${ASR_LAB_ROOT}` placeholders in `config/service.json`.
- `ASR_DEVICE` overrides the configured `device` (`auto`, `cpu`, or `cuda`).
- `DISABLE_UPDATE_CHECK` is set to `1` inside the worker to suppress FunASR update prompts.

## Verified model check

`python scripts/download_models.py --check` reported:

- `ok: true`
- `total_bytes: 937033832`
- `model.pt`: 936,291,369 bytes, `ok: true`
- `config.yaml`: 1,855 bytes, `ok: true`
- `am.mvn`: 11,203 bytes, `ok: true`
- `tokens.json`: 352,064 bytes, `ok: true`
- `chn_jpn_yue_eng_ko_spectok.bpe.model`: 377,341 bytes, `ok: true`
- `missing: []`, `undersized: []`

## Prior evaluation context

Before this standalone project was packaged, SenseVoiceSmall was evaluated in the workspace on FLEURS 100 Chinese and 100 English clips (2250.5 seconds total). That run reported Chinese CER 8.53%, English WER 10.79%, and average CPU RTF 0.0444 across 200 clips. The standalone project checks in `source-data/demo/` are separate end-to-end checks of the service, Pascal client, WebUI, and file-batch demos on this repository.

## License and redistribution

- The model card for `FunAudioLLM/SenseVoiceSmall` declares the Apache License 2.0. A copy is provided in `LICENSES/SenseVoiceSmall-Apache-2.0.txt`.
- FunASR runtime code is MIT-licensed; see `LICENSES/FunASR-MIT.txt`.
- The ModelScope mirror `PassByYou888/SenseVoiceSmall` is provided only as a download mirror. Review upstream licensing and usage terms before commercial redistribution.
- Do not commit model weights to Gitee or GitHub. Users download them directly from ModelScope or Hugging Face with `scripts/download_models.py`.