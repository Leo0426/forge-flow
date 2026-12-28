---
name: code-review
description: >
  对工作区、分支或指定 fixed point 之后的 diff 做双轴审查：Standards 检查正确性、仓库规则与结构质量，
  Spec 检查需求遗漏、错误实现和范围蔓延。收到已有评审意见时，逐条核实其适用性并按当前任务处理。
---

# 代码审查

用户贴出评审意见或指定 PR / MR 讨论，要求判断、回复或修正时，走[处理评审意见](REVIEW-FEEDBACK.md)。用户要求审查整个 diff 时，走下方双轴流程。若两项都需要，先处理指定意见，再在最终版本上执行完整审查。

Standards 与 Spec 是两个独立 Interface：一个回答“代码是否合格”，另一个回答“是否做对了用户要的事”；任何一轴都不能替另一轴背书。

全局架构分析由 `forgeflow:architecture` 承担。审查选定 diff 时，只报告该变更新引入或明显放大的架构问题。

## 核心原则

- 先固定范围，再看代码；review target 不能在审查过程中漂移。
- 仓库明确规则优先于通用 baseline；工具已经稳定检查的格式问题不重复报告。
- Standards 和 Spec 独立取证、独立报告，避免一轴的判断污染另一轴。
- Subagent findings 只是候选；主审查者必须回到 diff、规则或需求原文验证后才能报告。
- 只报告作者能采取行动的问题，给出位置、触发场景、影响和最小修复方向。
- 不把个人风格偏好、猜测性未来需求或既有无关问题包装成 finding。

## 使用流程

### 1. 固定审查范围

先固定 base 和 endpoint，再一次性捕获不可变 snapshot：

- **工作区变更**：base 为 `HEAD`，endpoint 为当前 working tree。用 `HEAD -> working tree` 的聚合 diff 表达 tracked 文件最终状态；staged / unstaged 分层只作为工作区说明，不能分别当成两个代码终点。用 `git ls-files --others --exclude-standard -z`（或等价的 `git status --untracked-files=all -z`）枚举非 ignored untracked leaf files，对每项做 `lstat` 并记录路径、类型和大小，再只把与用户目标或 tracked diff 相关的普通文本文件纳入 snapshot。
- **指定 fixed point**：先用 `git rev-parse <ref>` 验证并固定 base。若 endpoint 是 committed `HEAD`，只包含 commits；若 endpoint 是 current working tree，捕获 `base -> working tree` 聚合 diff和 untracked 内容。
- **分支或 PR**：解析并固定 merge-base。默认 endpoint 是 committed `HEAD`，记录 `<base>..HEAD` 的 commit 列表；只有用户要求包含 WIP 时才改用 working-tree endpoint。
- **用户提供的 diff**：以该内容为唯一代码 snapshot。

用户说“review since X”而工作区有改动时，必须明确说明 endpoint。意图无法从“commits / branch”或“current changes / WIP”等词判断时，只问这一项，不能静默遗漏或混入 WIP。没有显式 fixed point 时，不擅自猜一个远程分支；分支基线无法可靠发现时也只问这一项。

Untracked 文件先做边界筛选：`.env` / credential 等敏感名字、二进制、超大文件、symlink 和其他非普通文件不读取内容，也不跟随链接；把它们放入 excluded 清单并说明理由。Git 枚举出的新目录下普通 leaf files 仍逐项判断，不能因顶层目录未跟踪就整体漏掉。无法从用户目标判断某项是否应审时，只问这一个 scope 问题；不要绕过 Git 的非 ignored 文件集合做无界目录扫描。

在独立临时目录保存 snapshot：base、endpoint、聚合 tracked patch、included untracked 路径与内容、excluded untracked 清单、变更文件、commit 列表，以及 patch 和每个 included 文件的 SHA-256。两个审查轴都只接收同一个 snapshot 标识和内容，不能重新读取 live diff 作为审查目标。

上下文也必须与 endpoint 对齐：committed endpoint 的 tracked 文件通过 `git show <endpoint>:<path>` 或临时 detached worktree 读取，不能打开可能含 WIP 的 live 文件；working-tree endpoint 才读取 live tracked 内容。用户提供的静态 diff 如果需要仓库上下文，把实际读取的上下文文件和 hash 加入 snapshot，否则明确标记未验证。审查完成后删除临时目录或 worktree。

坏 ref、空 snapshot 或无法读取的输入在这里停止，不把范围问题留给后续 reviewer。

完成条件：base、endpoint 和 snapshot 指纹均已记录；后续两个轴使用同一份不可变审查内容。

### 2. 找到需求来源

按以下顺序寻找 Spec 证据：

1. 用户明确给出的 issue、PRD、设计、任务或验收标准。
2. Commit message 或 branch name 引用的本地 `.scratch/` issue / 已配置 tracker 条目。
3. 与 branch、feature 或变更路径匹配的 `docs/`、`.scratch/` 或计划文档。
4. 当前对话中已明确的目标和边界。

记录稳定的需求定位符：本地文档使用 `path:line`，tracker 使用 issue / criterion ID，对话使用 turn 或足以唯一定位的短摘录。找不到时不阻塞 Standards 审查；Spec 轴明确写“无可验证需求来源”，不把 reviewer 自己的偏好当成需求。

完成条件：Spec 轴获得固定需求来源，或明确标记 unavailable。

