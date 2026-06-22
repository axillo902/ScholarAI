# ScholarAI — AI 辅助学术论文写作环境

ScholarAI 是一套预配置的 AI 辅助学术写作工作台，面向中文学位论文和期刊投稿场景。它在 Claude Code 基础上集成了五套经过验证的开源学术工具——**Scholar MCP**（多源搜索）、**paper-fetch**（批量下载）、**PaperQA2**（全文精读与证据提取）、**ARS（Academic Research Skills）**（论文写作流水线）和 **Sisyphus Academica**（对抗审稿与质量闸门）——覆盖从文献搜索、批量下载、全文精读到选题、撰写、同行评审、修改润色的完整论文写作流程。

## 核心理念

> **AI 是副驾驶，不是机长。** ScholarAI 帮你处理繁琐工作——搜文献、排格式、查逻辑一致性、跑审稿反馈——让你把精力聚焦在真正需要思考的事情上：定义研究问题、解读材料意义、写出属于你自己的学术判断。

## 技术架构

```
┌──────────────────────────────────────────────────────────────┐
│                         ScholarAI                             │
│           五大引擎 · 10阶段流水线 · 16个命令                    │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  搜索+下载层：                                                │
│  ┌─────────────────┐  ┌─────────────────┐                    │
│  │  Scholar MCP     │  │  paper-fetch    │                    │
│  │  9源并发搜索     │  │  7源回退下载     │                    │
│  │  AI全文分析      │  │  含Sci-Hub兜底   │                    │
│  └─────────────────┘  └─────────────────┘                    │
│            │                    │                             │
│  精读+写作+审稿层：                                           │
│  ┌────────────┐ ┌──────────┐ ┌──────────────────┐            │
│  │  PaperQA2  │ │   ARS    │ │    Sisyphus      │            │
│  │  8.4k ⭐   │ │ 6.4k ⭐  │ │    17 Skills     │            │
│  │            │ │          │ │                  │            │
│  │ PDF全文读取│ │ 13+12+7  │ │ 6 新颖性引擎     │            │
│  │ 证据提取   │ │ +4 Agent │ │ 10 审稿人人格    │            │
│  │ 引用锚点   │ │ 10阶段   │ │ 1 人性化工具     │            │
│  │ 本地RAG    │ │ 流水线   │ │ 5 道质量闸门     │            │
│  └────────────┘ └──────────┘ └──────────────────┘            │
│        │              │               │                      │
│        ▼              ▼               ▼                      │
│  ┌────────────────────────────────────────────────────────┐  │
│  │           完整论文写作工作流                              │  │
│  │  搜索 → 下载 → 读文献 → 提证据 → 写论文 → 审稿 → 终稿    │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```
│  └────────────────────────────────────────────────┘  │
│                                                      │
└──────────────────────────────────────────────────────┘
```

### Scholar MCP — 多源学术搜索与 AI 分析

9 源并发学术搜索引擎 + 批量下载 + AI 全文分析 + 引文图谱。通过 `.mcp.json` 接入 Claude Code，重启后自动激活。

**搜索源（9个，无需 API Key）：**
Semantic Scholar、OpenAlex、Crossref、PubMed、arXiv、CORE、Europe PMC、DOAJ、dblp

**MCP 工具（5个）：**

| 工具 | 功能 |
|------|------|
| `paper_search` | 9源并发搜索，4因子加权排序（相关性+引用+来源+时效） |
| `paper_download` | 多源下载：Unpaywall → Publisher OA → arXiv → Sci-Hub → scidownl |
| `paper_batch_download` | 按 DOI 列表批量下载 |
| `paper_ai_analyze` | 下载PDF → 提取全文 → 发送到任意 OpenAI 兼容 API 分析 |
| `paper_citation_graph` | 生成 Mermaid 引文/参考文献网络图 |

### paper-fetch — DOI → PDF 批量下载器

零依赖纯 Python，7 源回退链，Agent 原生设计。已作为 Claude Code Skill 安装（`.claude/skills/paper-fetch/`）。

**回退链：** Unpaywall → Semantic Scholar → arXiv → PubMed Central → bioRxiv/medRxiv → 出版商直链 → Sci-Hub 镜像

**特性：** 批量下载、标题→DOI 自动解析、已下载自动跳过、SSRF 防护 + %PDF 魔数校验、稳定 JSON 输出。

### PaperQA2 — 文献全文读取与证据提取（v2026.3.18）

ICLR 顶会发表，科学文献 RAG 的金标准。8.4k GitHub Stars，FutureHouse 出品。

**3 阶段 Agentic 工作流：**

| 阶段 | 功能 |
|------|------|
| Paper Search | LLM 生成关键词 → 检索候选论文 |
| Evidence Gathering | 分块 → 嵌入 → LLM 重排序 → 上下文摘要 |
| Answer Generation | 最佳摘要注入 prompt → 生成带内联引用的答案 |

**核心能力：**
- **PDF 全文读取**：默认 `pypdf` 解析，支持 Docling 和 Nvidia nemotron-parse 两种模型级阅读器，可读取图片和表格
- **证据溯源**：每个答案附带 `(pqac-abcd1234)` 格式的引用锚点，可追溯到 PDF 原文句子
- **冲突报告**：证据存在矛盾时同时呈现双方，不隐瞒
- **多模态提取**：支持表格、图表、数学公式、非英文语言
- **本地部署**：支持 llama.cpp / ollama 本地 LLM，论文数据不出本机
- **文档格式**：PDF、Word (.docx)、Markdown、HTML、PowerPoint、纯文本

### ARS — Academic Research Skills（v3.13.0）

4 个核心技能，32 个专业 Agent，10 阶段流水线编排：

| 技能 | Agent 数 | 职责 |
|------|----------|------|
| `deep-research` | 13 | 文献调研、PRISMA 系统综述、苏格拉底引导、意图检测 |
| `academic-paper` | 12 | 大纲设计、论证构建、草稿撰写、风格校准、可视化 |
| `academic-paper-reviewer` | 7 | EIC 主编 + 3 位审稿人 + 魔鬼代言人，0-100 量化评分 |
| `academic-pipeline` | 4+ | 10 阶段编排、学术诚信闸门、引用核验、终稿输出 |

核心防翻车设计：
- **引用核验**：Semantic Scholar + OpenAlex + Crossref + arXiv 四源交叉验证
- **学术诚信闸门**：Stage 2.5 与 Stage 4.5 运行 7 类 AI 失败模式阻断检查
- **反谄媚协议**：魔鬼代言人让步阈值低于 4 分不允许通过
- **三层数据隔离**：写作 AI 永远看不到评分标准

### Sisyphus Academica

17 个专业 Agent，5 道硬质质量闸门：

**6 大新颖性引擎：**
`assumption-excavator` `contrarian` `counterfactual-generator` `cross-pollinator` `heretic` `paradox-sifter`

**10 位审稿人人格：**
`competitor` `dreamer` `empiricist` `ethicist` `historian` `methodologist` `pragmatist` `skeptic` `student` `theorist`

**人性化工具：** `skill-academic-humanizer` — 41 种人性化模式，让文字读起来像人写的。

---

## 快速开始

### 前置条件

- [Claude Code](https://docs.claude.com/en/docs/claude-code/setup)（建议最新版）
- 已配置 `ANTHROPIC_API_KEY`
- 推荐：Claude Opus 4.6+ / Max 订阅计划

### 安装

```bash
# 1. 克隆项目
git clone <your-repo-url> ScholarAI
cd ScholarAI

