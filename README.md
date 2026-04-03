# OCI Image Generation Demo

[中文](#中文) | [English](#english)

---

## 中文

一个面向演示、PoC 和内部培训的 OCI 图像生成应用。  
项目基于 Streamlit 构建，聚焦“从配置到生成再到留痕”的完整闭环，帮助团队快速展示 OCI Generative AI 的能力。

### Screenshot

![OCI Image Generation Demo](docs/ScreenShot.png)

### Why this repo

- 快速可用：首次运行即可通过引导页完成关键配置。
- 演示友好：输入提示词后可直接生成并预览图片，适合现场演示。
- 可追溯：每次生成都会保存图片和请求元数据，便于复盘。
- 易维护：UI 与业务逻辑分层，便于后续扩展和重构。

### Features

- 初始化向导（`ENDPOINT_ID` + `OCI_GENAI_API_KEY`）
- 侧边栏配置管理（运行中可更新并保存）
- 提示词输入与示例提示词快速填充
- 预设尺寸 + 自定义尺寸（含比例提示）
- 生成结果实时预览与 PNG 下载
- 本地历史记录浏览与“加载预览”

### Tech Stack

- Python 3.10+
- [Streamlit](https://streamlit.io/)
- [OpenAI Python SDK](https://github.com/openai/openai-python)（用于调用 OCI OpenAI-compatible Images API）

### Project Structure

```text
.
├── app.py                      # Streamlit 入口，负责页面编排与交互
├── config.json                 # 本地配置文件（首次可自动引导填写）
├── src
│   ├── ai_image_service.py     # 图像生成服务封装
│   ├── code.py                 # 配置与历史落盘逻辑
│   ├── static_values.py        # 常量（示例提示词、尺寸等）
│   └── output/                 # 历史生成记录（按时间戳目录）
└── docs
    └── ScreenShot.png
```

### Quick Start

1. Clone repository

```bash
git clone <your-repo-url>
cd oci_image_generation_demo
```

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Run app

```bash
streamlit run app.py
```

4. Open browser

默认会打开本地地址：`http://localhost:8501`

### Configuration

应用读取根目录的 `config.json`，必填项如下：

- `BASE_URL`
- `OCI_GENAI_API_KEY`
- `ENDPOINT_ID`

示例：

```json
{
  "BASE_URL": "https://inference.generativeai.us-chicago-1.oci.oraclecloud.com/openai/v1/images/generations",
  "OCI_GENAI_API_KEY": "sk-xxxxxxxx",
  "ENDPOINT_ID": "ocid1.generativeaiendpoint..."
}
```

当 `config.json` 缺失或字段不完整时，应用会自动进入初始化向导。

### Output & History

每次成功生成后会创建目录：`src/output/<timestamp>/`

- `output.png`：生成图片
- `request.json`：请求参数与状态信息

时间戳格式：`YYYYMMDD_HHMMSS`；同秒冲突时自动追加递增后缀。

### Troubleshooting

- 提示“配置不完整”：检查 `config.json` 三个必填字段是否为空。
- 提示“未返回可用图片数据”：检查 Endpoint 状态与 API Key 权限。
- 自定义尺寸失败：可能是服务端对尺寸参数有限制，建议先用预设尺寸验证链路。

### License

本项目采用 [MIT License](LICENSE)。

---

## English

An OCI image generation demo app designed for live demos, PoCs, and internal enablement.  
Built with Streamlit, this project focuses on a complete flow from configuration to generation and history tracking, making OCI Generative AI capabilities easy to showcase.

### Screenshot

![OCI Image Generation Demo](docs/ScreenShot.png)

### Why this repo

- Fast onboarding: first-time users can complete setup with a built-in guided flow.
- Demo-friendly: generate and preview images instantly from prompts.
- Traceable outputs: each generation stores both image artifacts and request metadata.
- Maintainable architecture: UI orchestration and service logic are cleanly separated.

### Features

- Guided setup (`ENDPOINT_ID` + `OCI_GENAI_API_KEY`)
- Sidebar configuration management (editable at runtime)
- Prompt input with quick-fill sample prompts
- Preset sizes + custom sizes (with ratio hint)
- Real-time preview and PNG download
- Local history viewer with one-click reload to preview

### Tech Stack

- Python 3.10+
- [Streamlit](https://streamlit.io/)
- [OpenAI Python SDK](https://github.com/openai/openai-python) (used for OCI OpenAI-compatible Images API calls)

### Project Structure

```text
.
├── app.py                      # Streamlit entry point and UI orchestration
├── config.json                 # Local config file (auto-guided if missing/incomplete)
├── src
│   ├── ai_image_service.py     # Image generation service wrapper
│   ├── code.py                 # Config handling and output persistence
│   ├── static_values.py        # Constants (sample prompts, size presets, etc.)
│   └── output/                 # Generation history folders (timestamp-based)
└── docs
    └── ScreenShot.png
```

### Quick Start

1. Clone repository

```bash
git clone <your-repo-url>
cd oci_image_generation_demo
```

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Run app

```bash
streamlit run app.py
```

4. Open browser

By default, the app is available at: `http://localhost:8501`

### Configuration

The app reads `config.json` at the repository root. Required fields:

- `BASE_URL`
- `OCI_GENAI_API_KEY`
- `ENDPOINT_ID`

Example:

```json
{
  "BASE_URL": "https://inference.generativeai.us-chicago-1.oci.oraclecloud.com/openai/v1/images/generations",
  "OCI_GENAI_API_KEY": "sk-xxxxxxxx",
  "ENDPOINT_ID": "ocid1.generativeaiendpoint..."
}
```

If `config.json` is missing or incomplete, the app automatically enters setup wizard mode.

### Output & History

Each successful generation creates a folder under: `src/output/<timestamp>/`

- `output.png`: generated image file
- `request.json`: request payload and metadata

Timestamp format: `YYYYMMDD_HHMMSS`; if collisions occur in the same second, an incremental suffix is appended automatically.

### Troubleshooting

- "Incomplete configuration": verify all three required keys in `config.json`.
- "No valid image data returned": verify endpoint status and API key permissions.
- Custom size errors: the backend service may restrict specific width/height combinations; validate with preset sizes first.

### License

This project is licensed under the [MIT License](LICENSE).
