# 文献收集板块

## 概述

文献收集板块负责论文写作全流程中的文献搜索、发现、下载、导入、筛选、存储、全文精读与真实性验证。它由五套工具协作驱动：**Scholar MCP**（9源并发搜索）、**paper-fetch**（7源回退批量下载）、**PaperQA2**（PDF 全文读取与证据提取）、**ARS 的 `deep-research` 技能**（13 个 Agent 中的 5 个专职文献工作）、**Sisyphus** 的跨学科检索代理，并通过 Material Passport 机制与后续的写作、审稿阶段无缝衔接。

**一句话定位：** 从"一个研究问题"开始，到搜索→下载→精读→提取证据→形成经过验证的参考文献体系，直接用于写论文。

---

## 架构

```
┌────────────────────────────────────────────────────────────────┐
│                        文献收集流水线                             │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  全文精读层（PaperQA2）                                          │
│  ┌──────────────────────────────────────────────────────┐     │
│  │  PDF/Word/HTML → 分块 → 嵌入 → LLM重排序 → 证据摘要    │     │
│  │  每个结论带引用锚点 (pqac-xxxx)，可追溯到原文句子        │     │
│  └──────────────────────────────────────────────────────┘     │
│                         │                                       │
│                         ▼                                       │
│  输入层                    处理层                 输出层          │
│  ┌──────────┐   ┌──────────────────────┐   ┌─────────┐         │
│  │ Zotero   │──→│                      │   │         │         │
│  │ Obsidian │──→│  bibliography_agent   │──→│ 初步    │         │
│  │ 本地PDF  │──→│  (语料优先·缺漏补充)   │   │ 文献库  │         │
│  │ 手动输入 │──→│                      │   │         │         │
│  └──────────┘   └──────────────────────┘   └────┬────┘         │
│                                                 │              │
│  ┌──────────┐   ┌──────────────────────┐        │              │
│  │ S2       │   │                      │        │              │
│  │ OpenAlex │──→│  文献策略 Agent       │←───────┘              │
│  │ Crossref │   │  (4层递进检索)        │                      │
│  │ arXiv    │   │                      │                      │
│  └──────────┘   └──────────────────────┘                      │
│                         │                                       │
│                         ▼                                       │
│  ┌──────────────────────────────────────────┐                 │
│  │           source_verification_agent       │                 │
│  │           3层引用真实性核验                │                 │
│  │           Tier 0 API → Tier 1 DOI → Tier 2 人工          │
│  └──────────────────────────────────────────┘                 │
│                         │                                       │
│                         ▼                                       │
│  ┌──────────────────────────────────────────┐                 │
│  │           Material Passport              │                 │
│  │   literature_corpus[] + 验证状态          │                 │
│  └──────────────────────────────────────────┘                 │
│                         │                                       │
│                         ▼                                       │
│              传递给写作阶段 (academic-paper)                     │
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

---

## 核心能力

### 〇、文献搜索（Scholar MCP）

文献收集的第一步：从关键词出发，在 9 个学术数据库中并发搜索，找到相关论文。

```
你的研究关键词
    │
    ▼
Scholar MCP — 9源并发搜索
    ├─ Semantic Scholar（全学科）
    ├─ OpenAlex（全学科）
    ├─ Crossref（全学科 DOI 元数据）
    ├─ PubMed（生物医学）
    ├─ arXiv（物理/CS/数学）
    ├─ CORE（OA 全文库）
    ├─ Europe PMC（生命科学）
    ├─ DOAJ（OA 期刊目录）
    └─ dblp（计算机科学）
    │
    ▼
去重 + 4因子加权排序
    ├─ 查询相关度（0-40）
    ├─ 引用影响力（0-30）
    ├─ 来源质量（0-10）
    └─ 年份时效（0-15）
    │
    ▼
输出：论文列表 + DOI + 摘要
```

### 一、文献下载（paper-fetch）

拿到 DOI 后，通过 7 源回退链自动下载 PDF：

```
DOI 列表
    │
    ▼
paper-fetch — 7源回退链
    ├─ 1. Unpaywall（OA版本，全学科覆盖）
    ├─ 2. Semantic Scholar
    ├─ 3. arXiv
    ├─ 4. PubMed Central
    ├─ 5. bioRxiv / medRxiv
    ├─ 6. 出版商直链（机构模式）
    └─ 7. Sci-Hub 镜像（兜底）
    │
    ▼
