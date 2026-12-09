from __future__ import annotations

import json

from agents.prompts import AGENT_PROMPTS, OUTPUT_INSTRUCTIONS
from services.llm import chat_completion, llm_is_configured


def generate_advice(question: str, profile: dict, agent: dict, output_style: str) -> str:
    """Use an OpenAI-compatible model when configured; otherwise return a runnable demo response."""
    system_prompt = AGENT_PROMPTS[agent["key"]]
    profile_json = json.dumps(profile, ensure_ascii=False, indent=2)
    user_prompt = (
        f"用户个人档案：\n{profile_json}\n\n"
        f"用户当前问题：\n{question}\n\n"
        f"输出要求：{OUTPUT_INSTRUCTIONS.get(output_style, OUTPUT_INSTRUCTIONS['行动清单（推荐）'])}\n"
        "请结合个人档案给出可执行建议。对于需要最新事实、招聘信息、价格或政策的问题，明确标注需要实时核验，不要编造。"
    )
    if llm_is_configured():
        try:
            return chat_completion(system_prompt, user_prompt)
        except Exception as exc:  # Keep the demo usable if a provider is temporarily unavailable.
            return demo_response(question, profile, agent, warning=f"模型调用失败，已切换到演示模板。原因：{type(exc).__name__}")
    return demo_response(question, profile, agent)


