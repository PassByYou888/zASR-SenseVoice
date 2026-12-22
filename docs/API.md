# API Reference

zASR-SenseVoice exposes one LingoFuse App named `ASR` on endpoint `ipc:asr`, eight `asr.*` call APIs, an HTTP Bridge for the Python demos, and a small WebUI proxy API.

## LingoFuse protocol

Client calls carry UTF-8 JSON through LingoFuse string bytes (the Python binding uses `call_json`-style helpers; the Pascal client uses `ASR.Client.pas`). The service accepts either an enveloped request or bare parameters:

```json
{"v": 1, "seq": 7, "data": {"audio_path": "samples/en.mp3", "language": "auto"}}
```

Success envelope:

```json
{
  "ok": true,
  "v": 1,
  "api": "asr.transcribe",
  "data": {},
  "meta": {"elapsed_ms": 12.3, "uid": "", "ts": 1797949880, "api": "asr.transcribe"}
}
```

Error envelope:

```json
{
  "ok": false,
  "v": 1,
  "api": "asr.transcribe",
  "error": {"code": "AUDIO_NOT_FOUND", "message": "audio file does not exist: missing.wav"},
  "meta": {"elapsed_ms": 0.5, "uid": "", "ts": 1797949880, "api": "asr.transcribe"}
}
```

Protocol version is `1`. Parameters not wrapped in `data` are accepted for convenience; `v` and `seq` are stripped from bare requests.

## Service APIs

### `asr.info`

No parameters. Returns service identity and counters:

- `service`: `zASR-SenseVoice`
- `version`: package version (`1.0.0`)
- `protocol`: `1`
- `app`: `ASR`
- `default_model`: `sensevoice-small`
- `models_total`, `models_ready`
- `uptime_s`, `transcribe_count`, `fail_count`
- `out_dir`, `python`
- `clients`: number of tracked callers (when caller tracking is available)
- `endpoint`: bound endpoint

### `asr.health`

No parameters. Returns the `asr.info` fields plus `models`, a map of model id to status object, `callers`, `endpoint`, and `liveness_probe`.

### `asr.list_models`

No parameters. Returns `{"models": [status objects], "default": "sensevoice-small"}`. Each status object contains `id`, `title`, `upstream`, `runtime`, `license`, `languages`, `device`, `enabled`, `python_ok`, `model_ok`, `running`, `status`, and `notes`. Possible status values are `ready`, `stopped`, `disabled`, `python_missing`, and `model_incomplete`.

### `asr.list_languages`

Optional parameter: `model` (id or alias, default `sensevoice-small`). Returns `{"model": "sensevoice-small", "languages": ["auto", "zh", "en", "yue", "ja", "ko", "nospeech"], "default": "auto"}`.

### `asr.transcribe`

Request parameters:

- `audio_path` (required, or alias `input`): local path to an audio file on the service machine.
- `model` (optional, or alias `engine`): `sensevoice-small` or an alias (`sensevoice`, `sensevoicesmall`, `sensevoice-small`, `funasr`, or `auto`).
- `language` (optional, default `auto`): `auto`, `zh`, `en`, `yue`, `ja`, `ko`, or `nospeech`.
- `use_itn` (optional, default `true`): enable inverse text normalization.

The service validates file existence, non-zero size, maximum size (256 MB), extension, language, and model availability before starting the worker. The worker starts lazily on first use and stays resident between calls.

Response `data`:

- `text`: normalized transcript with SenseVoice tags stripped.
- `raw_text`: raw model output including `<|en|>`, `<|NEUTRAL|>`, `<|Speech|>`, `<|withitn|>`-style tags.
- `language`: detected language (for example `en`); empty if unknown.
- `requested_language`: language hint sent by the caller.
- `emotion`: detected emotion tag such as `neutral`, `happy`, or `sad`; may be empty when the model emits `EMO_UNKNOWN`.
- `event`: audio event tag such as `speech`, `bgm`, `applause`, or `laughter`.
- `itn`: effective inverse-text-normalization state.
- `tags`: list of parsed tag tokens.
- `duration_s`: audio duration in seconds.
- `sample_rate`, `channels`: decoded audio metadata.
- `elapsed_s`: inference duration in seconds.
- `rtf`: real-time factor (`elapsed_s / duration_s`).
- `device`: `cpu` or `cuda`.
- `audio_path`, `audio_bytes`, `audio_format`: input file details as resolved on the service machine.
- `model`, `model_id`: canonical model id.
- `requested_itn`: boolean request value.
- `wall_ms`: total service-side call time in milliseconds, including worker IPC.

### `asr.ping`

Optional parameter: `note`. Returns `{"pong": true, "uptime_s": ..., "note": ...}`.

### `asr.bye`

Optional parameter: `reason`. Removes the calling client from the tracked caller list and returns `bye`, `removed`, and `callers_left`. It does not stop the service.

### `asr.shutdown`

Optional parameter: `reason`. Schedules service shutdown after a short delay and returns `{"accepted": true}`. The service stops its worker and exits. Use this only for administrative shutdown; the Pascal demo starts and stops its own private service process.

## Error codes

