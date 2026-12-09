from __future__ import annotations

import streamlit as st

from agents.router import route_request
from services.coach import generate_advice
from services.profile import load_profile, save_profile
from storage.history import add_record, load_history, clear_history
from services.llm import llm_is_configured

st.set_page_config(
    page_title="个人成长 OS · Demo",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Noto+Sans+SC:wght@400;500;600;700;800&display=swap');
      html, body, [class*="css"] { font-family: 'Manrope', 'Noto Sans SC', sans-serif; }
      .stApp { background: #f5f7fb; }
      [data-testid="stSidebar"] { background: #111827; }
      [data-testid="stSidebar"] * { color: #eef2ff !important; }
      [data-testid="stSidebar"] input, [data-testid="stSidebar"] textarea {
        color: #111827 !important; background: #ffffff !important;
      }
      [data-testid="stSidebar"] [data-baseweb="select"] * { color: #111827 !important; }
      .hero {
        padding: 1.5rem 1.65rem; border-radius: 22px;
        background: linear-gradient(120deg, #101a30 0%, #203b64 58%, #386b83 100%);
        color: white; margin-bottom: 1.15rem;
      }
      .hero h1 { font-size: 2rem; font-weight: 800; margin: 0 0 .35rem 0; color: white; }
      .hero p { margin: 0; color: #d5e4f6; font-size: .98rem; }
      .eyebrow { color: #9fc7df; font-size: .74rem; letter-spacing: .14em; font-weight: 700; }
      .metric-card {
        padding: 1rem 1.1rem; background: white; border: 1px solid #e7ebf2;
        border-radius: 16px; min-height: 104px;
      }
      .metric-label { color: #65748b; font-size: .82rem; }
      .metric-value { color: #17243a; font-size: 1.5rem; font-weight: 800; margin-top: .25rem; }
      .metric-note { color: #8995a7; font-size: .75rem; margin-top: .1rem; }
      .panel { background: white; border: 1px solid #e7ebf2; border-radius: 18px; padding: 1.2rem 1.3rem; }
      .agent-pill { display:inline-block; padding:.28rem .65rem; border-radius:999px; background:#e9f1ff; color:#2452a6; font-size:.78rem; font-weight:700; }
      .muted { color:#718096; }
      div[data-testid="stForm"] { background: white; padding: 1.1rem 1.2rem 1rem; border-radius: 18px; border: 1px solid #e7ebf2; }
      .stButton button[kind="primary"], .stFormSubmitButton button {
        background: #2459a6; border: 0; border-radius: 10px; font-weight: 700;
      }
      h2, h3 { letter-spacing: -.02em; }
      footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

if "profile" not in st.session_state:
    st.session_state.profile = load_profile()
if "last_result" not in st.session_state:
    st.session_state.last_result = None

profile = st.session_state.profile

def _safe_index(options: list[str], value: str) -> int:
    try:
        return options.index(value)
    except ValueError:
        return 0


# Sidebar: editable personal context, persisted locally.
with st.sidebar:
    st.markdown("## 🧭 个人成长 OS")
    st.caption("PERSONAL GROWTH OPERATING SYSTEM")
    st.markdown("---")
    st.markdown("### 你的基础档案")
    with st.form("profile_form"):
        name = st.text_input("怎么称呼你（可留空）", value=profile.get("name", ""))
        stage = st.selectbox(
            "当前阶段",
            ["大一", "大二", "大三", "大四", "研究生", "职场初期", "职场中期", "其他"],
            index=_safe_index(["大一", "大二", "大三", "大四", "研究生", "职场初期", "职场中期", "其他"], profile.get("stage", "大一")),
        )
        major = st.text_input("专业 / 当前领域", value=profile.get("major", "通信工程"))
        focus = st.text_area("当前重点方向", value=profile.get("focus", "AI产品、FDE、AI Agent"), height=68)
        goals = st.text_area("长期目标", value=profile.get("goals", "先就业积累真实业务经验，再寻找创业机会；建立长期竞争力。"), height=85)
        skills = st.text_area("目前能力基础", value=profile.get("skills", "Python、SQL 入门；AI Agent 和大模型应用处于探索阶段。"), height=75)
        preferences = st.text_area("建议偏好", value=profile.get("preferences", "希望建议具体、务实、分阶段，优先考虑中国大陆市场，同时保持全球视野。"), height=75)
        submitted = st.form_submit_button("保存个人档案", use_container_width=True)
        if submitted:
            updated = {
                "name": name.strip(), "stage": stage, "major": major.strip(),
                "focus": focus.strip(), "goals": goals.strip(),
                "skills": skills.strip(), "preferences": preferences.strip(),
            }
            save_profile(updated)
            st.session_state.profile = updated
            st.success("档案已保存到本地。")
            st.rerun()
    st.markdown("---")
    if llm_is_configured():
        st.success("模型连接：已配置 API")
    else:
        st.info("模型连接：演示模式\n\n无需 Key，可直接体验流程。")
    st.caption("隐私提示：个人档案和历史记录默认保存在本机项目目录。")


# Header
st.markdown(
    """
    <div class="hero">
      <div class="eyebrow">YOUR PERSONAL STRATEGY & EXECUTION HUB</div>
      <h1>把想法变成下一步行动。</h1>
      <p>一个入口理解你的问题，再把任务交给合适的专家，并沉淀成可持续更新的个人成长记录。</p>
    </div>
    """,
    unsafe_allow_html=True,
)

history = load_history()
col1, col2, col3, col4 = st.columns(4)
metrics = [
    ("个人档案", "已建立" if profile.get("major") else "待完善", "可在左侧随时编辑"),
    ("专家团队", "4 个方向", "职业 · 学习 · AI · 创业"),
    ("成长记录", str(len(history)), "已保存的咨询与行动建议"),
    ("运行模式", "API 模式" if llm_is_configured() else "Demo 模式", "配置模型后可切换真实推理"),
]
for col, (label, value, note) in zip([col1, col2, col3, col4], metrics):
    with col:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
            unsafe_allow_html=True,
        )

st.write("")
tab1, tab2, tab3, tab4 = st.tabs(["✨ 智能成长顾问", "👤 我的成长档案", "🗂️ 历史记录", "⚙️ Demo 说明"])

with tab1:
    left, right = st.columns([1.45, 0.75], gap="large")
    with left:
        st.subheader("今天，你想解决什么问题？")
        st.caption("先描述真实问题，不必写成标准提示词。系统会识别主题并选择专家。")
        with st.form("ask_form", clear_on_submit=False):
            question = st.text_area(
                "问题描述",
                placeholder="例如：我想在未来 30 天做出一个能放进简历的 AI Agent 项目，应该怎么拆解？",
                height=145,
                label_visibility="collapsed",
            )
            c1, c2 = st.columns([1, 1])
            with c1:
                route_mode = st.selectbox(
                    "专家分配",
                    ["自动识别", "职业发展专家", "学习规划专家", "AI 技术专家", "商业创业专家"],
                    help="自动识别适合日常使用；也可以手动指定专家。",
                )
            with c2:
                output_style = st.selectbox("输出深度", ["行动清单（推荐）", "深度分析", "快速建议"])
            ask = st.form_submit_button("分析问题并生成行动方案 →", type="primary", use_container_width=True)
        if ask:
            if not question.strip():
                st.warning("先写下你当前想解决的问题。")
            else:
                agent = route_request(question, route_mode)
                with st.spinner(f"正在调用{agent['name']}..."):
                    result = generate_advice(
                        question=question.strip(), profile=st.session_state.profile,
                        agent=agent, output_style=output_style,
                    )
                record = {
                    "question": question.strip(), "agent": agent["name"],
                    "category": agent["key"], "answer": result,
                    "mode": ("demo_fallback" if "模型调用失败" in result else ("api" if llm_is_configured() else "demo")),
                }
                add_record(record)
                st.session_state.last_result = record
        if st.session_state.last_result:
            result = st.session_state.last_result
            st.markdown("### 本次分析结果")
            st.markdown(f'<span class="agent-pill">已分配：{result["agent"]}</span>', unsafe_allow_html=True)
            st.markdown("")
            with st.container(border=True):
                st.markdown(result["answer"])
            st.caption("本次结果已自动保存到历史记录。建议把其中 1–3 个行动项放进你的日历或任务管理工具。")
    with right:
        st.markdown("### 专家团队")
        experts = [
            ("🧭", "职业发展专家", "岗位选择、实习求职、长期路径"),
            ("📚", "学习规划专家", "课程路线、学习节奏、能力补齐"),
            ("🤖", "AI 技术专家", "Agent、知识库、模型应用、项目落地"),
            ("🚀", "商业创业专家", "商业模式、用户需求、产品验证"),
        ]
        for emoji, title, desc in experts:
            st.markdown(
                f'<div class="panel" style="margin-bottom:.65rem;padding:.85rem 1rem"><div style="font-weight:800;color:#1d2a3d">{emoji} {title}</div><div class="muted" style="font-size:.83rem;margin-top:.2rem">{desc}</div></div>',
                unsafe_allow_html=True,
            )
        st.markdown("### 建议的使用方式")
        st.markdown(
            "1. **说清问题**：描述目标、现状和卡点。\n2. **查看分配**：确认系统选中的专家是否合理。\n3. **拿到行动**：把建议拆成今天能做的任务。\n4. **持续沉淀**：重要变化及时更新个人档案。"
        )
        st.info("Demo 设计原则：先验证‘问题识别 → 专家分配 → 建议生成 → 记录沉淀’这条主链路，再增加自动提醒、数据分析和多 Agent 协作。")

with tab2:
    st.subheader("你的个人上下文")
    st.caption("专家在回答问题时会参考这些信息。档案越准确，建议越贴近你的实际情况。")
    p = st.session_state.profile
    info_col1, info_col2 = st.columns(2)
    with info_col1:
        st.markdown("**当前阶段**")
        st.write(p.get("stage", "未填写"))
        st.markdown("**专业 / 当前领域**")
        st.write(p.get("major", "未填写"))
        st.markdown("**当前重点方向**")
        st.write(p.get("focus", "未填写"))
    with info_col2:
        st.markdown("**长期目标**")
        st.write(p.get("goals", "未填写"))
        st.markdown("**目前能力基础**")
        st.write(p.get("skills", "未填写"))
        st.markdown("**建议偏好**")
        st.write(p.get("preferences", "未填写"))
    st.caption("修改入口在左侧栏。保存后立即写入 data/profile.json。")

with tab3:
    st.subheader("成长记录")
    records = load_history()
    if not records:
        st.info("还没有记录。去‘智能成长顾问’提交第一个问题，结果会自动保存在这里。")
    else:
        top_left, top_right = st.columns([3, 1])
        with top_left:
            st.caption(f"共保存 {len(records)} 条记录，最近的记录排在前面。")
        with top_right:
            if st.button("清空全部记录", type="secondary"):
                clear_history()
                st.session_state.last_result = None
                st.rerun()
        for index, item in enumerate(records):
            title = item.get("question", "未命名问题")
            with st.expander(f"{len(records)-index:02d} · {title[:70]}" + ("…" if len(title) > 70 else "")):
                st.caption(f"专家：{item.get('agent', '未知')}  |  模式：{item.get('mode', 'demo')}  |  时间：{item.get('created_at', '未知')}")
                st.markdown(item.get("answer", ""))

with tab4:
    st.subheader("当前 Demo 做到了什么？")
    st.markdown(
        """
        | 模块 | 当前版本 | 下一阶段 |
        |---|---|---|
        | 个人档案 | 本地 JSON 持久化，可编辑 | 增加标签、目标进度、长期记忆检索 |
        | 意图路由 | 关键词规则自动分配，可手动覆盖 | LLM 分类 + 置信度 + 多专家会商 |
        | 专家团队 | 4 个独立专家提示词 | 专家之间互相评审、主 Agent 汇总 |
        | 建议生成 | Demo 模板 / OpenAI 兼容 API | 工具调用、联网检索、结构化任务 |
        | 成长记录 | 本地 JSON 历史记录 | 周报、复盘、目标进度看板 |
        """
    )
    st.markdown("### 如何切换到真实大模型")
    st.code(
        "# 复制 .env.example 为 .env，填写以下配置\n"
        "LLM_API_KEY=你的_API_Key\n"
        "LLM_BASE_URL=https://api.deepseek.com/v1\n"
        "LLM_MODEL=deepseek-chat",
        language="bash",
    )
    st.caption("也支持阿里云百炼等提供 OpenAI 兼容 Chat Completions 接口的服务。API Key 只放在本地 .env，不要提交到 GitHub。")
    st.markdown("### 项目边界")
    st.warning("当前是可运行的个人 Demo，不是生产级多 Agent 平台。演示模式的建议来自规则模板；接入 API 后才会调用真实大模型。当前不会自动联网搜索、自动执行外部操作或推送通知。")

st.markdown("<div style='text-align:center;color:#9aa5b5;font-size:.78rem;padding:1.5rem 0 .5rem'>PERSONAL GROWTH OS · MVP 0.1 · BUILT FOR ITERATION</div>", unsafe_allow_html=True)