references/papers/ — PDF 自动命名入库
```

**特性：** 零依赖纯 Python、批量 DOI 文件输入、已下载自动跳过、SSRF 防护 + %PDF 魔数校验、可选的 Cloudflare 绕过。

**安装位置：** `tools/paper-fetch/`，同时作为 Claude Code Skill 挂载到 `.claude/skills/paper-fetch/`。

### 二、PDF 全文读取与证据提取（PaperQA2）

这是 ScholarAI 文献板块最关键的能力——不只是知道论文的标题和摘要，而是**真正读完每篇论文的全文，从中提取出可以用于写作的具体证据**。

PaperQA2（v2026.3.18，ICLR 顶会发表，FutureHouse 出品，8.4k GitHub Stars）是目前科学文献 RAG 的金标准。其核心机制：

```
你的 PDF 论文
    │
    ▼
分块 (Chunking) — 按段落/章节切分
    │
    ▼
嵌入 (Embedding) — 将文本块转为向量
    │
    ▼
LLM 重排序 — 针对具体问题对文本块打分排序
    │
    ▼
上下文摘要 (RCS) — 将高分文本块压缩为精简摘要
    │
    ▼
答案生成 — 将最佳摘要注入 prompt → 生成带引用的答案
```

**关键特性：**

| 特性 | 说明 |
|------|------|
| 引用锚点 | 每个结论附带 `(pqac-abcd1234)` 格式的引用，可追溯到原文句子 |
| 冲突呈现 | 证据存在矛盾时同时报告双方，不做选择性忽略 |
| 不确定性声明 | 证据不足时输出 "I don't know"，而不是编造 |
| 多模态 | 支持读取 PDF 中的表格、图表、数学公式、非英文语言 |
| 本地部署 | 支持 llama.cpp / ollama 本地 LLM，论文数据不出本机 |
| 多格式 | PDF、Word (.docx)、Markdown、HTML、PowerPoint、纯文本 |

**与写作管道的集成：**

```
你的论文 PDF
    │
    ▼
PaperQA2 逐篇精读
    ├─ 提取：核心论点、关键论据、方法、局限
    ├─ 生成：结构化文献笔记（每篇一份）
    └─ 输出：证据摘要 + 引用锚点
    │
    ▼
存入 references/notes/（你审核确认）
    │
    ▼
ARS 写作 Agent 读取 → 准确引用到论文正文中
```

**注意：** PaperQA2 的定位是"读文献"而非"找文献"——你需要先有 PDF 文件。文献发现仍由 ARS 的检索能力负责。

### 三、文献发现与检索（ARS 4层递进）

系统采用 **4 层递进检索策略**，由 `literature_strategist_agent` 编排：

| 层级 | 方法 | 工具 | 适用场景 |
|------|------|------|----------|
| Layer 1 | 关键词布尔搜索 | 按学科自动选库 | 探索新领域，建立初始文献集 |
| Layer 2 | 后向引用链追溯 | 从核心论文追其参考文献 | 追溯学术脉络 |
| Layer 3 | 前向引用追踪 | Google Scholar / Scopus Cited by | 发现后续发展 |
| Layer 4 | 语义搜索 | Semantic Scholar / Connected Papers | 发现关键词未覆盖的相关研究 |

**学科数据库映射：** 系统根据你的论文学科自动选择数据库。例如教育学会选 ERIC + JSTOR，医学选 PubMed + Cochrane，社会科学选 SSRN + Web of Science。未匹配到的学科走通用通道（Google Scholar + Scopus）。

### 四、文献导入

支持 3 种导入方式：

#### Zotero（推荐）

```
你的 Zotero 库 → Better BibTeX 导出 JSON → zotero.py → Material Passport
```

**条件：** 需要安装 Zotero Better BibTeX 插件。导出后运行适配器脚本，自动提取作者、标题、年份、DOI、来源指针（`zotero://select/items/...`），保留你在 Zotero 中积累的全部文献管理成果。

**注意：** 适配器读的是 Zotero 导出的本地 JSON 文件，不会连接 Zotero Web API，你的文献数据不会离开本地。

#### Obsidian

```
Obsidian Vault 中的文献笔记 → YAML frontmatter 解析 → obsidian.py → Material Passport
```

支持两种惯例：BibTeX 风格的 YAML 字段（Convention A）和以文件名为 citekey 的简洁写法（Convention B）。

#### 本地 PDF 文件夹

```
文件夹中的 PDF → 按 {作者}_{年份}_{标题}.pdf 命名规则解析 → folder_scan.py → Material Passport
```

限制：仅支持拉丁字母文件名，不解析 PDF 正文内容。

### 五、语料优先·缺漏补充 流程

这是系统最核心的设计模式之一（v3.6.5+）：

```
你有现成文献
    │
    ▼
Step 0: 形状检查 — 验证必填字段完整
    │
    ▼
Step 1: 预筛选 — 用与外部检索相同的纳入/排除标准过滤
    │ (被筛掉的每一条都记录原因)
    ▼
Step 2: 缺口识别 — 找出你已有文献未覆盖的子主题
    │
    ▼
Step 3: 只补缺口 — 仅对未覆盖的子主题发起外部数据库检索
    │
    ▼
Step 4: 合并 — final = 你的预筛文献 ∪ 外部检索补充
```