### 3. 找到 Standards 来源

先在与 endpoint 对齐的仓库内容中搜索所有规定代码写法的文件，再按路径与适用范围筛选。存在的 `CODING_STANDARDS.md` 和 `CONTRIBUTING.md` 必须列入来源清单，不能只读根级 Agent 指令；嵌套规则按受影响路径取用。读取与 diff 相关的仓库规则：

- `AGENTS.md`、`CLAUDE.md`、`CONTRIBUTING.md`、coding standards。
- `CONTEXT.md` 中的领域术语和不变量。
- 相关 `docs/adr/` 决策。
- 受影响区域的测试、lint、类型和安全规则。

同时读取 [REVIEW-BASELINE.md](REVIEW-BASELINE.md)。Baseline 是启发式下限，不覆盖仓库的显式选择；与仓库规则冲突时，以仓库规则为准并抑制对应 baseline finding。

完成条件：每条硬性 Standards finding 都能引用仓库规则或证明可观察的错误；每条 baseline finding 都明确标为 judgement call。

### 4. 独立执行两个轴

如果环境支持 subagent，把两个轴在同一轮并行委派到隔离上下文，并等待两份报告返回后再聚合；否则顺序执行，但分别记笔记，不允许互相改写结论。

#### Standards 轴

检查：

- 正确性、边界、异常路径、并发、资源和安全问题。
- 与仓库规则、CONTEXT、ADR 和公共 Interface 契约的冲突。
- 当前变更新引入的重复、浅模块、泄漏、特例爆炸和测试实现耦合。
- `REVIEW-BASELINE.md` 中适用于本 diff 的 smells。

每个候选包含：文件与行、触发输入或场景、可观察影响、证据来源和最小修复方向。

#### Spec 轴

逐项对照需求来源，检查：

- 明确要求但遗漏或只实现一部分的行为。
- 看似实现但在边界、异常或交互上做错的行为。
- 未被要求且增加风险、接口或维护成本的范围蔓延。
- 验收标准没有相应验证证据的部分。

每个候选引用需求原文，并指出 diff 中对应实现或缺失位置。没有 Spec 来源时跳过本轴，不自行发明。

完成条件：两个轴都遍历了完整 diff；Spec unavailable 时已有明确记录。

### 5. 验证 findings

聚合前重新计算 live target 的聚合 patch、untracked scope manifest 与 included 文件指纹。若它相对 snapshot 漂移，丢弃两个轴的旧结论，重新固定 snapshot 并完整重跑两轴；不能把不同版本的 findings 拼在一起。用户提供的静态 diff 不需要这项 live-worktree 检查。

主审查者逐项回看原始证据：

- 行号和代码是否仍在最终 diff 中。
- 触发路径是否真实可达，而不是纯理论可能。
- 仓库规则是否真的适用于该路径。
- Spec 原文是否支持该判断。
- 是否已由工具稳定拦截，或只是无行动价值的风格偏好。

可以用窄测试、静态检查或最小复现验证高风险候选，但审查请求本身不授权修改代码。无法验证的候选删除，或降为明确标注不确定性的 suggestion。

完成条件：最终报告中的每个 finding 都经过主审查者复核。

### 6. 分轴报告

严重程度：

| 等级 | 条件 | 处理 |
| --- | --- | --- |
| blocking | 会造成错误、安全/数据风险、破坏明确契约，或未满足关键需求 | 合并前处理 |
| suggestion | 有具体维护收益但不改变当前正确性或需求成立性 | 由作者判断 |

先按文件和行号列 findings，再写摘要。Standards 与 Spec 分开计数、分开指出最严重问题；不要把两轴合并成一个总优先级。

没有 finding 时明确写“未发现可操作问题”，同时列出未验证内容或剩余风险。

## 输出格式

```text
审查范围：
- target: <base -> committed HEAD / base -> working tree / supplied diff>
- snapshot: <fingerprint>
- untracked: included <...> / excluded <... + reason>
- files: ...
- spec source: <path / issue / conversation / unavailable>
- standards sources: ...

Standards：
- [blocking|suggestion] <file:line> <标题>
  场景：...
  影响：...
  证据：<rule / contract / baseline judgement>
  修复方向：...

Spec：
- [blocking|suggestion] <file:line 或需求位置> <标题>
  需求：<source locator>
  差距：...
  修复方向：...

摘要：
- Standards: blocking N，suggestion M，最严重：...
- Spec: blocking N，suggestion M，最严重：... / unavailable
- 未验证与剩余风险：...
```

## 禁止行为

- 范围未固定就开始审查，或在中途悄悄扩大 diff。
- 只看测试是否通过，不检查实现路径和需求符合度。
- 用通用 baseline 推翻仓库明确约定。
- 把 baseline smell 写成必然错误。
- 报告纯命名风格、格式或注释偏好等 linter/formatter 职责；会隐藏领域行为或契约的语义命名问题仍可报告。
- 把整个代码库的旧问题归咎于当前 diff。
- 原样转发 subagent finding 而不复核。
- 因 Spec 缺失就跳过 Standards，或用 Standards 通过推断 Spec 通过。
- 未经用户要求直接修改发现的问题。

## 一句话原则

固定同一份 diff，分别证明代码是否合格、需求是否实现，再只交付经复核的可操作 finding。
