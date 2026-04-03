from __future__ import annotations

import base64

from openai import OpenAI

from .code import validate_config


def generate_image(prompt: str, size: str, config: dict[str, str]) -> bytes:
    valid, missing = validate_config(config)
    if not valid:
        raise ValueError(f"配置不完整，缺少字段: {', '.join(missing)}")

    clean_prompt = prompt.strip()
    if not clean_prompt:
        raise ValueError("提示词不能为空。")

    base_url = str(config.get("BASE_URL", "")).strip()
    api_key = str(config.get("OCI_GENAI_API_KEY", "")).strip()
    endpoint_id = str(config.get("ENDPOINT_ID", "")).strip()

    client = OpenAI(
        base_url=base_url,
        api_key=api_key,
    )

    generation = client.images.generate(
        model=endpoint_id,
        prompt=clean_prompt,
        size=size,
        output_format="png",
        response_format="b64_json",
    )

    if not generation.data or not generation.data[0].b64_json:
        raise RuntimeError("OCI 未返回可用的图片数据。")

    return base64.b64decode(generation.data[0].b64_json)