**四条铁律：**
1. 语料和外部文献使用同一套筛选标准
2. 每条被跳过的语料文献必须记录原因，禁止无声跳过
3. 消费者 Agent 对语料只读，不得修改
4. 语料解析失败时不崩溃，优雅降级为纯外部检索模式

### 六、引用真实性验证

这是系统防幻觉的核心机制。**三层递进验证 + 四索引交叉核验：**

#### 三层递进

```
Tier 0: Semantic Scholar API 批量查证
        ├─ 标题 Levenshtein 相似度 ≥ 0.70
        ├─ 年份匹配
        └─ 100% 引用覆盖

Tier 1: DOI 解析
        ├─ 通过 doi.org 解析
        └─ 交叉比对标题/作者/期刊

Tier 2: WebSearch 人工抽查
        ├─ 覆盖 50% 的 Tier 0 未通过引用
        └─ 优先验证高权重引用
```

#### 四索引三角验证矩阵

每个引用在四个索引中交叉查询，生成污染信号：

| k 值 | 含义 | 标记 |
|------|------|------|
| k=0 | 四个索引均匹配 | 无标记，通过 |
| k=1 | 仅一个索引匹配 | `CONTAMINATED-COVERAGE-NOISE`（提醒） |
| k=2 | 两个索引缺失 | `CONTAMINATED-PARTIAL-UNMATCH`（警告） |
| k=3 | 三个索引缺失 | `CONTAMINATED-TRIANGULATION-UNMATCHED`（严重警告） |

#### 政策层

系统提供两种引用验证策略（在 Material Passport 中配置）：

- **`advisory`（默认）：** 所有标记仅作为提醒显示，不阻断输出
- **`strict`：** `lookup_verified == false` 的引用在格式化阶段被硬性拒绝

#### 已验证效果

- 一篇 1.5 万字论文中抓到 **15 个伪造引用 + 3 个统计错误**（ARS 官方示例）
- Zhao et al. (2026) 审计 250 万篇论文发现 2025 年单年 **14.7 万条幻觉引用**，bioRxiv→PMC 幻觉存活率 85.3%
- ARS 的引用核验直接对标并响应了这一发现

### 七、引用格式转换

支持 6 种引用格式互转：

| 格式 | 适用领域 |
|------|----------|
| APA 7.0 | 心理学、教育学、社会科学 |
| Chicago (Notes & Bibliography) | 历史学、艺术史、人文学科 |
| MLA 9th | 文学、语言、文化研究 |
| IEEE | 工程、计算机科学 |
| Vancouver | 医学、生命科学 |
| GB/T 7714 | 中文学位论文、中文期刊 |

对于美术/艺术论文，推荐使用 **Chicago（艺术史惯例）** 或 **GB/T 7714（中文学位论文要求）**。

---

## 中文文献：能力与缺口

### 现有能力

| 能力 | 状态 | 说明 |
|------|------|------|
| 中文引用格式 | ✅ 完整支持 | APA 7.0 中文引用指南 (`apa7_chinese_citation_guide.md`)，GB/T 7714 格式 |
| 数据库认知 | ⚠️ 仅在 prose 层面 | 故障恢复路径提及知网、华艺、台湾硕博论文库，但仅作为"应该去这里搜"的指引 |
| 双语文献比例策略 | ✅ 已定义 | 中英双语各 ≥30%；中文为主时中文 ≥50% |

### 实际缺口

| 缺口 | 严重程度 | 影响 |
|------|----------|------|
| 无 CNKI/知网 API | **高** | 无法程序化检索中文文献，只能手动在知网网页搜索后导入 |
| 无万方/维普支持 | **高** | 中文期刊论文的另两大来源完全缺失 |
| 四索引不覆盖中文 | **高** | 中文学位论文和期刊论文无法走引用核验流程 |
| `folder_scan.py` 拒绝 CJK 文件名 | **中** | 中文论文 PDF 无法通过文件夹扫描导入 |
| 无中文文献监控 | **中** | 无法设置知网/万方的新论文提醒 |

### 推荐的弥补策略

对于以中文文献为主的论文（如中国美术史、画论研究），建议采用以下混合方案：

**方案 A：Zotero 中转（推荐）**
```
1. 在知网/万方网页检索 → 导出题录到 Zotero
2. Zotero 中整理、去重、标注
3. Better BibTeX 导出 JSON → zotero.py 导入 ScholarAI
4. 在 background.md 中标注哪些文献已通过人工核验
```

