from __future__ import annotations

from datetime import datetime
from math import gcd
from pathlib import Path
from typing import Any

import streamlit as st

from src.ai_image_service import generate_image
from src.code import (
    DEFAULT_CONFIG,
    get_config_load_issues,
    list_history,
    load_config,
    save_config,
    save_generation_result,
    validate_config,
)
from src.static_values import (
    DOC_IMPORTED_MODELS,
    DOC_API_KEYS,
    PRESET_SIZES,
    SAMPLE_PROMPTS,
)



def inject_styles() -> None:
    st.markdown(
        """
        <style>
          @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;500;700;900&display=swap');
          :root {
            --slate-150: #3C4545;
            --slate-100: #697778;
            --slate-50: #C2D4D4;
            --oracle-red: #C74634;
            --brand-yellow: #F1B13F;
            --neutral-30: #F1EFED;
            --pine-1: #1E3224;
            --pine-50: #33553C;
            --pine-100: #4C825C;
            --brand-yellow-1: #F0CC72;
          }
          html, body, [class*="css"] {
            font-family: "Noto Sans SC", "Microsoft YaHei", sans-serif;
          }
          .stApp {
            background:
              radial-gradient(900px 420px at 0% -10%, rgba(76, 130, 92, 0.15), transparent 60%),
              radial-gradient(900px 460px at 100% 0%, rgba(241, 177, 63, 0.14), transparent 58%),
              linear-gradient(180deg, #f8f7f6 0%, var(--neutral-30) 100%);
            color: var(--slate-150);
          }
          .hero-wrap {
            background:
              linear-gradient(135deg, rgba(30, 50, 36, 0.96) 0%, rgba(51, 85, 60, 0.92) 56%, rgba(76, 130, 92, 0.90) 100%);
            border: 1px solid rgba(194, 212, 212, 0.36);
            border-radius: 18px;
            padding: 22px 24px;
            color: #f7f3ef;
            box-shadow: 0 18px 38px rgba(30, 50, 36, 0.28);
            margin-bottom: 18px;
          }
          .hero-title {
            font-size: 1.85rem;
            font-weight: 900;
            margin-bottom: 0.4rem;
            letter-spacing: 0.3px;
          }
          .hero-sub {
            font-size: 1rem;
            opacity: 0.96;
            margin: 0;
          }
          .section-title {
            font-size: 1.15rem;
            font-weight: 800;
            color: var(--slate-150);
            margin-top: 4px;
            margin-bottom: 10px;
            padding-left: 10px;
            border-left: 4px solid var(--oracle-red);
          }

          div[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #f7f4f1 0%, #efebe7 100%);
            border-left: 1px solid rgba(194, 212, 212, 0.42);
          }
          div[data-testid="stSidebar"] * {
            color: var(--slate-150);
          }
          div[data-testid="stTextInput"] input,
          div[data-testid="stTextArea"] textarea,
          div[data-testid="stNumberInput"] input,
          div[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
          div[data-testid="stMultiSelect"] div[data-baseweb="select"] > div {
            background: rgba(255, 255, 255, 0.92);
            border: 1px solid rgba(105, 119, 120, 0.35);
            border-radius: 10px;
          }
          div[data-testid="stTextInput"] input:focus,
          div[data-testid="stTextArea"] textarea:focus,
          div[data-testid="stNumberInput"] input:focus {
            border-color: var(--pine-100);
            box-shadow: 0 0 0 1px rgba(76, 130, 92, 0.35);
          }
          div[data-testid="stRadio"] label,
          div[data-testid="stCaptionContainer"],
          .st-emotion-cache-16idsys p {
            color: var(--slate-100);
          }
          .stButton > button,
          .stDownloadButton > button {
            background: linear-gradient(135deg, var(--oracle-red) 0%, #b83f2e 100%);
            color: #fff8f3;
            border: 0;
            border-radius: 10px;
            font-weight: 700;
            transition: transform 0.16s ease, box-shadow 0.16s ease, filter 0.16s ease;
            box-shadow: 0 6px 14px rgba(199, 70, 52, 0.24);
          }
          .stButton > button:hover,
          .stDownloadButton > button:hover {
            transform: translateY(-1px);
            filter: brightness(1.03);
            box-shadow: 0 9px 18px rgba(199, 70, 52, 0.28);
          }
          .stButton > button[kind="secondary"] {
            background: linear-gradient(135deg, #4c825c 0%, #33553c 100%);
            box-shadow: 0 6px 14px rgba(30, 50, 36, 0.20);
          }
          div[data-testid="stAlertContainer"] {
            border-radius: 12px;
          }
          div[data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 14px;
            border: 1px solid rgba(194, 212, 212, 0.42);
            background: rgba(255, 255, 255, 0.85);
            box-shadow: 0 4px 16px rgba(60, 69, 69, 0.06);
          }
        </style>
        """,
        unsafe_allow_html=True,
    )


