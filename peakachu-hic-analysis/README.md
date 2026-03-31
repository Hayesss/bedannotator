# Peakachu Hi-C Analysis Skill

`peakachu-hic-analysis` 是一个面向 Codex/智能代理的 Hi-C 数据分析 skill，核心目标是把 [Peakachu](https://github.com/tariks/peakachu) 项目里的关键工作流整理成可复用、可触发、可执行的知识包，便于后续在 `.cool` / `.hic` 数据、BEDPE 训练集、模型训练、全基因组打分与 loop 汇总等任务中直接调用。

本 skill 不是 Peakachu 软件本体，也不替代原始算法实现；它更像是一个“操作指南 + 决策框架 + 命令模板”的封装层。适合以下场景：

- 你希望基于 Peakachu 为 Hi-C 或 Micro-C 数据做 chromatin loop calling。
- 你需要让代理理解 Peakachu 的输入输出、关键参数和常见陷阱。
- 你想把 Peakachu 的训练、打分、pooling 和报告步骤标准化。
- 你想让后续使用者只需一句话就能触发一套 Hi-C 分析工作流。

## 1. Skill 定位

Peakachu 是一个基于 Random Forest 的监督学习框架，用于从全基因组染色质互作矩阵中预测 chromatin loops。根据项目 README，它支持：

- 使用 `.cool` 或 `.hic` 格式的 contact map。
- 使用 BEDPE 格式的正样本集合进行模型训练。
- 按染色体训练模型。
- 对单条染色体或全基因组进行像素级打分。
- 对打分结果进行 pooling，得到非冗余 loop 集合。
- 根据样本的 intra-chromosomal read depth 选择预训练模型。

这个 skill 将这些能力转写成另一类代理更容易消费的结构化说明。

## 2. 目录结构

```text
peakachu-hic-analysis/
├── SKILL.md
├── README.md
├── agents/
│   └── openai.yaml
└── references/
    ├── peakachu-command-recipes.md
    └── peakachu-workflow.md
```

各文件作用如下：

- `SKILL.md`
  - 面向代理本身的主说明文件。
  - 定义 skill 名称、触发条件、工作流、常见任务和输出风格。
- `agents/openai.yaml`
  - 面向 UI/调用层的元数据。
  - 提供展示名称、简短描述和默认调用提示词。
- `references/peakachu-workflow.md`
  - 解释 Peakachu 的核心流程、适用时机、输入检查项和风险点。
- `references/peakachu-command-recipes.md`
  - 收纳安装、训练、单染色体打分、全基因组打分、depth 估算与 pooling 的命令模板。
- `README.md`
  - 面向人类维护者或团队成员的详细说明文档。

## 3. 触发逻辑设计

这个 skill 的触发描述集中写在 `SKILL.md` 的 YAML frontmatter 中。为了提高命中率，我把触发范围设计为以下几类任务：

- Peakachu-based Hi-C / Micro-C loop analysis
- `.cool` / `.hic` contact map 处理
- BEDPE 正样本训练集
- Peakachu 模型训练
- `score_chromosome`
- `score_genome`
- `depth`
- `pool`
- Hi-C loop calling 工作流文档编写与执行规划

这样做的目的，是让代理既能在“我要跑 Peakachu”这种显式需求里触发，也能在“帮我分析 Hi-C loop calling 流程”“我有个 `.cool` 文件和 BEDPE，怎么训练模型”这类隐式需求中自动命中。

## 4. 工作流设计原则

### 4.1 先确认输入，再生成命令

Skill 会先提醒代理检查几个关键前提：

- contact map 是 `.cool` 还是 `.hic`
- 分辨率是多少，例如 5 kb、10 kb、25 kb
- 是否使用 Cooler 中的权重列，还是明确使用原始计数
- 是否拥有 BEDPE 正样本
- 是否已经有 `.pkl` 模型
- 输出目录、阈值和最终交付格式是什么

这是因为 Peakachu 对分辨率、染色体命名、训练样本和模型匹配较敏感。如果代理跳过这些确认，很容易输出不可执行甚至错误的命令。

### 4.2 将复杂细节下沉到 references

为了遵循 skill-creator 的“渐进披露”原则，`SKILL.md` 保持为高密度导航文件，不塞太多长篇解释。更长的技术说明被下沉到了：

- `references/peakachu-workflow.md`
- `references/peakachu-command-recipes.md`

这样一来，skill 在触发时不会一开始就占满上下文窗口，但真正执行时仍然能按需加载细节。

### 4.3 优先给出可复现输出

Skill 在 `Output Style` 中要求代理生成的结果尽量统一成这五部分：

1. Goal and inputs
2. Exact commands with placeholders resolved
3. Expected outputs
4. Validation checks
5. Risks or assumptions

这对计算生物学工作流尤其重要，因为多数问题并不是“有没有命令”，而是“这条命令在我的样本和参数下是否可复现、可审计、可解释”。

## 5. 关键内容说明

### 5.1 `SKILL.md`

`SKILL.md` 是整个 skill 的核心，主要包括：

- 明确的触发描述
- Quick Start
- Workflow Decision Tree
- Required Inputs
- Execution Rules
- Common Tasks
- Pitfalls To Check
- Resources
- Output Style

其中最重要的设计点有两个：

- 把“训练自定义模型”和“使用预训练模型”分成两个入口
- 强制代理在最终报告中写明分辨率、归一化方式、模型来源和阈值

这能显著降低 Hi-C 工作流里常见的“参数不自知漂移”问题。

### 5.2 `peakachu-workflow.md`

这个参考文档主要承担“为什么这样做”的解释职责，包括：

- Peakachu 支持的核心命令族
- 自定义训练与预训练模型的选择建议
- 阈值和 pooling 的使用思路
- 常见失败模式
- 推荐报告字段

文档中特别强调了几类高频错误：

- 数据分辨率和模型不匹配
- BEDPE 与 contact map 使用不同 genome assembly
- `chr1` / `1` 这类染色体命名不一致
- 把 score 输出误当成最终 loops，而没有先做 pooling

### 5.3 `peakachu-command-recipes.md`

这是一个命令模板集合，当前包含：

- 环境安装
- 子命令帮助查看
- `train`
- `score_chromosome`
- `score_genome`
- `depth`
- `pool`
- 示例报告片段

这里特地保留了占位符，例如 `<resolution_bp>`、`<contact_map.cool_or_hic>`、`<model.pkl>`，是为了让代理在真正执行前必须完成参数替换，而不是直接复制一段看似正确、实际不可运行的命令。

同时我在 `score_genome` 处加了一个谨慎说明：如果本地 CLI 帮助显示的参数名与模板不同，应以本地已安装版本为准。这是为了兼容 Peakachu 版本差异，降低文档与环境脱节风险。

## 6. 为什么仍然保留 README

按照 `skill-creator` 的通用建议，skill 通常不鼓励额外创建 `README.md`，因为技能本身最好尽量轻量、面向机器。但这次你的需求明确要求“撰写详细的 README.md 文档”，因此我保留了这一文件，并把它定位为：

- 面向人类维护者的说明书
- skill 设计意图的解释层
- 团队交接文档

也就是说：

- `SKILL.md` 面向代理执行
- `README.md` 面向人类理解与维护

这两者职责分离，不会彼此替代。

## 7. 适合后续扩展的方向

如果你后面希望把这个 skill 做得更“能跑”，可以继续扩展下面几类资源：

- `scripts/`
  - 自动检查输入文件存在性和格式
  - 自动生成 Peakachu 命令行
  - 自动汇总 loop calling 输出为标准报告
- `references/`
  - 增加 `.cool` 与 `.hic` 数据准备说明
  - 增加 BEDPE 格式规范与示例
  - 增加不同分辨率下的分析建议
- `assets/`
  - 提供报告模板
  - 提供 Jupyter notebook 模板
  - 提供结果目录结构模板

如果后续你准备把它发展成实验室内部使用的规范 skill，我建议下一版优先加入：

- 输入数据检查脚本
- 常见报错排查手册
- 预训练模型选择速查表
- 可视化结果导出模板

## 8. 参考来源

本 skill 主要依据以下公开资料整理：

- Peakachu GitHub 仓库: [https://github.com/tariks/peakachu](https://github.com/tariks/peakachu)
- Peakachu PyPI 页面: [https://pypi.org/project/peakachu/](https://pypi.org/project/peakachu/)
- 论文: Salameh TJ, Wang X, Song F, et al. *A supervised learning framework for chromatin loop detection in genome-wide contact maps*. Nat Commun 11, 3428 (2020). DOI: [https://doi.org/10.1038/s41467-020-17239-9](https://doi.org/10.1038/s41467-020-17239-9)

## 9. 使用示例

后续你可以像下面这样调用这个 skill：

```text
Use $peakachu-hic-analysis to plan a Peakachu workflow for a 10 kb GM12878 Hi-C .cool file and a BEDPE positive set.
```

或者：

```text
Use $peakachu-hic-analysis to help me choose a pretrained Peakachu model for a Micro-C sample and produce score_genome plus pool commands.
```

## 10. 总结

这个 skill 已经把 Peakachu 的核心 Hi-C 分析路径抽象成了一个适合代理复用的知识模块，重点覆盖了：

- 任务触发
- 输入检查
- 工作流分流
- 命令模板
- 结果报告
- 常见风险提示

如果你愿意，我下一步还可以继续帮你把它增强成“可执行版”，例如补上 `scripts/`，让代理不仅会解释，还能自动生成标准化分析命令或批处理模板。
