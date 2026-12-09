"""Lightweight intent router for the MVP."""

AGENTS = {
    "career": {
        "key": "career",
        "name": "职业发展专家",
        "icon": "🧭",
        "description": "职业方向、岗位分析、实习求职、简历与面试",
        "keywords": ["职业", "岗位", "求职", "实习", "简历", "面试", "offer", "就业", "薪资", "FDE", "产品经理", "招聘", "校招"],
    },
    "learning": {
        "key": "learning",
        "name": "学习规划专家",
        "icon": "📚",
        "description": "学习路径、课程安排、知识体系、效率与复盘",
        "keywords": ["学习", "课程", "英语", "python", "sql", "计划", "知识体系", "复习", "练习", "能力", "技能", "时间管理"],
    },
    "ai": {
        "key": "ai",
        "name": "AI 技术专家",
        "icon": "🤖",
        "description": "大模型、AI Agent、知识库、技术选型与项目开发",
        "keywords": ["AI", "人工智能", "大模型", "agent", "智能体", "知识库", "RAG", "模型", "API", "代码", "编程", "部署", "向量数据库", "工作流"],
    },
    "business": {
        "key": "business",
        "name": "商业创业专家",
        "icon": "🚀",
        "description": "商业模式、产品验证、用户增长、市场与创业",
        "keywords": ["创业", "商业", "产品", "变现", "赚钱", "电商", "自媒体", "市场", "用户", "增长", "商业模式", "融资", "客户"],
    },
}

MANUAL_MAP = {
    "职业发展专家": "career",
    "学习规划专家": "learning",
    "AI 技术专家": "ai",
    "商业创业专家": "business",
}


def route_request(question: str, route_mode: str = "自动识别") -> dict:
    """Choose one specialist. Manual selection overrides keyword routing."""
    if route_mode in MANUAL_MAP:
        return AGENTS[MANUAL_MAP[route_mode]]

    normalized = question.casefold()
    scores = {}
    for key, agent in AGENTS.items():
        score = 0
        for keyword in agent["keywords"]:
            if keyword.casefold() in normalized:
                score += 2 if len(keyword) > 2 else 1
        scores[key] = score

    # Tie-break priority favors AI for technical build questions and career for job questions.
    best_key = max(scores, key=scores.get)
    if scores[best_key] == 0:
        best_key = "learning"
    return AGENTS[best_key]
