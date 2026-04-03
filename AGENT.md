# AGENT.md

本文件面向后续维护者，说明当前实现的技术结构、关键约束和推荐改进路径。

## 1) 项目定位（技术角度）

- 这是一个 Streamlit 单页应用，目标是快速演示 OCI Generative AI 图像生成能力。
- 代码已按“界面层 / 业务逻辑层”拆分，避免 UI 与调用逻辑耦合。
- 数据持久化采用文件系统，不依赖数据库，便于本地演示和迁移。

## 2) 代码结构与职责

- `app.py`
  - Streamlit 入口与页面编排。
  - 负责会话状态、引导流程、交互事件、布局渲染。
  - 只调用 `src/` 暴露的函数，不直接写 API 调用细节。
- `src/ai_image_service.py`
  - 专门负责 OCI 图像生成请求（OpenAI compatible images API）。
  - 对外主接口：`generate_image(prompt: str, size: str, config: dict[str, str]) -> bytes`。
- `src/code.py`
  - 配置与文件持久化逻辑。
  - 对外接口：
    - `load_config()`
    - `validate_config(config)`
    - `save_config(config)`
    - `save_generation_result(image_bytes, request_payload)`
    - `list_history()`
    - `get_config_load_issues()`

## 3) 关键数据契约

- `config.json`（项目根目录）
  - 必填字段：`BASE_URL`、`OCI_GENAI_API_KEY`、`ENDPOINT_ID`
  - 缺字段或空值时进入初始化向导。
- 生成结果目录：`src/output/<timestamp>/`
  - `output.png`: 图片二进制
  - `request.json`: 请求与元数据记录（至少包含 `timestamp/prompt/size/endpoint_id/base_url/output_file/status`）
- 时间戳格式：`YYYYMMDD_HHMMSS`，同秒冲突自动追加 `_001` 递增后缀。

## 4) 运行与开发

- 安装依赖：
  - `pip install -r requirements.txt`
- 启动应用：
  - `streamlit run app.py`
- 推荐开发检查：
  - `python -m py_compile app.py src\\code.py src\\ai_image_service.py`

## 5) 页面与交互流程（当前实现）

- 启动后先校验配置完整性：
  - 不完整：显示两步向导（端点 + API Key）
  - 完整：进入主页面
- 主页面布局：
  - 上半区：左侧提示词输入、右侧结果预览
  - 下半区：历史记录（逐行卡片）
- 示例提示词为可点击标签；尺寸支持预设和自定义。

## 6) 已知约束与风险点

- 自定义尺寸依赖模型能力，OCI 端可能拒绝部分尺寸组合（属于服务端约束）。
- 当前没有请求重试与限流控制，网络波动时会直接报错到 UI。
- 历史记录完全基于本地文件夹扫描，记录数量很大时渲染性能会下降。
- `requirements.txt` 中 `python-dotenv` 目前未在主流程使用，可按后续策略决定是否移除。

## 7) 推荐后续改进（优先级）

1. 增加服务层错误分类（鉴权失败、参数非法、网络异常）并映射为更清晰的用户提示。  
2. 为 `src/code.py` 和 `src/ai_image_service.py` 增加单元测试，先覆盖配置校验、落盘、历史解析。  
3. 历史记录增加分页或懒加载，避免大量记录时页面卡顿。  
4. 将可配置项（如预设尺寸、示例提示词）外置为 JSON，降低代码改动频率。  
5. 增加“删除单条历史/清空历史”管理能力（注意操作确认和误删保护）。  

## 8) 维护约定建议

- 新功能优先放在 `src/`，`app.py` 保持“只做编排，不做重逻辑”。
- 所有文件读写统一 UTF-8。
- 变更 `config.json` 契约时，必须同步修改：
  - `src/code.py` 的 `REQUIRED_CONFIG_KEYS/DEFAULT_CONFIG`
  - 初始化向导输入项
  - README/AGENT 文档说明
