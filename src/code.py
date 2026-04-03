from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

REQUIRED_CONFIG_KEYS = ("BASE_URL", "OCI_GENAI_API_KEY", "ENDPOINT_ID")
DEFAULT_CONFIG = {
    "BASE_URL": "https://inference.generativeai.us-chicago-1.oci.oraclecloud.com/openai/v1/images/generations",
    "OCI_GENAI_API_KEY": "",
    "ENDPOINT_ID": "",
}

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / "config.json"
OUTPUT_DIR = PROJECT_ROOT / "src/output"


def _normalize_config(raw: dict[str, Any]) -> dict[str, str]:
    normalized = DEFAULT_CONFIG.copy()
    for key in REQUIRED_CONFIG_KEYS:
        value = raw.get(key, normalized[key])
        if value is None:
            normalized[key] = ""
        elif isinstance(value, str):
            normalized[key] = value.strip()
        else:
            normalized[key] = str(value).strip()
    return normalized


def get_config_load_issues() -> list[str]:
    issues: list[str] = []
    if not CONFIG_PATH.exists():
        issues.append("config.json 不存在，系统将使用默认模板并引导填写。")
        return issues

    try:
        raw = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        issues.append(f"config.json 不是合法 JSON（{exc.msg}）。")
        return issues

    if not isinstance(raw, dict):
        issues.append("config.json 顶层结构必须是 JSON 对象。")

    return issues


def load_config() -> dict[str, str]:
    if not CONFIG_PATH.exists():
        return DEFAULT_CONFIG.copy()

    try:
        raw = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return DEFAULT_CONFIG.copy()

    if not isinstance(raw, dict):
        return DEFAULT_CONFIG.copy()

    return _normalize_config(raw)


def validate_config(config: dict[str, str]) -> tuple[bool, list[str]]:
    normalized = _normalize_config(config)
    missing = [key for key in REQUIRED_CONFIG_KEYS if not normalized.get(key, "").strip()]
    return len(missing) == 0, missing


def save_config(config: dict[str, str]) -> None:
    normalized = _normalize_config(config)
    CONFIG_PATH.write_text(
        json.dumps(normalized, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def _new_output_folder() -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    candidate = OUTPUT_DIR / stamp
    if not candidate.exists():
        return candidate

    for index in range(1, 1000):
        with_suffix = OUTPUT_DIR / f"{stamp}_{index:03d}"
        if not with_suffix.exists():
            return with_suffix

    raise RuntimeError("输出目录创建失败：时间戳目录冲突过多。")


def save_generation_result(image_bytes: bytes, request_payload: dict[str, Any]) -> str:
    folder = _new_output_folder()
    folder.mkdir(parents=True, exist_ok=False)

    output_file = folder / "output.png"
    request_file = folder / "request.json"

    output_file.write_bytes(image_bytes)

    record = dict(request_payload)
    record.setdefault("timestamp", folder.name)
    record.setdefault("output_file", "output.png")
    record.setdefault("status", "success")

    request_file.write_text(
        json.dumps(record, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return str(folder)


def list_history() -> list[dict[str, Any]]:
    if not OUTPUT_DIR.exists():
        return []

    history: list[dict[str, Any]] = []
    folders = sorted(
        [path for path in OUTPUT_DIR.iterdir() if path.is_dir()],
        key=lambda path: path.name,
        reverse=True,
    )

    for folder in folders:
        request_file = folder / "request.json"
        output_file = folder / "output.png"

        request_data: dict[str, Any] = {}
        if request_file.exists():
            try:
                loaded = json.loads(request_file.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    request_data = loaded
            except json.JSONDecodeError:
                request_data = {}

        history.append(
            {
                "folder": str(folder),
                "timestamp": request_data.get("timestamp", folder.name),
                "request": request_data,
                "image_path": str(output_file),
                "has_image": output_file.exists(),
            }
        )

    return history
