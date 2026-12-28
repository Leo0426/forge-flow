# ForgeFlow

面向个人开发者的 AI 协作软件工程框架。将需求澄清、设计、实现、审查、发布和维护整理成可调用的工作流程，通过 Claude Code 与 Codex 插件分发。

**34 个 Skill · 中文说明与显示名称 · 双平台分发**

[快速开始](#快速开始) · [选择工作流程](#选择工作流程) · [能力索引](#能力索引) · [更新](#更新) · [开发与验证](#开发与验证)

## 快速开始

### 1. 安装插件

**Claude Code**：在对话中执行，安装后跨会话生效。

```text
/plugin marketplace add Leo0426/forge-flow
/plugin install forgeflow@forgeflow
```

**Codex**：在终端执行，安装后启动一个新任务。

```bash
codex plugin marketplace add Leo0426/forge-flow
codex plugin add forgeflow@forgeflow
codex plugin list
```

在线安装无需克隆仓库或运行构建脚本。需要固定 Codex 版本时，首次添加 marketplace 可使用 `codex plugin marketplace add Leo0426/forge-flow --ref vX.Y.Z`；将占位符替换为已有版本标签。

### 2. 初始化目标项目

在你希望使用 ForgeFlow 的项目中调用配置 Skill：

| 平台 | 调用 |
| --- | --- |
| Claude Code | `/forgeflow:setup-forgeflow` |
| Codex | `$forgeflow:setup-forgeflow` |

它会检查项目已有约定，配置任务管理、领域文档和 Agent 运行时协议。默认使用本地 Markdown 工单；已有外部 tracker 时按项目配置核验能力。已有 ForgeFlow 配置的项目也使用此入口升级，保留仓库定制。

### 3. 描述当前任务

不确定从哪里开始时，调用 `/forgeflow:ask-forgeflow`（Claude Code）或 `$forgeflow:ask-forgeflow`（Codex），附上当前问题。例如：

```text
我有一个个人记账工具的想法，想先验证是否值得做。应该从哪个流程开始？
```

日常调用只使用 Skill 名，不带 `engineering/` 等分类目录。Codex 也可以输入 `$` 或通过 `/skills` 选择能力。

## 选择工作流程

按当前问题选择入口；每一步的产物可以交给下一步使用。

| 当前情境 | 建议路径 |
| --- | --- |
| 想法尚未验证 | `discovery` → `to-spec` → `to-tickets` |
| 设计存在分歧 | `decision-forge`，按需使用 `research`、`prototype`、`domain-modeling` |
| 已有明确需求或任务 | `implement` → `coding-with-tdd` → `code-review` |
| 已有规格和工单，想知道能否开工 | `review-spec` 逐项核对验收覆盖、矛盾和依赖 |
| 已有规格和配套工单，要并行交付整份规格 | `implement-spec` 在独立工作树中分票实现，在集成分支统一验证与审查 |
| 工单已经开做，需求或约束有变化 | `to-tickets` 评估哪些验收需要重做，调整受影响的工单和依赖后恢复实施 |
| 遇到 bug | `diagnose-bugs` → `coding-with-tdd` → `code-review` |
| 收到 PR 或 MR 评审意见 | 将评论交给 `code-review`，核对当前版本并逐条处理 |
| 工作超出一次会话 | `map-decisions`；中途使用 `handoff` 交接 |
| 代码准备交付 | `git-commit` → `pr` → `release` |
| 发布后维护与改进 | `operate`、`repo-health`、`retro` → `feedback-to-roadmap` |

## 能力索引

以下链接指向唯一维护源 `skills/`。分类用于组织仓库；两个平台的调用标识保持一致，前缀分别为 `/forgeflow:` 与 `$forgeflow:`。

### decision

| Skill | 说明 |
| --- | --- |
| [`decision/decision-forge`](skills/decision/decision-forge/SKILL.md) | 推进复杂设计与工程决策收敛，把模糊想法变成可执行、可追溯的工程决策 |
| [`decision/domain-modeling`](skills/decision/domain-modeling/SKILL.md) | 构建并锐化项目领域模型，维护 CONTEXT.md 术语表并克制地记录 ADR |
| [`decision/to-questionnaire`](skills/decision/to-questionnaire/SKILL.md) | 把决策中的外部知识缺口整理成面向单一知情人的异步问卷 |

### engineering

| Skill | 说明 |
| --- | --- |
| [`engineering/coding-with-tdd`](skills/engineering/coding-with-tdd/SKILL.md) | 红绿重构循环实现功能或修复 bug，通过公共接口验证行为 |
| [`engineering/architecture`](skills/engineering/architecture/SKILL.md) | 用前后对照图和调用证据展示重构候选，比较选定模块的接口设计 |
| [`engineering/code-review`](skills/engineering/code-review/SKILL.md) | 审查固定 diff 的质量与需求符合度，或核实收到的评审意见并逐条处理 |
| [`engineering/implement`](skills/engineering/implement/SKILL.md) | 从 PRD 或 agent-ready tasks 按依赖推进实现、验证和双轴审查 |
| [`engineering/implement-spec`](skills/engineering/implement-spec/SKILL.md) | 将已拆票的整份规格分配到独立工作树，在同一集成分支验证和审查 |
| [`engineering/map-code`](skills/engineering/map-code/SKILL.md) | 上升一层抽象，给出当前代码区域的系统地图：相关模块、调用者、依赖方向 |
| [`engineering/git-commit`](skills/engineering/git-commit/SKILL.md) | 从当前变更中提炼最小一致性提交，生成高质量 git commit |
| [`engineering/pr`](skills/engineering/pr/SKILL.md) | 编写 GitHub PR 或 GitLab MR 标题与正文，说明行为变化、验证证据、影响与回滚 |
| [`engineering/research`](skills/engineering/research/SKILL.md) | 委派后台 agent 针对一手来源调研问题，结论沉淀为带引用的 markdown |
| [`engineering/prototype`](skills/engineering/prototype/SKILL.md) | 构建一次性原型回答设计问题：逻辑用终端状态机，UI 用多变体切换 |
| [`engineering/wizard`](skills/engineering/wizard/SKILL.md) | 为仅剩人工操作的凭据、第三方配置或一次性切换流程生成安全交互式 Bash 向导 |

### governance

| Skill | 说明 |
| --- | --- |
| [`governance/to-tickets`](skills/governance/to-tickets/SKILL.md) | 将规格拆成可独立验证的工单，实施中范围变化时重排受影响的工作 |
| [`governance/diagnose-bugs`](skills/governance/diagnose-bugs/SKILL.md) | 从可重复的故障定位原因并验证修复，支持用户在自己设备上复现和复测 |
| [`governance/repo-health`](skills/governance/repo-health/SKILL.md) | 检查仓库健康度：ownership、依赖、安全、架构漂移、测试质量 |
| [`governance/retro`](skills/governance/retro/SKILL.md) | 从真实 Agent 会话提炼导航、质量检查、规范和工具改进 |
| [`governance/review-spec`](skills/governance/review-spec/SKILL.md) | 开工前核对规格、计划、工单的双向覆盖与冲突，列出可开工范围 |
| [`governance/triage`](skills/governance/triage/SKILL.md) | 通过分诊角色状态机推进 issue 和外部 PR：分类、验证、撰写 agent brief |
| [`governance/map-decisions`](skills/governance/map-decisions/SKILL.md) | 把超出单 session 的大块工作规划成调查型 tickets 地图，逐个解决直到路线清晰 |

### operations

| Skill | 说明 |
| --- | --- |
| [`operations/release`](skills/operations/release/SKILL.md) | 发布前验收、版本说明、回滚计划及发布后验证，按实发行为同步已有规格 |
| [`operations/operate`](skills/operations/operate/SKILL.md) | 管理运行维护生命周期：observability、runbook、incident intake、维护节奏 |

### product

| Skill | 说明 |
| --- | --- |
| [`product/discovery`](skills/product/discovery/SKILL.md) | 在进入 PRD 前验证问题、用户、替代方案和 MVP 成功指标 |
| [`product/to-spec`](skills/product/to-spec/SKILL.md) | 整理含验收条件与测试入口的轻量规格，标明对已有行为的增改删 |
| [`product/feedback-to-roadmap`](skills/product/feedback-to-roadmap/SKILL.md) | 将发布后反馈、数据和复盘结论整理成下一轮 roadmap |

### misc

| Skill | 说明 |
| --- | --- |
| [`misc/setup-forgeflow`](skills/misc/setup-forgeflow/SKILL.md) | 首次初始化或升级已有 ForgeFlow 运行时协议，保留仓库定制 |
| [`misc/writing-for-agents`](skills/misc/writing-for-agents/SKILL.md) | 在非 ForgeFlow 源仓库中设计、审查和精简 Agent 会消费的文档 |
| [`misc/maintain-forgeflow-skill`](skills/misc/maintain-forgeflow-skill/SKILL.md) | 在 ForgeFlow 源仓库中创建、编辑、审查、精简、注册并验证双平台 Agent Skills |
| [`misc/terse-communication`](skills/misc/terse-communication/SKILL.md) | 中英双语极简沟通模式，压缩冗余，保留技术准确性 |
| [`misc/handoff`](skills/misc/handoff/SKILL.md) | 把当前对话压缩成交接文档，供下一个 agent 会话接手 |
| [`misc/teach`](skills/misc/teach/SKILL.md) | 按实际学习目标生成带练习的 HTML 短课，依据学习记录跨会话续学 |
| [`misc/resolving-merge-conflicts`](skills/misc/resolving-merge-conflicts/SKILL.md) | 基于一手来源解决进行中的 git merge/rebase 冲突 |
| [`misc/ask-forgeflow`](skills/misc/ask-forgeflow/SKILL.md) | 询问当前情境该用哪个 Skill 或执行路径，ForgeFlow 全部 Skills 之上的路由器 |

<details>
<summary>展开全部显式调用名（Codex；Claude Code 将开头的 $ 换成 /）</summary>

```text
$forgeflow:setup-forgeflow      → 首次初始化或升级已有仓库运行时协议
$forgeflow:decision-forge       → 决策收敛
$forgeflow:domain-modeling      → 领域建模
$forgeflow:to-questionnaire     → 生成异步决策问卷
$forgeflow:coding-with-tdd      → TDD 红绿重构
$forgeflow:implement            → 按任务依赖实现、验证和审查
$forgeflow:implement-spec       → 在独立工作树分票实现整份规格，集成审查
$forgeflow:architecture         → 架构改进
$forgeflow:code-review          → 审查 diff 或处理已有评审意见
$forgeflow:map-code             → 绘制模块、调用者和依赖关系
$forgeflow:git-commit           → 语义化 commit
$forgeflow:pr                   → 编写 PR 标题、正文与验证证据
$forgeflow:retro                → 复盘 Agent 会话并改进协作环境
$forgeflow:research             → 一手来源调研
$forgeflow:prototype            → 一次性原型
$forgeflow:wizard               → 仅剩人工步骤的安全交互向导
$forgeflow:to-tickets           → 将规格拆成可独立验收的工单
$forgeflow:review-spec          → 开工前核对规格与工单覆盖
$forgeflow:diagnose-bugs        → 复现故障、定位根因并验证修复
$forgeflow:repo-health          → 仓库健康检查
$forgeflow:triage               → issue/PR 分诊
$forgeflow:map-decisions        → 绘制待决问题与依赖，逐项记录结论
$forgeflow:release              → 发布管理
$forgeflow:operate              → 运维管理
$forgeflow:discovery            → 问题验证
$forgeflow:to-spec              → 编写轻量需求规格
$forgeflow:feedback-to-roadmap  → 反馈转 roadmap
$forgeflow:terse-communication  → 极简沟通模式
$forgeflow:writing-for-agents   → 编写 Agent 消费的文档
$forgeflow:maintain-forgeflow-skill → 创建、维护并验证 ForgeFlow Skill 包
$forgeflow:handoff              → 会话交接文档
$forgeflow:teach                → 跨会话学习、练习与反馈
$forgeflow:resolving-merge-conflicts → 解决 merge/rebase 冲突
$forgeflow:ask-forgeflow        → skill 路由器
```

</details>

## 更新

更新前可查看 [变更日志](CHANGELOG.md)；版本标签使用 `vX.Y.Z`。

**Claude Code**：

```text
/plugin marketplace update forgeflow
/plugin update forgeflow@forgeflow
```

**Codex**：

```bash
codex plugin marketplace upgrade forgeflow
codex plugin add forgeflow@forgeflow
```

更新后启动一个新的 Codex 任务。使用 `--ref` 固定版本时，需移除旧 marketplace，再以新标签重新添加，才会切换版本。

**升级项目配置**：插件更新不会自动修改项目里的 `docs/agents/` 或自定义配置路径。在目标项目运行 `setup-forgeflow`，要求“升级已有运行时协议”。它会保留路径、标签映射和领域布局，核验已有工单的归属、依赖及认领。详见[升级协议](skills/misc/setup-forgeflow/UPGRADE.md)。

## 开发与验证

环境要求：Python 3、Bash，以及支持 PTY 的 POSIX 系统。当前验证覆盖 Python 3.9 与 3.12；平台能力缺失会使门禁失败。

只编辑 `skills/<bucket>/<name>/` 中的维护源，随后重建发行物并运行检查：

```bash
python3 tools/build_plugins.py
python3 tools/verify.py
```

构建先在临时目录生成并校验双端入口，再替换输出；生成失败保留旧包，常规替换失败尝试恢复旧输出。验证覆盖注册、内容同步、发现入口、Bash 语法及回归测试，允许工作区存在未提交变更。添加能力还需遵循 [Skill 检查清单](CLAUDE.md)。

### 本地试用

Claude Code 临时加载本次构建，只在当前会话生效：

```bash
claude --plugin-dir ./build/plugins/claude-code/forgeflow
```

Codex 使用独立的本地 marketplace：

```bash
codex plugin marketplace add ./build/plugins/codex
codex plugin add forgeflow@forgeflow-local
```

修改后重新构建；Claude Code 重启临时加载会话，Codex 重新执行本地插件安装并启动新任务。

### 发布版本

先提交功能和文档改动，确保工作区干净，再运行：

```bash
python3 tools/release.py minor --dry-run   # 预检并预览下一版本
python3 tools/release.py minor             # 更新版本、归档日志、构建、创建提交和标签
```

`patch` 用于修复版本，`minor` 用于新增能力。发布脚本运行统一门禁，校验版本递增及标签冲突，同步双端版本与发行物；优先归档人工整理的 `Unreleased`，为空时使用上次标签以来的提交记录。默认仅创建本地提交和标签；需要推送到 `origin` 时显式添加 `--push`。

## 项目结构与维护边界

```text
skills/<bucket>/<name>/           Skill 维护源与调用元数据
.claude-plugin/                  Claude Code 插件与 marketplace 清单
.agents/plugins/marketplace.json Codex 在线 marketplace 清单
plugins/forgeflow/               已提交的 Codex 发行包（构建生成）
build/plugins/                   本地试用产物（不提交）
meta/                            设计思路与工程方法论
CONTEXT.md                       领域语言与概念模型
CHANGELOG.md                     版本变更记录
tools/                           构建、验证、测试与发布脚本
```

设计依据见[核心思路](meta/PHILOSOPHY.md)与[工程方法论](meta/METHODOLOGY.md)。

## 鸣谢与许可

感谢 [mattpocock/skills](https://github.com/mattpocock/skills) 对工程工作方式的整理。实质性改编的第三方内容及对应许可见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

本项目采用 [MIT 许可证](LICENSE)。
