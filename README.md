# zASR-SenseVoice

> **Z 系开源项目导航**：本项目属于 Z 系开源生态。项目入口 [zpascal.net/capability/asr-sensevoice.html](https://zpascal.net/capability/asr-sensevoice.html) · 能力与下载总览 [zpascal.net](https://zpascal.net/) · 桌面工作台 [Z-Studio](https://zpascal.net/zstudio.html) · 开源主页 [GitHub @PassByYou888](https://github.com/PassByYou888) · 问题反馈 [Issues](https://github.com/PassByYou888/zASR-SenseVoice/issues)

> 中文版：[README.md](README.md) | English version: [README_en.md](README_en.md)

**单后端独立语音识别（ASR）项目：SenseVoiceSmall（FunAudioLLM，PyTorch/FunASR，Apache-2.0）+ LingoFuse 服务 + Pascal 客户端与 CLI 演示 + 自适应 WebUI / 移动端网页演示 + 音频文件批量转写演示。**

zASR 系列把每个语音识别后端拆分为各自可下载、可运行、独立发布的开源仓库。本项目是该系列的第 1 个项目：`zASR-SenseVoice`。它只包含 SenseVoiceSmall 后端，从本地目录离线加载模型权重，也可以从专用 ModelScope 仓库 `PassByYou888/SenseVoiceSmall` 下载这些权重。它不依赖多引擎套件。命名约定严格：`zTTS-<backend>` 只用于语音合成项目，`zASR-<backend>` 只用于语音识别项目。

## 亮点

- **单模型 Python 服务**：`asr_lf_service.py` 暴露 LingoFuse App `ASR`（端点 `ipc:asr`），只注册 `sensevoice-small` 模型。模型加载与转写实现在 `src/zasr/workers/sensevoice.py`。
- **基于 FunASR 的 SenseVoiceSmall**：多语言语音识别，带自动语言检测、逆文本归一化（ITN）、情感标签与音频事件标签。默认 CPU 推理；PyTorch 检测到 GPU 时自动选择 CUDA，也可用 `ASR_DEVICE=cuda` 强制。
- **独立模型下载器**：`download_models.py` / `scripts/download_models.py` 校验 worker 所需的 5 个文件，并从 `PassByYou888/SenseVoiceSmall` 下载模型（优先 ModelScope SDK，回退标准库 HTTPS）。Hugging Face 的 `FunAudioLLM/SenseVoiceSmall` 可作备用源。
- **Pascal 客户端与 CLI 演示（1700）**：客户端单元在 `clients/pascal/`；`demos/pascal/_1700_ZASR_SenseVoice_CLI/zasr_demo_cli.lpr` 是单后端、10 项检查的自检，可在 Delphi 模式下用 FPC 3.2.2 编译，并已用 CPU 与 CUDA 两种 worker 测试。
- **自适应 WebUI / 移动端网页演示（1701）**：`demos/web/_1701_ZASR_SenseVoice_WebUI/` 让桌面与手机浏览器上传音频文件或运行内置样例，经 LingoFuse HTTP Bridge（`POST /ASR/asr.transcribe`）后显示转写文本、语言、情感、事件、耗时与 RTF。
- **音频文件批量转写演示（1702）**：`demos/file_batch/_1702_ZASR_SenseVoice_FileReader/transcribe_files.py` 转写单个文件或整个文件夹，写出 `batch_report.json` 与 `batch_report.md`。
- **PyTorch/FunASR 运行时单独安装**：worker 位于独立虚拟环境，使重量级机器学习依赖与标准库控制服务、Pascal 客户端保持隔离。
- **已在 Windows x64 验证**：FPC 3.2.2 构建成功；Pascal CLI 在 CPU 与 CUDA 上均报告 `10/10 PASS`；服务自检在 CPU 与 CUDA 上均通过；WebUI 与文件批量演示都能转写真实音频；模型校验报告 5/5 必需文件。

## CPU 和 GPU 都能跑吗？

- **CPU：可以，而且在看不到 CUDA GPU 时是默认选择。** 只装 CPU 版 PyTorch wheel 就够。CPU 自检、Pascal CLI、WebUI 与文件批量演示都在 CPU 上运行过。对于 7.18 秒英文样例，Pascal CLI 报告 RTF 0.081，单次服务自检报告 RTF 0.0962。
- **GPU：可以，且已验证。** 安装 CUDA 版 PyTorch 并在 `config/service.json` 中设 `"device": "cuda"`，或传 `ASR_DEVICE=cuda`。使用启用 CUDA 的 PyTorch 构建时，worker 会把同样的本地权重加载到 GPU 上。单次自检与 Pascal CLI 10 项自检均在 CUDA 上通过。
- **哪个更快？** 对于 7.18 秒的短片段，CPU RTF 0.081 略快于 CUDA RTF 0.104，因为 GPU 内核启动与显存传输开销占主导。较长片段、批量文件或更繁忙的负载下 GPU 更有价值；选择前请用有代表性的音频做基准测试。
- 安装步骤、依赖分组与故障排查见 [`docs/DEPENDENCIES.md`](docs/DEPENDENCIES.md)。

## Python 依赖

本项目使用三个相互独立的 Python 环境，请不要合并成一个环境。

1. **控制服务与工具**（`asr_lf_service.py`、`src/zasr/`、`serve_web_demo.py`、`transcribe_files.py`）：Python 3.10+（控制进程用 Python 3.13 测试，worker 用 Python 3.12），标准库加随仓的 `vendor/lingofuse` Python 绑定。常驻服务、WebUI 代理与文件批量客户端都不需要第三方包。
2. **SenseVoiceSmall 推理 worker**（`src/zasr/workers/sensevoice.py`）：建议 Python 3.12。安装 `requirements/model.txt`：`funasr>=1.2.0`、`torch>=2.2.0`、`torchaudio>=2.2.0`、`soundfile>=0.12.1`、`huggingface_hub>=0.23.0`、`modelscope>=1.20.0`、`requests>=2.31.0`。已用 FunASR 1.4.30 与 PyTorch 2.16.0（CPU wheel）验证；CUDA 用 PyTorch 2.10.0+cu126 验证。
3. **LingoFuse HTTP Bridge 与可选下载辅助**：把 `requirements/service.txt` 安装到控制进程的 Python，它为 `vendor/lingofuse/bridge.py` 提供 `flask>=3.0`，并为可选的 SDK 下载路径提供 `requests` / `modelscope`。WebUI 代理、文件批量演示与 Pascal 演示只用标准库加随仓运行时。

CPU 与 GPU worker 的安装命令：

```powershell
# CPU worker（建议先跑这个）
& "<worker-python>" -m venv "<data-root>\envs\sensevoice"
& "<data-root>\envs\sensevoice\Scripts\python.exe" -m pip install --index-url https://download.pytorch.org/whl/cpu torch torchaudio
& "<data-root>\envs\sensevoice\Scripts\python.exe" -m pip install -r requirements\model.txt

# GPU worker：改为安装适配你 CUDA 驱动的默认 PyTorch wheel
& "<data-root>\envs\sensevoice\Scripts\python.exe" -m pip install torch torchaudio
& "<data-root>\envs\sensevoice\Scripts\python.exe" -m pip install -r requirements\model.txt
```

在 Linux 上虚拟环境使用 `bin/python` 而不是 `Scripts\python.exe`。当配置的 Windows 解释器路径不存在时，服务会自动回退到 `envs/sensevoice/bin/python`。

## 模型从哪里下载？

- 专用 ModelScope 仓库：https://www.modelscope.cn/models/PassByYou888/SenseVoiceSmall （上游 `FunAudioLLM/SenseVoiceSmall` 的镜像，为本项目收集）。
- 上游模型：`FunAudioLLM/SenseVoiceSmall`；上游代码：https://github.com/FunAudioLLM/SenseVoice ；运行时：FunASR https://github.com/modelscope/FunASR 。
- 模型许可：Apache-2.0（如模型卡所声明）。
- 必需文件，默认存放在 `<data-root>/models/SenseVoiceSmall/`：`model.pt`（936,291,369 字节）、`config.yaml`、`am.mvn`、`tokens.json` 与 `chn_jpn_yue_eng_ko_spectok.bpe.model`。必需总计 937,033,832 字节。可选文件 `configuration.json` 与 `README.md` 缺失时会一并下载。
- 下载与校验：

```powershell
$env:ASR_LAB_ROOT = (Join-Path (Get-Location) 'data')
python scripts\download_models.py                  # 先 ModelScope SDK，再回退 HTTPS
python scripts\download_models.py --check          # 仅校验本地文件，不下载
python scripts\download_models.py --target "<model-dir>" --check
python scripts\download_models.py --source huggingface
```

预期校验结果：`ok: true`，5 个必需文件均为 `ok: true`，且 `model.pt` 至少 900,000,000 字节。下载器只校验文件存在与最小大小，不校验密码学哈希。模型权重绝不提交到 Git。详情见 [`docs/MODELS.md`](docs/MODELS.md)。

## 快速开始（Windows x64）

### 1. 准备数据根目录

服务用 `ASR_LAB_ROOT` 作为数据根目录，存放模型、worker 虚拟环境与输出文件。未设置时默认为 `<仓库>/data`。下面的示例使用仓库内的 `data` 文件夹：

```powershell
cd <repository>
$env:ASR_LAB_ROOT = (Join-Path (Get-Location) 'data')
```

### 2. 下载并校验模型

```powershell
python scripts\download_models.py
python scripts\download_models.py --check
```

如果已有数据根目录里已有模型，把 `ASR_LAB_ROOT` 指向该根目录并运行 `--check`。

### 3. 准备 worker 的 Python 环境

创建 `<data-root>\envs\sensevoice` 并按“Python 依赖”一节安装 worker 依赖。`config\service.json` 中模型 worker 的 `python` 默认为 `${ASR_LAB_ROOT}\envs\sensevoice\Scripts\python.exe`，`model_dir` 默认为 `${ASR_LAB_ROOT}\models\SenseVoiceSmall`；路径不同时请修改。

### 4. 启动服务并运行自检

控制进程只需要 Python 标准库：

```powershell
python -X utf8 asr_lf_service.py --info
python -X utf8 asr_lf_service.py --models
python -X utf8 asr_lf_service.py --selftest --audio samples\en.mp3 --language auto
# 为自检 / worker 强制 CPU 或 CUDA：
$env:ASR_DEVICE = 'cpu'     # 或 'cuda'
# 常驻服务：注册 LingoFuse App ASR / 端点 ipc:asr
python -X utf8 asr_lf_service.py --endpoint ipc:asr
# 或使用辅助脚本
powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -Foreground
powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -Stop
```

自检成功会打印 JSON，包含 `"ok": true`、转写文本、检测到的语言、情感、事件、`duration_s`、`elapsed_s`、`rtf` 与 `device`。

### 5. 启动 LingoFuse HTTP Bridge（WebUI 与文件批量演示需要）

```powershell
python -m pip install -r requirements\service.txt
python -X utf8 vendor\lingofuse\bridge.py --endpoint ipc:asr --app ASR --port 8082 --timeout 300000 --no-precheck
```

Bridge 会把 HTTP 的 `POST /ASR/asr.transcribe` 转换为对 App `ASR`（`ipc:asr`）的 LingoFuse Call。

### 6. 一条命令启动 WebUI / 移动端网页演示（服务 + Bridge + Web 服务器）

```powershell
$env:ASR_LAB_ROOT = '<data-root>'
$env:ASR_SERVICE_PYTHON = '<Python>\python.exe'
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_SenseVoice_WebUI\start_web_demo.ps1
```

- 在电脑上打开 `http://127.0.0.1:8092/`；手机连同一个 Wi-Fi 后，打开脚本打印的 `http://<PC-LAN-IP>:8092/` 地址。
- 停止：在同一条命令后加 `-Stop`。
- 默认端口为 Bridge `8082`、WebUI `8092`；可用 `-BridgePort` 或 `-WebPort` 修改。见 [`demos/web/_1701_ZASR_SenseVoice_WebUI/README.md`](demos/web/_1701_ZASR_SenseVoice_WebUI/README.md)。

### 7. 运行音频文件批量演示

```powershell
$env:ASR_LAB_ROOT = '<data-root>'
python -X utf8 demos\file_batch\_1702_ZASR_SenseVoice_FileReader\transcribe_files.py `
  --input samples --language auto --out-dir "<data-root>\out\file_demo_1702"
```

命令会为每个文件打印一行状态，并在输出目录写出 `batch_report.json` 与 `batch_report.md`。用 `--recursive` 处理子文件夹，用 `--no-itn` 关闭归一化，用 `--bridge http://127.0.0.1:8082` 指向其他 bridge。见 [`demos/file_batch/_1702_ZASR_SenseVoice_FileReader/README.md`](demos/file_batch/_1702_ZASR_SenseVoice_FileReader/README.md)。

### 8. 准备 LingoFuse 运行时并构建 Pascal 演示

Pascal 演示需要 4 个 LingoFuse 原生 DLL（`LingoFuse64.dll`、`z_ipc_64.dll`、`mimalloc64.dll`、`mimalloc-redirect.dll`），它们不随 Git 仓库分发：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\fetch_runtime.ps1 -Source "<LingoFuse-root>\Binary"
powershell -ExecutionPolicy Bypass -File scripts\build_pascal_demo.ps1
```

> Pascal Make：`.lpi` 工程由 `demos\pascal\pmmake.pms` 生成/校正；用 `pmmake demos\pascal\pmmake.pms --build --mode=Release` 构建（Z 核心单元须位于全局 FPC 路径上）。

构建需要 FPC 3.2.2 或更新版本（`<Lazarus>\fpc\3.2.2\bin\x86_64-win64\fpc.exe`）、Z 核心 Pascal 单元（`Z.Core.pas` 及相关单元）与 LingoFuse Pascal 绑定（`lingofuse_import.pas` 及相关单元）。请设置 `Z_CORE_DIR` 与 `LINGOFUSE_PASCAL_DIR`，或传 `-ZCoreDir` / `-LingoFusePascalDir`。完整构建说明见 [`docs/BUILD_AND_RUN.md`](docs/BUILD_AND_RUN.md)。

### 9. 运行 Pascal 演示

```powershell
$env:ASR_LAB_ROOT = '<data-root>'
$env:ASR_SERVICE_PYTHON = '<Python>\python.exe'   # 可选：覆盖自动发现控制 Python 的过程
.\demos\pascal\Binary\_1700_ZASR_SenseVoice_CLI.exe --auto
.\demos\pascal\Binary\_1700_ZASR_SenseVoice_CLI.exe --transcribe --audio=samples\en.mp3 --language=en
```

`--auto` 会启动模型服务、执行 10 项检查并停止服务。结果写入 `demos\pascal\Binary\_1700_ZASR_SenseVoice_CLI_result.json` 与 `_run.log`。预期结果：`RESULT: 10/10 PASS`（退出码 0）。其他选项有 `--model=`、`--language=`、`--no-itn`、`--endpoint=` 与 `--keep-service`。CUDA 运行请在启动演示前设置 `$env:ASR_DEVICE = 'cuda'`。

省略 `ASR_SERVICE_PYTHON` 时，`TASRServiceManager` 会探测项目虚拟环境与 `PATH` 上的每个 `python.exe`，然后选择第一个能 `import lingofuse` 的解释器。模型 worker 的虚拟环境可以保持隔离，不必安装 `lingofuse`。

## 快速开始（Linux / macOS）

Python 服务、worker、下载器、WebUI 代理与文件批量演示使用可移植的 Python 代码，并附带 shell 辅助脚本：

```bash
export ASR_LAB_ROOT="$HOME/asr-lab"
python3 scripts/download_models.py
# 先在 $ASR_LAB_ROOT/envs/sensevoice 创建 worker 虚拟环境，
# 再把 liblingofuse.so（及其依赖）复制到 deploy/。
bash scripts/run_selftest.sh --audio samples/en.mp3 --language auto
bash scripts/start_service.sh                 # 加 --foreground 可保持附着
bash demos/web/_1701_ZASR_SenseVoice_WebUI/start_web_demo.sh
bash demos/web/_1701_ZASR_SenseVoice_WebUI/start_web_demo.sh --stop
```

本次发布未验证 Linux 与 macOS 的运行时行为；确切测试范围见 [`PLATFORM_COMPATIBILITY.md`](PLATFORM_COMPATIBILITY.md)。

## 架构

```mermaid
flowchart LR
  P["Pascal CLI 1700"] -->|"LingoFuse ipc:asr (App ASR)"| S["asr_lf_service.py (Python 控制进程)"]
  W["WebUI 1701 (桌面 / 手机浏览器)"] --> H["serve_web_demo.py :8092"]
  F["文件批量 1702 (transcribe_files.py)"] -->|"POST /ASR/asr.transcribe"| B["LingoFuse HTTP Bridge :8082 (vendor/lingofuse/bridge.py)"]
  H -->|"POST /ASR/asr.transcribe"| B
  B --> S
  S --> C["worker sensevoice.py (sensevoice 虚拟环境 + FunASR + PyTorch，默认 CPU / 可选 CUDA)"]
  C --> E["models/SenseVoiceSmall (model.pt, config.yaml, am.mvn, tokens.json, BPE 词表)"]
  C --> O["UTF-8 JSON 转写结果、语言、情感、事件、耗时、RTF"]
```

## 仓库结构

- `asr_lf_service.py`：服务入口（`--info`、`--models`、`--selftest --audio`、常驻服务）。
- `src/zasr/`：服务配置、协议、worker 管理、LingoFuse 传输，以及唯一的 worker `workers/sensevoice.py`。
- `config/service.json`：单一 `sensevoice-small` 模型的服务配置（`device` 默认 `auto`；需要时可显式设为 `cuda` 或 `cpu`）。
- `download_models.py`、`scripts/download_models.py`：模型下载器与校验器。
- `requirements/model.txt`：worker 依赖。`requirements/service.txt`：HTTP Bridge 与可选下载辅助。
- `vendor/lingofuse/`：随仓的 LingoFuse Python 绑定与 HTTP Bridge（MIT；供服务与 WebUI 调用原生库）。
- `clients/pascal/`：Pascal 客户端单元（`ASR.Types.pas`、`ASR.Json.pas`、`ASR.Protocol.pas`、`ASR.Client.pas`、`ASR.Service.Manager.pas` 及 LingoFuse 绑定）。
- `demos/pascal/_1700_ZASR_SenseVoice_CLI/`：Pascal CLI 演示源码；构建产物输出到 `demos/pascal/Binary/`（可执行文件与原生库被 Git 忽略）。
- `demos/web/_1701_ZASR_SenseVoice_WebUI/`：自适应 WebUI / 移动端网页演示（`index.html`、`serve_web_demo.py`、Windows 与 Unix 启动脚本）。
- `demos/file_batch/_1702_ZASR_SenseVoice_FileReader/`：音频文件批量转写演示（`transcribe_files.py`）。
- `demos/screenshots/`：真实运行的 JPG 截图（嵌在本 README 末尾）。
- `samples/`：内置英文与中文音频样例。
- `source-data/demo/`：脱敏的真实运行证据（CLI 结果、CPU 与 CUDA 自检 JSON、WebUI 响应、批量报告）。
- `scripts/`：模型下载、运行时获取、服务启动、自检、Pascal 构建与 Unix shell 辅助脚本。
- `docs/`：依赖、模型、演示、构建/运行与 API 文档。
- `LICENSES/`、`THIRD_PARTY_NOTICES.md`、`LICENSE`：许可与第三方声明。

## 验证结果

- **CPU 上的 Pascal CLI**：`RESULT: 10/10 PASS`（退出码 0）。转写检查对 7.18 秒音频在 0.581 秒内返回预期英文句子（RTF 0.081，设备 `cpu`）。确切检查记录见 `source-data/demo/_1700_ZASR_SenseVoice_CLI_result_cpu.json` 与 `_1700_ZASR_SenseVoice_CLI_run_cpu.log`。
- **CUDA 上的 Pascal CLI**：`RESULT: 10/10 PASS`（退出码 0）。转写检查在 0.744 秒内返回同一句子（RTF 0.104，设备 `cuda`）。确切检查记录见 `source-data/demo/_1700_ZASR_SenseVoice_CLI_result_gpu_cuda.json`。
- **CPU 上的服务自检**：以 `ok=true` 通过；7.18 秒样例在 0.69 秒内转写完成（RTF 0.0962）。见 `source-data/demo/selftest_cpu_20261222.json`。
- **CUDA 上的服务自检**：以 `ok=true` 通过；单次进程在 2.144 秒内完成（RTF 0.2987）。单次运行包含进程启动、模型加载与首次 CUDA 内核初始化，因此不是稳态 GPU 吞吐对比。见 `source-data/demo/selftest_cuda_20261222.json`。
- **WebUI 演示**：`/api/health` 返回 `ok=true`；`/api/sample` 经 HTTP Bridge 与常驻服务在 0.544 秒内转写了 `en.mp3`（RTF 0.0758，设备 `cpu`）。见 `source-data/demo/webui_cpu_20261222.json` 以及下方的桌面/移动端截图。
- **文件批量演示**：3/3 英文音频文件成功；19.24 秒音频用 1.459 秒推理转写完成（每文件 0.511 秒、0.452 秒、0.496 秒）；总实际耗时 1.97 秒。见 `source-data/demo/batch_cpu_20261222.json` 与 `.md`。
- **模型校验**：`scripts/download_models.py --check` 校验全部 5 个必需文件，共 937,033,832 字节，其中 `model.pt` 为 936,291,369 字节。
- **该模型家族此前的 FLEURS 基准**：100 条中文与 100 条英文 FLEURS 片段（共 2250.5 秒）得到中文 CER 8.53%、英文 WER 10.79%，200 条片段的平均 CPU RTF 为 0.0444。这些数字来自本工作区更早的模型评估，作为背景提供；上面的项目结果是可复现的单项目检查。

## 模型与上游

- 模型：SenseVoiceSmall（`FunAudioLLM/SenseVoiceSmall`，Apache-2.0）。上游代码：https://github.com/FunAudioLLM/SenseVoice 。
- 运行时：FunASR（MIT），https://github.com/modelscope/FunASR 。
- 专用 ModelScope 仓库：https://www.modelscope.cn/models/PassByYou888/SenseVoiceSmall （本仓库的默认下载源；作为便捷镜像收集，不对第三方权重主张新版权）。
- 本仓库是 zASR 系列的第一个独立项目，包含服务、worker、模型清单与校验器、Pascal 客户端与 CLI 演示、WebUI 演示、文件批量演示与英文文档。Pascal 演示由作者现有的 Pascal 服务/演示模板改造为单后端自检；WebUI 与文件批量演示为本仓库新增。

## 已知范围

- 仅在 Windows x64 验证。包含 Linux/macOS shell 辅助脚本，但未做运行时验证。
- 只包含 SenseVoiceSmall（FunASR）后端；不包含其他 ASR 引擎。
- 最适合约 30 秒以内的短音频；很长的录音应由调用方先分段再转写。
- 没有原生桌面 GUI；仓库提供 Pascal CLI 演示、面向桌面/手机浏览器的自适应 WebUI 与音频文件批量演示。
- 模型权重与 LingoFuse 原生库不通过 Git 分发；`vendor/lingofuse` Python 代码以 MIT 随仓提供。
- 服务接受的输入音频扩展名为 `.wav`、`.mp3`、`.flac`、`.m4a`、`.ogg`、`.opus`、`.aac`、`.wma` 与 `.webm`；默认最大文件大小为服务 256 MB、WebUI 上传端点 128 MB。建议使用 16 kHz 单声道 WAV 输入以获得最佳效果。

## 文档

- [`docs/DEPENDENCIES.md`](docs/DEPENDENCIES.md)：依赖、CPU/GPU 支持、安装与故障排查。
- [`docs/MODELS.md`](docs/MODELS.md)：模型仓库、文件列表、下载、校验与许可。
- [`docs/DEMOS.md`](docs/DEMOS.md)：演示 1700、1701、1702 的架构、启动与验证。
- [`docs/BUILD_AND_RUN.md`](docs/BUILD_AND_RUN.md)：从零构建、启动服务与编译/运行 Pascal 演示。
- [`docs/API.md`](docs/API.md)：LingoFuse API、错误码以及 HTTP Bridge / WebUI 路由。
- [`PLATFORM_COMPATIBILITY.md`](PLATFORM_COMPATIBILITY.md)：已验证的平台与编译器范围。
- [`demos/pascal/LEDGER.md`](demos/pascal/LEDGER.md)：演示编号与归属台账。

## 许可

- 本仓库原创代码与文档：Apache-2.0，见 `LICENSE`。
- 第三方源码、模型权重与依赖许可：见 `THIRD_PARTY_NOTICES.md` 与 `LICENSES/`。

## 演示截图

### 1700 · Pascal CLI 自检（`10/10 PASS`）

![Pascal CLI 10/10 全部通过](demos/screenshots/1700_pascal_cli.jpg)

### 1701 · WebUI 桌面端 （LingoFuse HTTP Bridge 转发至 ipc:asr）

![WebUI 桌面端](demos/screenshots/1701_webui_desktop.jpg)

### 1701 · WebUI 窄屏 / 移动端布局

![WebUI 移动端](demos/screenshots/1701_webui_mobile.jpg)

### 1702 · 音频文件批量转写演示

![文件批量演示](demos/screenshots/1702_file_batch.jpg)

<!-- ZMODELS:START -->
## 可用大模型（ModelScope PassByYou888）

本项目的本地大模型由 [PassByYou888](https://www.modelscope.cn/organization/PassByYou888) 托管在 ModelScope，共 15 个适用模型；每个模型在本项目中的作用、原始发源地（上游）、许可与下载命令见 [MODELS.md](MODELS.md)，网站存档见 [zpascal.net/models.html](https://zpascal.net/models.html)。

适用模型：`campplus-3dspeaker-16k`、`frcrn-ans-cirm-16k`、`emotion2vec-plus-large`、`zipformer-audio-tagging`、`dolphin-cn-dialect-base`、`dolphin-small`、`tele-speech-asr1.0-base`、`seaco-paraformer-large`、`belle-whisper-large-v3-turbo-zh-ct2`、`glm-asr-nano-2512`、`dolphin-cn-dialect-small`、`chinese-wav2vec2-base`、`speech-eres2netv2-sv-zh-cn-16k`、`speech-campplus-speaker-diarization-common`、`tele-speech-asr1.0-large-kespeech`
<!-- ZMODELS:END -->
