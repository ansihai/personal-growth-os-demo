# 个人成长 OS · Demo 0.1

一个可本地运行的个人成长系统 MVP。先验证最重要的产品链路：**个人档案 → 问题识别 → 专家分配 → 建议生成 → 历史沉淀**。

## 1. 当前可以做什么

- 编辑并保存个人档案，重启程序后仍保留。
- 输入自然语言问题，系统自动分配到职业、学习、AI 技术或商业创业专家。
- 可以手动指定专家，方便演示路由效果。
- 未配置 API Key 时使用内置 Demo 模板，无需联网也能展示完整流程。
- 配置 DeepSeek、阿里云百炼等 OpenAI 兼容接口后，使用真实大模型生成动态建议。
- 保存最近 100 条咨询记录，可在页面内查看或清空。

## 2. 环境要求

- Windows 10/11 或 macOS
- Python 3.10 或更高版本
- 可联网安装 Python 依赖（仅首次安装需要）

## 3. Windows 启动方式

### 方式 A：双击启动

双击 `run_windows.bat`。首次运行会创建虚拟环境并安装依赖，之后启动浏览器页面。

### 方式 B：在 PyCharm 终端运行

```bash
cd personal-growth-os-demo
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

启动后通常会自动打开浏览器；也可以手动访问终端显示的本地地址，默认一般是 `http://localhost:8501`。

## 4. 接入真实大模型（可选）

1. 复制 `.env.example` 并重命名为 `.env`。
2. 填入模型服务商提供的 API Key、兼容接口地址和模型名称。
3. 重启 Streamlit。

DeepSeek 示例：

```env
LLM_API_KEY=你的_API_Key
LLM_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat
```

阿里云百炼兼容模式示例：

```env
LLM_API_KEY=你的_API_Key
LLM_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
LLM_MODEL=qwen-plus
```

不同服务商的模型名称、接口地址和账号权限可能变化，请以其官方控制台当前说明为准。**不要把 `.env` 提交到 GitHub，也不要把 API Key 发给他人。**

## 5. 项目结构

```text
personal-growth-os-demo/
├── app.py                     # Streamlit 前端与页面流程
├── agents/
│   ├── router.py              # 问题分类与专家路由
│   └── prompts.py             # 四个专家的系统提示词
├── services/
│   ├── coach.py               # 生成建议：Demo 模板 / 真实模型
│   ├── llm.py                 # OpenAI 兼容 API 调用
│   └── profile.py             # 个人档案读写
├── storage/
│   └── history.py             # 历史记录读写
├── data/                      # 首次运行自动生成，已被 .gitignore 排除
│   ├── profile.json           # 个人档案（仅存本机，不入库）
│   └── sessions.json          # 咨询历史（仅存本机，不入库）
├── tests/
│   └── test_core.py           # 路由与模板输出的单元测试
├── .env.example               # API 配置模板（不含真实 Key）
├── .gitignore
├── requirements.txt
├── run_windows.bat
└── README.md
```

> `data/` 目录由程序在首次运行时自动创建，用于保存个人档案与咨询记录。它属于用户隐私数据，已被 `.gitignore` 排除，不会进入仓库。

## 6. 运行测试

```bash
python -m unittest discover -s tests -v
```

覆盖意图路由的 4 个分类、手动指定专家的优先级，以及 Demo 模板输出的结构完整性。

## 7. Demo 验收脚本（建议现场演示）

1. 打开页面，在左侧修改一个个人目标并保存。
2. 输入：`我想在 30 天内做出一个能放进简历的 AI Agent 项目，怎么拆解？`
3. 选择“自动识别”，确认分配给 AI 技术专家。
4. 查看输出中的架构建议和 7 天任务清单。
5. 切换到“历史记录”，确认本次问题和回答已保存。
6. 刷新页面，确认个人档案没有丢失。

再输入一条职业或创业问题，展示不同专家路由。

## 8. 当前限制与下一版建议

当前版本是个人演示 MVP，不是生产级 Agent 平台：

- 路由基于关键词，存在误分类可能；下一版增加 LLM 分类、置信度和用户纠错。
- Demo 模式使用模板回答；真实动态回答需要配置模型 API。
- 个人记忆暂时是单份 JSON 档案 + 最近 100 条会话；下一版再增加目标、项目、偏好、复盘等分层记忆。
- 暂无联网检索、文件解析、提醒推送和外部工具执行。
- 当前是单用户本地应用，不适合直接部署给多人使用。

**推荐开发顺序：** 路由准确性 → 结构化行动项 → 长期记忆检索 → 周复盘看板 → 文件 / 图片输入 → 工具调用与自动化。