The service returns these stable codes in `error.code`:

- `BAD_REQUEST` — malformed JSON or parameter type.
- `UNKNOWN_API` — unrecognized LingoFuse API name.
- `UNKNOWN_MODEL` — model id/alias is not registered.
- `MODEL_DISABLED` — model is disabled in `service.json`.
- `MODEL_NOT_READY` — worker interpreter or startup failed.
- `MODEL_MISSING` — configured model directory does not exist.
- `MODEL_INCOMPLETE` — one or more required model files are missing or empty.
- `MODEL_LOAD_FAILED` — model failed to load, including out-of-memory or CUDA errors.
- `AUDIO_REQUIRED` — `audio_path` is missing or blank.
- `AUDIO_NOT_FOUND` — path does not point to a file.
- `AUDIO_EMPTY` — file size is zero.
- `AUDIO_TOO_LARGE` — file exceeds `max_audio_bytes`.
- `AUDIO_UNSUPPORTED` — extension is not in the allowed audio extension list.
- `LANGUAGE_UNSUPPORTED` — language hint is not in the supported list.
- `INFERENCE_FAILED` — worker raised an error during transcription.
- `INTERNAL` — unexpected service error.

## HTTP Bridge

The HTTP Bridge (`vendor/lingofuse/bridge.py`) turns HTTP requests into LingoFuse calls. It requires Flask in the Python that runs it.

Start the bridge:

```powershell
python -X utf8 vendor\lingofuse\bridge.py --endpoint ipc:asr --app ASR --port 8082 --timeout 300000 --no-precheck
```

Route shape:

- `POST /ASR/<api>` with `Content-Type: application/json` and a JSON parameter object.
- Example: `POST http://127.0.0.1:8082/ASR/asr.transcribe` with body `{"audio_path":"samples/en.mp3","language":"auto","use_itn":true,"model":"sensevoice-small"}`.
- The bridge forwards the request to App `ASR` on `ipc:asr` and returns the service's JSON envelope. HTTP status reflects bridge transport behavior; always check the JSON `ok` field.
- `POST /ASR/asr.ping` is a lightweight health probe used by the WebUI health endpoint.

The bridge and the service must run on the same machine because `audio_path` is a local filesystem path; the WebUI upload handler saves browser uploads to `<out_dir>/uploads/` and passes that absolute local path to the bridge.

## WebUI proxy API

`demos/web/_1701_ZASR_SenseVoice_WebUI/serve_web_demo.py` serves the static page and proxies requests to the HTTP Bridge. It listens on `0.0.0.0:8092` by default so phones on the same LAN can connect.

### `GET /` and `GET /index.html`

Return the responsive single-page WebUI. No external CDN resources are required.

### `GET /api/health`

Calls `asr.ping` through the bridge (4-second timeout) and returns `ok`, `bridge`, `bridge_http`, `bridge_response`, and `out_dir`.

### `POST /api/sample`

JSON body:

- `name`: `en.mp3` or `zh.mp3` (letters must match the built-in files under `samples/`).
- `language` (optional): defaults to the sample language (`en` for `en.mp3`, `zh` for `zh.mp3`).
- `use_itn` (optional, default `true`).
- `model` (optional, default `sensevoice-small`).

Returns `{"ok": true, "data": { ...service transcript fields..., "audio_name": "en.mp3" }}` or an error envelope with HTTP 400/404/502.

### `POST /api/transcribe`

Raw audio bytes in the request body, with query parameters:

- `language` (optional, default `auto`)
- `use_itn` (optional, values `0`/`false`/`no`/`off` disable it; default enabled)
- `model` (optional, default `sensevoice-small`)
- Header `X-Filename` (optional, default `upload.wav`) supplies the original filename. The server sanitizes it, stores the upload under `<out_dir>/uploads/` with a timestamp prefix, and forwards the stored path to `asr.transcribe`.

Maximum upload size is 128 MB. Accepted extensions follow the service whitelist. Returns the same `{"ok": true, "data": {...}}` shape as `/api/sample`, including `audio_name` set to the stored filename.

Error shapes from the WebUI server use `{"ok": false, "error": {"code": "...", "message": "..."}}`. Transport failures produce `BRIDGE_UNREACHABLE`, `AUDIO_EMPTY`, `AUDIO_TOO_LARGE`, `UPLOAD_FAILED`, or `NOT_FOUND`; service errors are passed through with HTTP 502.

## File-batch demo API

`demos/file_batch/_1702_ZASR_SenseVoice_FileReader/transcribe_files.py` is a command-line HTTP client for the bridge. It sends one `POST /ASR/asr.transcribe` per file and writes:

- `batch_report.json`: summary counters plus one item per file with `file`, `path`, `ok`, transcript fields, `device`, `duration_s`, `elapsed_s`, `rtf`, `wall_ms`, and `audio_bytes`.
- `batch_report.md`: human-readable report with one section per file.

Options: `--input`, `--recursive`, `--extensions`, `--language`, `--no-itn`, `--model`, `--bridge`, `--out-dir`, `--timeout`. See `demos/file_batch/_1702_ZASR_SenseVoice_FileReader/README.md`.