def demo_response(question: str, profile: dict, agent: dict, warning: str = "") -> str:
    stage = profile.get("stage", "当前阶段")
    focus = profile.get("focus", "个人发展")
    major = profile.get("major", "当前专业")
    sections = {
        "career": (
            "## 核心判断\n先围绕一个主方向积累可展示的项目和业务证据，不要同时把所有岗位都当成主线。\n\n"
            "## 优先事项\n"
            "1. **锁定 1 个主岗位 + 1 个备选岗位**：主线可从 AI 应用 / FDE / AI 产品相关实习中选择，备选可考虑解决方案、技术售前或数据分析。\n"
            "2. **建立岗位证据表**：收集 15–20 个真实 JD，提取高频技能、项目要求和加分项。\n"
            "3. **把学习变成作品**：至少准备一个有真实用户、可演示、能说明业务价值的项目，而不是只展示课程作业。\n\n"
            "## 7 天行动清单\n"
            "| 时间 | 任务 | 验收标准 |\n|---|---|---|\n"
            "| Day 1 | 收集 10 个目标岗位 JD | 整理出岗位名称、技能、地点和要求 |\n"
            "| Day 2 | 归纳能力差距 | 形成技能优先级 Top 5 |\n"
            "| Day 3–4 | 改写简历项目经历 | 每个项目写清问题、动作、结果和证据 |\n"
            "| Day 5–6 | 补齐一个关键项目功能 | 有可运行演示或截图 |\n"
            "| Day 7 | 完成一次模拟面试 | 形成 3 个待改进点 |\n\n"
            "## 风险提醒\n不要只追逐热门岗位名称；先验证岗位实际工作内容。招聘要求、薪酬和开放状态必须以企业官方招聘页面为准。"
        ),
        "learning": (
            "## 核心判断\n用‘学一个知识点 → 做一个小练习 → 放进一个项目 → 复盘’的闭环，比连续收藏课程更有效。\n\n"
            "## 优先事项\n"
            "1. **确定一个 30 天目标**：例如完成 Python 数据处理基础，或做出一个可演示的 AI Agent。\n"
            "2. **每天保留输出**：代码、笔记、问题清单或小作品至少选一种。\n"
            "3. **每周做一次复盘**：检查是否能独立解释和应用，而不只看完视频。\n\n"
            "## 7 天行动清单\n"
            "| 时间 | 任务 | 验收标准 |\n|---|---|---|\n"
            "| Day 1 | 写清本周一个学习目标 | 目标可在 7 天内验收 |\n"
            "| Day 2–3 | 学习核心概念并做练习 | 不看答案独立完成 3 道题 |\n"
            "| Day 4–5 | 做一个小应用 | 有可运行代码和 README |\n"
            "| Day 6 | 向别人讲解 | 5 分钟讲清原理和用途 |\n"
            "| Day 7 | 复盘薄弱点 | 列出下周 3 个改进项 |\n\n"
            "## 风险提醒\n不要一次并行启动太多课程。当前阶段更值得优先建立 Python、SQL、英语阅读和项目交付的基础，再逐步提高技术深度。"
        ),
        "ai": (
            "## 核心判断\n先做一条端到端可运行的最小链路，证明产品价值，再扩展成复杂的多 Agent 系统。\n\n"
            "## 推荐的 MVP 架构\n"
            "1. **输入层**：用户提交文本 / 文件，统一成任务对象。\n"
            "2. **路由层**：识别意图并选择专家 Agent，先用规则，后续再用 LLM 分类。\n"
            "3. **专家层**：每个 Agent 负责一个明确领域，拥有独立系统提示词和输出结构。\n"
            "4. **记忆层**：短期会话历史与长期个人档案分开存储，用户可查看、修改和删除。\n"
            "5. **展示层**：输出结论、行动项和引用 / 依据，并允许用户反馈。\n\n"
            "## 7 天交付清单\n"
            "| 时间 | 任务 | 验收标准 |\n|---|---|---|\n"
            "| Day 1 | 明确一个目标场景 | 写出目标用户、问题和成功标准 |\n"
            "| Day 2 | 完成输入与路由 | 4 类问题能分配到对应专家 |\n"
            "| Day 3 | 完成专家提示词 | 每个专家输出格式稳定 |\n"
            "| Day 4 | 接入本地记忆 | 重启程序后档案仍存在 |\n"
            "| Day 5 | 接入模型 API | 一次真实请求成功返回 |\n"
            "| Day 6 | 完成异常处理 | API 失败时仍有可用提示 |\n"
            "| Day 7 | 演示与复盘 | 录制 2 分钟 Demo，列出下一版需求 |\n\n"
            "## 验收标准\n至少完成 3 个典型用例；路由正确率人工检查达到可接受水平；数据能持久化；README 能让新用户在 10 分钟内启动。"
        ),
        "business": (
            "## 核心判断\n先找到一个具体人群的高频痛点，再验证是否有人愿意为解决方案付费。不要从‘我要做一个平台’开始。\n\n"
            "## 优先事项\n"
            "1. **选择窄人群**：明确谁每天遇到这个问题、现在如何解决。\n"
            "2. **做需求访谈**：访谈 5–10 个目标用户，记录最近一次真实发生的场景。\n"
            "3. **测试付费意愿**：用人工服务、原型或落地页验证，不急于开发完整产品。\n\n"
            "## 7 天行动清单\n"
            "| 时间 | 任务 | 验收标准 |\n|---|---|---|\n"
            "| Day 1 | 写出 3 个候选痛点 | 每个痛点都有明确用户 |\n"
            "| Day 2–3 | 访谈 5 位潜在用户 | 获得具体案例而非泛泛评价 |\n"
            "| Day 4 | 选择最强痛点 | 频率、损失、现有替代方案清楚 |\n"
            "| Day 5–6 | 做最简原型或人工服务 | 用户能完成一个核心任务 |\n"
            "| Day 7 | 复盘付费信号 | 至少拿到明确的试用或付费反馈 |\n\n"
            "## 风险提醒\n点赞、口头夸奖和注册量都不等于真实需求。优先观察用户是否愿意投入时间、数据或金钱。"
        ),
    }
    result = sections.get(agent["key"], sections["learning"])
    header = f"### {agent['icon']} {agent['name']} · Demo 演示输出\n\n"
    context = f"**已参考档案：** {stage} · {major} · 重点方向：{focus}\n\n"
    note = f"> {warning}\n\n" if warning else "> 当前处于离线演示模式，以下内容由内置规则模板生成；配置大模型 API 后可获得针对具体问题的动态分析。\n\n"
    question_note = f"**本次问题：** {question}\n\n"
    return header + context + note + question_note + result