# 2. 安装资料收集工具 — 搜索 + 批量下载
pip install paper-qa
git clone https://github.com/Agents365-ai/paper-fetch.git tools/paper-fetch
git clone https://github.com/45645678a/Scholar-mcp.git tools/Scholar-mcp
cd tools/Scholar-mcp && pip install -r requirements.txt && cd ../..
mkdir -p .claude/skills/paper-fetch/scripts
cp -r tools/paper-fetch/skills/paper-fetch/SKILL.md .claude/skills/paper-fetch/
cp -r tools/paper-fetch/skills/paper-fetch/scripts/* .claude/skills/paper-fetch/scripts/

# 3. 安装 Sisyphus 技能包（约 30 秒）
npx skills add argahv/sisyphus-academica

# 4. 安装 ARS 技能包（约 30 秒）
git clone https://github.com/imbad0202/academic-research-skills.git .claude/skills/academic-research-skills

# 5. 创建技能目录连接（Windows 用 mklink /j）
cd .claude/skills
mklink /j deep-research academic-research-skills\deep-research
mklink /j academic-paper academic-research-skills\academic-paper
mklink /j academic-paper-reviewer academic-research-skills\academic-paper-reviewer
mklink /j academic-pipeline academic-research-skills\academic-pipeline

# 6. 复制可用命令
mkdir ..\commands
copy academic-research-skills\commands\*.md ..\commands\
```

安装完成后，在新的 Claude Code 会话中输入 `/ars-plan` 开始使用。

### 30 秒验证

```bash
# 验证 PaperQA2
python -c "import paperqa; print('PaperQA2', paperqa.__version__)"

# 验证 paper-fetch
python tools/paper-fetch/skills/paper-fetch/scripts/fetch.py --help

# 验证 Scholar MCP
python tools/Scholar-mcp/scholar_mcp_server.py --help

# 验证技能已加载
ls .claude/skills/

# 验证命令可用
ls .claude/commands/
```

---

## 使用指南

### 第一步：填写论文背景

编辑 `references/prompt/background.md`，填写你的研究主题、问题、对象、理论框架等基本信息。这一步决定了后续 AI 工作的质量——提供的信息越具体，产出越精准。

```markdown
## 研究主题
徐渭大写意花鸟画的笔墨语言研究

## 论文类型
- [x] 中文学位论文（硕士）

## 字数要求
3万字左右
```

### 第二步：规划论文结构

在 Claude Code 中输入：

```
/ars-plan
```

系统会用苏格拉底式对话引导你一步步规划论文的章节结构：确认研究基础 → 提取核心论点 → 逐章讨论内容安排。你会得到一份完整的章节大纲。

> **提示**：如果你已经清楚要写什么，可以跳过 plan 模式，直接进入第三步。

### 第三步：撰写论文

**全流程模式（推荐首选用）：**

```
/ars-full
```

10 阶段自动编排：文献调研 → 大纲 → 撰写 → 学术诚信检查 → 同行评审 → 修订 → 再评审 → 终审 → 格式化 → 输出。

**分步模式（精细控制）：**

| 你想要的 | 输入 |
|----------|------|
| 文献综述 | `/ars-lit-review "你的主题"` |
| 生成大纲 | `/ars-outline` |
| 写摘要 | `/ars-abstract` |
| 检查引用 | `/ars-citation-check` |
| 格式转换 | `/ars-format-convert` |

### 第四步：审稿与修改

```
/ars-reviewer
```

系统启动 7 人审稿小组（主编 + 3 位审稿人 + 魔鬼代言人），从多个角度评审你的论文，输出结构化修改建议。

收到审稿意见后：

```
/ars-revision
```

系统解析审稿意见，生成修改路线图，逐条回应并修改稿件。

### 第五步：终稿输出

```
/ars-format-convert
```

支持输出格式：Markdown / LaTeX / DOCX (via Pandoc) / PDF。

---

## 可用命令一览

| 命令 | 功能 | 推荐场景 |
|------|------|----------|
| `/ars-plan` | 苏格拉底式章节规划 | 论文启动阶段 |
| `/ars-full` | 全流程自动执行 | 完整论文写作 |
| `/ars-outline` | 生成论文大纲 | 需要快速出框架 |
| `/ars-abstract` | 生成摘要 | 投稿前 |
| `/ars-lit-review` | 文献综述 | 文献调研阶段 |
| `/ars-3w` | 三向文献扫描 | 深度文献调研 |
| `/ars-reviewer` | 多角色同行评审 | 初稿完成后 |
| `/ars-revision` | 根据审稿意见修改 | 收到审稿意见后 |
| `/ars-revision-coach` | 修订路线图 | 审稿意见复杂时 |
| `/ars-rebuttal-audit` | 反驳信审核 | 投稿 rebuttal 阶段 |
| `/ars-citation-check` | 引用真实性检查 | 终稿前 |
| `/ars-format-convert` | 格式转换 | 输出 Word/PDF |
| `/ars-disclosure` | AI 使用声明生成 | 期刊要求时 |
| `/ars-cache-invalidate` | 清除验证缓存 | 引用数据更新后 |
| `/ars-mark-read` | 标记已读 | 管理审稿意见 |
| `/ars-unmark-read` | 取消已读标记 | 重新审阅 |

---

## 项目结构

```
ScholarAI/
├── README.md                  # 项目文档（本文件）
├── CLAUDE.md                  # Claude Code 项目配置（Agent 自动读取）
├── .mcp.json                  # MCP 服务器配置（Scholar MCP 等）
│
├── docs/
│   └── literature-collection.md  # 文献收集板块详细文档
│
├── papers/                    # ★ 每篇论文独立隔离
│   ├── _template/             # 新论文模板（cp -r 复制即用）
│   │   ├── background.md      # 论文背景信息
│   │   ├── notes/             # 该论文专属文献笔记
│   │   ├── drafts/            # 章节草稿
│   │   └── final/             # 终稿输出
│   │
│   ├── xuwei-bimo/            # 示例：徐渭笔墨语言研究
│   └── meduse-cascina/        # 示例：籍里科与米开朗琪罗
│
├── tools/                     # 第三方开源工具
│   ├── paper-fetch/           # DOI→PDF 批量下载器
│   └── Scholar-mcp/           # 9源学术搜索 MCP 服务器
│
├── scripts/
│   └── query_papers.py        # PaperQA2 本地文献查询工具
│
├── references/                # 跨论文共享资源
│   ├── papers/                # 共享 PDF 文献库（只存一份，所有论文共用）
│   ├── notes/                 # 跨论文通用文献笔记
│   ├── examples/              # 写作范例（用于风格校准）
│   └── templates/             # 论文模板
│
├── .claude/                   # 技能和命令（所有论文共享）
│   ├── commands/              # 16 个 Slash 命令
│   ├── skills/                # 22+ 个 Agent 技能
│   └── settings.local.json
│
└── .agents/                   # Sisyphus Agent 源文件
```

**隔离原则：**

| 层级 | 内容 | 共享/隔离 |
|------|------|-----------|
| `references/papers/` | PDF 文献库 | 共享——同一篇论文不需要为不同论文重复下载 |
| `references/notes/` | 通用文献笔记 | 共享——如某位画家的通用技法特征 |
| `papers/<论文>/` | 该论文的一切 | **隔离**——background、草稿、笔记、终稿互不干扰 |
| `.claude/`、`scripts/` | 技能和工具 | 共享——所有论文用同一套技能栈 |

**新建论文：**
```bash
cp -r papers/_template papers/你的论文名
# 编辑 papers/你的论文名/background.md
# 然后开始写作
```

---

## 工作流示例

以下是一次完整的端到端测试流程（主题：徐渭大写意花鸟画的笔墨语言研究）：

```
Step 1: 填写 background.md（研究主题、问题、对象、理论框架）
           ↓
Step 2: 文献搜索 — Scholar MCP 9源并发搜索 → 返回论文列表+DOI
           ↓
Step 3: 批量下载 — paper-fetch 7源回退下载 PDF → references/papers/
           ↓
Step 4: 文献精读 — PaperQA2 读取 PDF 全文 → 提取证据 → 生成结构化笔记
           ↓
Step 5: 生成大纲 → 6 章结构
           ↓
Step 6: 撰写样章 → 引用来自真实文献证据
           ↓
Step 7: 多角色审稿 → 综合评分，修改建议，PASS/REVISE
           ↓
Step 8: 引用核验 → 四索引交叉验证
```

完整产出见 `workspace/` 目录。

---

## 学科适配

ScholarAI 默认面向人文学科论文写作（艺术史、美术理论、文学等），但也支持 ARS 和 Sisyphus 覆盖的所有论文类型：

- **ARS 支持的论文结构**：IMRaD、Thematic Literature Review、Theoretical Analysis、Case Study、Policy Brief、Conference Paper
- **Sisyphus 审稿人**：覆盖科学哲学、实证方法、理论建构、伦理审查等多重视角
- **引用格式**：APA、Chicago、MLA、IEEE、Vancouver、GB/T 7714

对于艺术/美术论文，推荐使用 `Theoretical Analysis` 或 `Case Study` 结构，配合中文写作风格。

---

## 性能与费用

- **一篇 1.5 万词论文**：全程约 $4–6 美元（使用 Claude Opus 4.6+）
- **完整 10 阶段流水线**：单次运行约消耗 20 万+ 输入 token、10 万+ 输出 token
- **引用验证缓存**：90 天有效期，同一篇文献只需验证一次

---

## 常见问题

**Q: 这能全自动写论文吗？**

不能，也不应该。这套工具的设计哲学是"人机协作"——AI 处理重复劳动（文献检索、格式排版、逻辑检查），人类保留研究问题的定义、方法的选取和结论的判断。2026 年的多项研究表明，全自动生成的论文在实验严谨性、论述深度和引用真实性方面仍无法达到顶刊标准。

**Q: 学校查 AIGC 能过吗？**

ScholarAI 的写作质量检查关注的是"文字读起来是否自然"，而不是"如何隐藏 AI 痕迹"。建议坦诚披露 AI 工具的使用范围（可使用 `/ars-disclosure` 生成声明），并将 AI 视为写作助手而非代笔——最终观点、分析和判断应由你本人做出。

**Q: 支持英文论文吗？**

ARS 和 Sisyphus 原生支持英文，且 ARS 的 `academic-paper` 技能提供中英双语摘要功能。如果你需要写英文论文，在 `background.md` 中注明语言即可，系统会自动适配。

**Q: 为什么不用 thesis-creator？**

thesis-creator 适合快速生成初稿，但其质量控制和反幻觉机制不如 ARS + Sisyphus 的组合方案严谨。ScholarAI 选择的两套技能包都经过了大规模测试和学术评估，在引用真实性、论证逻辑和多视角审稿方面有更成熟的设计。

---

## 致谢

- [PaperQA2](https://github.com/Future-House/paper-qa) by FutureHouse — ICLR 发表，科学文献 RAG 金标准
- [ARS (Academic Research Skills)](https://github.com/imbad0202/academic-research-skills) by Cheng-I Wu — CC BY-NC 4.0
- [Sisyphus Academica](https://github.com/argahv/sisyphus-academica) — MIT License
- 设计参考：Nature 2026 论文 *"The AI Scientist"*（Lu et al.）、Zhao et al. (2026) 大规模引文幻觉审计、PaperOrchestra (Song et al., 2026)

---

## 许可

本项目的配置文件和文档采用 MIT 许可。集成的第三方技能包（ARS、Sisyphus Academica）遵循各自的许可协议。
