# ScholarAI - 多论文 AI 辅助写作环境

## 项目配置

- 写作语言：中文（可按论文切换）
- 默认引用格式：GB/T 7714（可按论文切换）
- 支持同时进行多篇论文，每篇独立隔离

## 已安装工具栈

### PaperQA2 v2026.3.18 — PDF 全文读取与证据提取
8.4k⭐，ICLR 顶会发表。读取本地 PDF → 提取证据 → 带引用锚点的答案。
```bash
python scripts/query_papers.py add references/papers/     # 索引
python scripts/query_papers.py ask "你的问题"              # 查询
python scripts/query_papers.py list                        # 列表
```

### ARS v3.13.0 — 论文写作流水线（4 个核心技能）
- `deep-research` — 文献深度调研（13 Agent）
- `academic-paper` — 论文撰写（12 Agent）
- `academic-paper-reviewer` — 同行评审（7 Agent）
- `academic-pipeline` — 10 阶段全流程编排

### Sisyphus Academica — 质量闸门（17 个技能）
- 6 新颖性引擎：assumption-excavator, contrarian, counterfactual-generator, cross-pollinator, heretic, paradox-sifter
- 10 审稿人人格：competitor, dreamer, empiricist, ethicist, historian, methodologist, pragmatist, skeptic, student, theorist
- 1 人性化工具：skill-academic-humanizer

### ARS 可用命令（16 个）
`/ars-plan` `/ars-lit-review` `/ars-3w` `/ars-outline` `/ars-abstract` `/ars-full` `/ars-reviewer` `/ars-revision` `/ars-revision-coach` `/ars-rebuttal-audit` `/ars-citation-check` `/ars-format-convert` `/ars-disclosure` `/ars-cache-invalidate` `/ars-mark-read` `/ars-unmark-read`

---

## 多论文架构（核心）

```
ScholarAI/
├── references/papers/        ← [共享] 所有论文的 PDF 文献库
├── references/notes/         ← [共享] 跨论文通用的文献笔记
├── scripts/                  ← [共享] 工具脚本
│
├── papers/                   ← [隔离] 每篇论文独立目录
│   ├── _template/            ← 新论文模板
│   ├── xuwei-bimo/           ← 论文1：徐渭笔墨语言
│   │   ├── background.md     ← 该论文的背景信息
│   │   ├── notes/            ← 该论文专属的文献笔记
│   │   ├── drafts/           ← 章节草稿
│   │   └── final/            ← 终稿
│   │
│   └── your-second-paper/    ← 论文2（新建）
│       ├── background.md
│       ├── notes/
│       ├── drafts/
│       └── final/
│
├── .claude/                  ← [共享] 技能和命令
└── CLAUDE.md                 ← [共享] 本文件
```

**隔离原则：**
- `references/papers/` 是共享的 PDF 库，所有论文共用——同一篇参考文献不需要为不同论文重复下载
- `papers/<论文名>/` 下的一切是该论文专属的，与其他论文互不干扰
- `references/notes/` 放跨论文通用的文献笔记（如某位画家的通用技法特征），某篇论文特有的笔记放 `papers/<论文名>/notes/`

---

## 开始新论文

用户说"我要写一篇关于 XXX 的新论文"时：

1. 在 `papers/` 下创建以论文主题命名的目录（英文缩写或拼音，如 `shanshui-yijing`）
2. 从 `papers/_template/` 复制 `background.md` 到新目录
3. 和用户讨论填写 background.md
4. 后续该论文的所有草稿、笔记、终稿都写在这个目录下

## 写作时的标准流程

```
收到写作任务，先确定当前是哪篇论文（检查 papers/ 下的目录）
  │
  ├─ 1. 读 papers/<当前论文>/background.md — 获取论文主题和参数
  ├─ 2. 读 papers/<当前论文>/notes/*.md — 该论文专属的文献笔记
  ├─ 3. 查 references/notes/*.md — 跨论文通用的文献笔记
  ├─ 4. 如需补充证据 → python scripts/query_papers.py ask "问题"
  ├─ 5. 如需精确引用 → Read 工具直接读 PDF 对应页面
  └─ 6. 草稿写入 papers/<当前论文>/drafts/
```

## 论文结构（美术/艺术方向）

- 绪论（研究背景、问题、意义）
- 文献综述（艺术史脉络、前人研究）
- 正文（形式分析、风格研究、比较分析、理论阐释）
- 结论
