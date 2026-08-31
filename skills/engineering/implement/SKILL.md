---
name: implement
description: >
  从 PRD、任务清单或 agent-ready issue 实现一组已明确的工作。锁定范围、按依赖推进
  vertical slices、持续验证并在交付前完成 code review；只由用户显式启动。
disable-model-invocation: true
---

# Implement

把已经明确的工程输入推进成经过验证、可以交付的代码。这个 skill 负责编排实现，不重新做 Discovery，也不替代 `forgeflow:coding-with-tdd`、`forgeflow:code-review` 或 `forgeflow:git-commit` 各自的判断。

## 核心原则

- 输入是唯一范围源：PRD、任务文档、issue 和当前明确指令冲突时，先指出冲突再继续。
- 把任务视为带依赖关系的图，而不是机械顺序列表；每次只领取 ready frontier 上的工作。
- 每个切片都穿过可观察 Interface，并用最窄验证闭环证明完成。
- 保护工作区：先识别用户已有的 staged、unstaged 和 untracked 变更，不覆盖、不清理、不混入本次工作。
- 实现完成不等于交付完成；相关测试、全量门禁和双轴 code review 都必须有结果。
- commit 是独立调用边界；`forgeflow:implement` 不创建提交，用户需要时再显式调用 `forgeflow:git-commit`。

## 使用边界

适合的输入：

- 已确认的 PRD、设计或执行计划。
- `forgeflow:issue-breakdown` 生成的 agent-ready 任务。
- 已完成分诊并带验收标准的 issue。
- 用户在当前对话中已经明确的有限范围工作。

如果仍存在会改变范围、公共 Interface、数据模型或验收标准的高影响未知，停止实现并交给 `forgeflow:decision-forge`。如果输入只是一个未经验证的想法，先交给 `forgeflow:discovery` 或 `forgeflow:to-prd`。

## 使用流程

### 1. 锁定范围和基线

读取实现所依赖的输入、`CONTEXT.md`、相关 ADR、仓库规则和受影响代码。开始修改前记录：

- 本轮必须交付的行为和明确的范围外事项。
- 每项验收标准及其验证入口。
- 当前分支、HEAD、staged、unstaged 和 untracked 状态。
- 用户已有改动与本轮预计修改路径是否重叠。
- 当前测试、类型检查、lint、构建命令及其基线状态。

发现脏工作区不是停止理由；只有无法隔离本轮改动或会覆盖用户内容时才停止并说明具体冲突。

完成条件：范围、完成信号和受保护的既有改动都已明确。

### 2. 建立执行图

把输入整理为最小 vertical slices。每个切片包含：

- 可观察行为或工程能力。
- 前置依赖和阻塞关系。
- 将穿过的公共 Interface 或测试 seam。
- 最窄验证命令。
- 完成后会解锁的后续切片。

优先从最短 tracer bullet 开始。只有文件所有权不重叠、依赖已满足且合并风险低时，才并行委派多个切片；否则顺序推进。

完成条件：至少一个切片位于 ready frontier，且它的验证方式可运行；如果执行图初始就没有 ready slice，立即按下文 Blocked exit 记录并进入 partial 验证/交付，不强行进入实现。

### 3. 实现 ready slices

对 ready frontier 上的每个切片使用 `forgeflow:coding-with-tdd`：

1. RED：用失败测试或等价可观察检查证明行为尚未实现。
2. GREEN：写最少代码让当前行为成立。
3. REFACTOR：保持 GREEN，降低重复、泄漏和认知成本。

每完成一个切片就更新执行图，只解锁依赖已经满足的工作。新发现若只影响当前切片，采用最小合理处理；若改变既定范围或长期契约，暂停并报告，而不是悄悄扩张任务。

正常完成条件：所有范围内切片均已达到各自验收标准。

Blocked exit：如果 ready frontier 已空且剩余工作只能由缺失授权、外部状态、不可获得输入或尚未决策的契约解锁，停止继续修改。记录已完成切片、partial diff、blocker 证据、解除 blocker 所需的责任人/动作，以及仍未满足的验收标准；后续步骤只验证和审查已经产生的 partial work，不把任务表述为完成。

### 4. 持续验证

验证由窄到宽：

1. 当前失败测试或最小复现。
2. 受影响模块的测试、类型检查或 lint。
3. 相邻回归测试。
4. 仓库完整质量门禁，至少在结束前运行一次。

记录实际命令和结果。若完整门禁失败，区分本轮引入、基线已存在和环境不可用三种情况；只有证据支持时才能称为“预存失败”。

正常完成条件：每项验收标准都有最窄验证证据，相关回归和完整门禁都有实际结果。Blocked exit 完成条件：partial work 的适用验证已经运行，不能运行的检查逐项说明原因和风险。

### 5. 双轴审查

实现和验证完成后使用 `forgeflow:code-review`。Blocked exit 若已有代码变更，也审查 partial diff，重点确认它不会伪装成完整实现、不会破坏既有行为，并准确标出剩余 Spec 缺口；没有 diff 时标记审查不适用及原因。

- Standards 轴检查正确性、仓库规则、CONTEXT/ADR 和结构质量。
- Spec 轴检查遗漏、部分实现、错误实现和范围蔓延。

修复 blocking findings 后重新运行最窄验证与相关门禁。Suggestion 可以保留，但必须说明接受、延期或拒绝的理由。

正常完成条件：两个审查轴都有结论，blocking findings 为零。Blocked exit 完成条件：partial diff 的 blocking findings 已修复或明确归属于同一个 blocker，未完成的 Spec 项全部列出。

### 6. 交付

交付时说明完成范围、关键实现、验证结果、审查结果、剩余风险和工作区状态。如果用户还需要提交，提示他们按当前 runtime 显式运行 Git Commit Skill：Claude Code 使用 `/forgeflow:git-commit`，Codex 使用 `$forgeflow:git-commit`（或从 `/skills` 选择）；工作区默认保留供用户审阅。

完成条件：摘要能区分 completed、blocked 和 remaining；每条验证和审查结论都有状态；本轮文件与保留的既有改动可分辨；commit 明确记录为未执行。

## 输出格式

```text
实现范围：
- ...

执行图：
- completed: ...
- blocked / remaining: ...

关键变更：
- ...

验证：
- <command>: pass / fail / not run（原因）

Code review：
- Standards: ...
- Spec: ...

工作区：
- 本轮文件：...
- 保留的既有改动：...
- commit: 未执行（如需提交，按当前 runtime 显式调用 forgeflow:git-commit）

剩余风险：
- ...
```

## 禁止行为

- 输入仍在做高影响决策时直接开工。
- 把任务列表当成无依赖的顺序清单。
- 为了并行而让多个 agent 修改重叠路径。
- 跳过窄验证，只在最后运行一次全量测试。
- 把未运行的检查写成通过，或把未知失败归为预存问题。
- 覆盖、清理或顺手提交用户已有改动。
- 因为实现已经完成就跳过 Spec 符合度审查。
- 未经用户明确要求创建 commit、branch、PR 或外部 issue。

## 一句话原则

沿依赖图一次交付一个可验证切片，直到范围内行为通过验证与双轴审查。