def init_state(config: dict[str, str]) -> None:
    if "wizard_step" not in st.session_state:
        st.session_state.wizard_step = 1
    if "wizard_endpoint_id" not in st.session_state:
        st.session_state.wizard_endpoint_id = config.get("ENDPOINT_ID", "")
    if "wizard_api_key" not in st.session_state:
        st.session_state.wizard_api_key = config.get("OCI_GENAI_API_KEY", "")
    if "prompt_input" not in st.session_state:
        st.session_state.prompt_input = ""
    if "last_result" not in st.session_state:
        st.session_state.last_result = None
    if "applied_suggestion" not in st.session_state:
        st.session_state.applied_suggestion = None
    if "size_mode" not in st.session_state:
        st.session_state.size_mode = "预设尺寸"
    if "custom_width" not in st.session_state:
        st.session_state.custom_width = 1024
    if "custom_height" not in st.session_state:
        st.session_state.custom_height = 1024


def render_hero() -> None:
    st.markdown(
        """
        <div class="hero-wrap">
          <div class="hero-title">OCI Generative AI 图像生成演示台</div>
          <p class="hero-sub">
            Corporate x OCI 品牌视觉：从提示词到成图，覆盖配置引导、实时生成、成果归档与历史回放。
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_config_sidebar(config: dict[str, str]) -> dict[str, str]:
    st.sidebar.markdown("### 配置管理")
    st.sidebar.caption("应用运行期间可随时更新配置，保存后立即生效。")

    endpoint_id = st.sidebar.text_input(
        "ENDPOINT_ID",
        value=config.get("ENDPOINT_ID", ""),
        help="OCI Generative AI Endpoint OCID",
    )
    api_key = st.sidebar.text_input(
        "OCI_GENAI_API_KEY",
        value=config.get("OCI_GENAI_API_KEY", ""),
        type="password",
        help="OCI 生成式 AI API Key",
    )
    base_url = st.sidebar.text_input(
        "BASE_URL",
        value=config.get("BASE_URL", DEFAULT_CONFIG["BASE_URL"]),
        help="OCI OpenAI-Compatible Images API Base URL",
    )

    updated = {
        "BASE_URL": base_url,
        "OCI_GENAI_API_KEY": api_key,
        "ENDPOINT_ID": endpoint_id,
    }

    if st.sidebar.button("保存配置", use_container_width=True):
        try:
            save_config(updated)
            valid, missing = validate_config(updated)
            if valid:
                st.sidebar.success("配置已保存并生效。")
            else:
                st.sidebar.warning(f"配置已保存，但仍缺少: {', '.join(missing)}")
        except Exception as exc:
            st.sidebar.error(f"保存失败: {exc}")

    st.sidebar.markdown("---")
    st.sidebar.markdown(
        f"- [导入模型与创建端点文档]({DOC_IMPORTED_MODELS})\n"
        f"- [生成 API Key 文档]({DOC_API_KEYS})"
    )

    return updated


def render_setup_wizard(config: dict[str, str], issues: list[str]) -> None:
    st.markdown("## 初始化向导")
    st.info("检测到配置尚未完成，请按步骤填写。完成后自动进入演示主页。")

    for issue in issues:
        st.warning(issue)

    step = int(st.session_state.wizard_step)
    st.progress(step / 2)
    st.caption(f"步骤 {step}/2")

    if step == 1:
        st.markdown("### Step 1: 导入模型并创建端点")
        st.markdown(
            "请先在 OCI 完成 imported model 与 endpoint 的准备，然后把 `ENDPOINT_ID` 填入下方。"
        )
        st.markdown(f"[官方文档：Imported Models & Endpoints]({DOC_IMPORTED_MODELS})")
        st.session_state.wizard_endpoint_id = st.text_input(
            "ENDPOINT_ID",
            value=st.session_state.wizard_endpoint_id,
            placeholder="ocid1.generativeaiendpoint...",
        )

        if st.button("下一步", type="primary"):
            if not st.session_state.wizard_endpoint_id.strip():
                st.error("请先填写 ENDPOINT_ID。")
            else:
                st.session_state.wizard_step = 2
                st.rerun()
        return

    st.markdown("### Step 2: 生成 OCI_GENAI_API_KEY")
    st.markdown("请在 OCI 中创建 API Key，并将密钥填写到下方。")
    st.markdown(f"[官方文档：Generate API Key]({DOC_API_KEYS})")
    st.session_state.wizard_api_key = st.text_input(
        "OCI_GENAI_API_KEY",
        value=st.session_state.wizard_api_key,
        type="password",
        placeholder="sk-xxxxxxxx",
    )

    back_col, save_col = st.columns([1, 1])
    with back_col:
        if st.button("上一步", use_container_width=True):
            st.session_state.wizard_step = 1
            st.rerun()
    with save_col:
        if st.button("完成并保存", type="primary", use_container_width=True):
            if not st.session_state.wizard_api_key.strip():
                st.error("请先填写 OCI_GENAI_API_KEY。")
                return

            merged = {
                "BASE_URL": config.get("BASE_URL", DEFAULT_CONFIG["BASE_URL"]).strip()
                or DEFAULT_CONFIG["BASE_URL"],
                "ENDPOINT_ID": st.session_state.wizard_endpoint_id.strip(),
                "OCI_GENAI_API_KEY": st.session_state.wizard_api_key.strip(),
            }
            save_config(merged)
            st.success("配置完成，正在进入演示主页。")
            st.rerun()


def render_prompt_panel() -> tuple[str, str]:

    st.caption("EXAMPLES")
    selected = None
    if hasattr(st, "pills"):
        selected = st.pills(
            label="示例标签",
            options=list(SAMPLE_PROMPTS.keys()),
            selection_mode="single",
            label_visibility="collapsed",
            key="suggestion_pills",
        )
    else:
        selected = st.selectbox("示例标签", [""] + list(SAMPLE_PROMPTS.keys()))

    if selected and selected != st.session_state.applied_suggestion:
        st.session_state.prompt_input = SAMPLE_PROMPTS[selected]
        st.session_state.applied_suggestion = selected

    prompt = st.text_area(
        "提示词",
        key="prompt_input",
        height=190,
        placeholder="描述你希望生成的图片内容、风格、构图、光线和用途...",
    )
    st.caption("提示词建议： 指定主体与动作； 指定风格与色彩； 说明应用场景； 明确版式或留白要求.")

    size_mode = st.radio(
        "图片尺寸模式",
        options=["预设尺寸", "自定义尺寸"],
        key="size_mode",
        horizontal=True,
    )

    if size_mode == "预设尺寸":
        selected_preset = st.selectbox(
            "预设尺寸（含比例与适用场景）",
            options=PRESET_SIZES,
            index=1,
            format_func=lambda item: (
                f"{item['label']} | 比例 {item['ratio']} | {item['desc']}"
            ),
        )
        size = selected_preset["value"]
        st.caption(f"当前尺寸: {selected_preset['label']}（{selected_preset['ratio']}）")
    else:
        width_col, height_col = st.columns(2)
        with width_col:
            width = st.number_input(
                "宽度（px）",
                min_value=256,
                max_value=4096,
                key="custom_width",
            )
        with height_col:
            height = st.number_input(
                "高度（px）",
                min_value=256,
                max_value=4096,
                key="custom_height",
            )
        width = int(width)
        height = int(height)
        ratio_divisor = gcd(width, height)
        ratio_text = f"{width // ratio_divisor}:{height // ratio_divisor}"
        size = f"{width}x{height}"
        st.caption(f"当前自定义尺寸: {size}（比例 {ratio_text}）")


    return prompt, size


def render_result_preview() -> None:
    st.markdown('<div class="section-title">结果预览</div>', unsafe_allow_html=True)
    result = st.session_state.last_result
    if not result:
        st.info("暂无结果。生成成功后将在这里显示图片。")
        return

    st.image(result["image_bytes"], use_container_width=True)

    meta = result["meta"]
    file_name = f"oci_generated_{meta.get('timestamp', 'image')}.png"
    st.download_button(
        "下载图片",
        data=result["image_bytes"],
        file_name=file_name,
        mime="image/png",
        use_container_width=True,
    )


def render_history_panel() -> None:
    st.markdown('<div class="section-title">历史记录</div>', unsafe_allow_html=True)
    history = list_history()
    if not history:
        st.caption("当前没有历史记录，生成首张图片后会自动归档。")
        return

    for idx, item in enumerate(history):
        request = item.get("request", {})
        timestamp = item.get("timestamp", "unknown")
        prompt = request.get("prompt", "（无提示词记录）")
        size = request.get("size", "unknown")

        with st.container(border=True):
            image_col, info_col = st.columns([2, 10])
            with image_col:
                if item.get("has_image"):
                    st.image(item["image_path"], use_container_width=True)
                else:
                    st.warning("缺少图片")
            with info_col:
                st.markdown(f"**{timestamp}**")
                st.caption(f"尺寸: {size} | 状态: {request.get('status', 'unknown')}")
                compact_prompt = prompt if len(prompt) <= 120 else f"{prompt[:120]}..."
                st.write(compact_prompt)

                if item.get("has_image") and st.button("加载预览", key=f"load_{idx}"):
                    image_path = Path(item["image_path"])
                    st.session_state.last_result = {
                        "image_bytes": image_path.read_bytes(),
                        "meta": request,
                    }
                    st.rerun()

                with st.expander("查看请求详情", expanded=False):
                    st.json(request, expanded=False)


def main() -> None:
    st.set_page_config(
        page_title="OCI Image Generation Demo",
        page_icon="🖼️",
        layout="wide",
    )
    inject_styles()
    render_hero()

    config = load_config()
    issues = get_config_load_issues()
    valid, missing = validate_config(config)

    init_state(config)

    if not valid:
        if missing:
            issues.append(f"配置缺少必填项: {', '.join(missing)}")
        render_setup_wizard(config, issues)
        return

    config = render_config_sidebar(config)

    top_left_col, top_right_col = st.columns([6, 6])
    with top_left_col:
        prompt, size = render_prompt_panel()
        if st.button("生成图片", type="primary", use_container_width=True):
            clean_prompt = prompt.strip()
            if not clean_prompt:
                st.error("请输入提示词后再生成。")
            else:
                with st.spinner("正在调用 OCI Generative AI，请稍候..."):
                    try:
                        image_bytes = generate_image(clean_prompt, size, config)
                        now = datetime.now().strftime("%Y%m%d_%H%M%S")
                        payload: dict[str, Any] = {
                            "timestamp": now,
                            "prompt": clean_prompt,
                            "size": size,
                            "endpoint_id": config["ENDPOINT_ID"],
                            "base_url": config["BASE_URL"],
                            "output_file": "output.png",
                            "status": "success",
                        }
                        folder = save_generation_result(image_bytes, payload)
                        payload["folder"] = folder
                        st.session_state.last_result = {
                            "image_bytes": image_bytes,
                            "meta": payload,
                        }
                        st.success("生成完成，结果已保存到 output 历史目录。")
                    except Exception as exc:
                        st.error(f"生成失败: {exc}")
    with top_right_col:
        render_result_preview()

    st.markdown("---")
    render_history_panel()


if __name__ == "__main__":
    main()