**方案 B：手动补录**
```
1. 将核心中文文献的信息填入 references/prompt/background.md
2. 启动 ARS 时声明"以下文献已人工核验"
3. 英文补充文献走自动检索通道
```

---

## 使用指南

### 场景一：从零开始，需要系统帮你找文献

```bash
/ars-lit-review "你的研究主题"
```

系统会：
1. 自动选择适合你学科的数据库
2. 执行 4 层递进检索
3. 对找到的文献做引用真实性验证
4. 输出一份包含研究空白分析的文献综述报告

### 场景二：已有 Zotero 文献库，需要导入并补充

1. 在 Zotero 中：文件 → 导出 → 格式选 Better BibTeX → 导出 JSON
2. 将 JSON 文件放到 `references/` 目录
3. 运行适配器：
   ```bash
   python .claude/skills/academic-research-skills/scripts/adapters/zotero.py \
     --input references/zotero_export.json \
     --output references/passport.yaml
   ```
4. 在 Claude Code 中启动文献工作流，系统会自动识别 passport 中的现有文献，只补充缺口

### 场景三：已有论文初稿，需要验证引用是否真实

```bash
/ars-citation-check
```

系统会对参考文献列表中的每一条执行四索引交叉验证，输出一份标注了每一条引用可信度的报告。标记为 `FABRICATED` 的条目需要移除或替换。

### 场景四：手动补充特定文献

在 `references/prompt/background.md` 的"已有资料"部分列出你已知的核心文献。启动 ARS 时会走语料优先流程，你的文献会被预筛入最终文献集。

---

## 配置参考

### 环境变量

| 变量 | 用途 | 是否必填 |
|------|------|----------|
| `S2_API_KEY` | Semantic Scholar API 调用限额提升 | 否 |
| `OPENALEX_POLITE_EMAIL` | OpenAlex 礼貌池标识 | 推荐 |
| `CROSSREF_POLITE_EMAIL` | Crossref 礼貌池标识 | 推荐 |
| `ARS_CITATION_EXISTENCE` | 设为 `strict` 时伪造引用阻断输出 | 否 |
| `ARS_VERIFICATION_CACHE_PATH` | 自定义验证缓存路径 | 否 |

### 验证缓存

系统在 `~/.cache/ars/verification.db` 维护 SQLite 缓存，每条文献查一次管 90 天。同一篇文献在不同草稿版本中引用不会重复验证。


## 附录：关键文件路径

| 文件 | 说明 |
|------|------|
| **Scholar MCP — 9源搜索 + AI分析** | |
| `tools/Scholar-mcp/scholar_mcp_server.py` | MCP 服务器入口 |
| `.mcp.json` | MCP 服务器配置（重启 Claude Code 后自动激活） |
| [Scholar MCP GitHub](https://github.com/45645678a/Scholar-mcp) | 项目仓库 + 文档 |
| **paper-fetch — DOI→PDF 批量下载** | |
| `tools/paper-fetch/skills/paper-fetch/scripts/fetch.py` | 下载器脚本 |
| `.claude/skills/paper-fetch/SKILL.md` | Claude Code Skill 定义 |
| [paper-fetch GitHub](https://github.com/Agents365-ai/paper-fetch) | 项目仓库 + 文档 |
| **PaperQA2（独立 Python 包）** | |
| `pip show paper-qa` | PaperQA2 安装信息 |
| [PaperQA2 GitHub](https://github.com/Future-House/paper-qa) | 项目仓库 + 文档 |
| **ARS 文献模块** | |
| `deep-research/agents/bibliography_agent.md` | 文献编目 Agent — 语料优先流程 + 污染信号计算 |
| `deep-research/agents/source_verification_agent.md` | 来源验证 Agent — 三层递进核验 |
| `academic-paper/agents/literature_strategist_agent.md` | 文献策略 Agent — 4 层检索 + 学科数据库映射 |
| `deep-research/references/semantic_scholar_api_protocol.md` | Semantic Scholar API 协议 |
| `deep-research/references/openalex_api_protocol.md` | OpenAlex API 协议 |
| `deep-research/references/crossref_api_protocol.md` | Crossref API 协议 |
| `deep-research/references/arxiv_api_protocol.md` | arXiv API 协议 |
| `deep-research/references/failure_paths.md` | 故障恢复路径（含 F8 中文文献场景） |
| `shared/contracts/passport/literature_corpus_entry.schema.json` | Material Passport 文献条目 Schema |
| `scripts/adapters/zotero.py` | Zotero 导入适配器 |
| `scripts/adapters/obsidian.py` | Obsidian 导入适配器 |
| `scripts/adapters/folder_scan.py` | 本地 PDF 导入适配器 |
| `academic-paper/references/apa7_chinese_citation_guide.md` | APA 7.0 中文引用格式指南 |
