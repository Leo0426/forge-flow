---
name: ask-forgeflow
description: 询问当前情境该用哪个 skill 或流程。ForgeFlow 全部 skills 之上的路由器。
disable-model-invocation: true
---

# Ask ForgeFlow

你记不住每个 skill，所以来问。

**流程（flow）**是穿过 skills 的一条路径。大多数工作沿一条**主流程**行进，另有几条**汇入口**并入主流程。其余的要么独立使用，要么是运行在底层的词汇层。

## 主流程：想法 → 上线

大多数工作走的路。你有一个想法，想把它做出来。

1. **`product/discovery`** — 先判断值不值得做：验证问题、用户、替代方案和 MVP 成功指标。0-1 的价值判断从这里开始；已经确认要做的存量需求可以跳过。
2. **`product/to-prd`** — 把想法或对话上下文整理成轻量 PRD。
3. **`decision/decision-forge`** — 收敛设计与工程决策：问题界定、方案比较、场景压力测试、决策固化。
   **分支——每个问题都能在对话里敲定吗？** 如果某个问题需要可运行的答案（状态模型、业务逻辑、必须亲眼看的 UI），绕道原型，两个方向都用 `misc/handoff` 搭桥：
   - `misc/handoff` 交接出去，开一个新 session 读那份文档，
   - `engineering/prototype` 用一次性代码回答问题，
   - 再 `misc/handoff` 把学到的带回来，在原来的思路线程里引用它。
4. **分支——这是多 session 的构建吗？**
   - **是** → **`governance/issue-breakdown`** 用 tracer bullet 垂直切片拆成可独立验证的任务（本地 `.scratch/` 或已配置的外部 tracker），然后逐任务运行 **`engineering/coding-with-tdd`**，**每个任务之间清空上下文**。
   - **否** → 就地 **`engineering/coding-with-tdd`**，同一个上下文窗口里做完。
5. **`engineering/code-review`** — 对 diff 做 correctness、简化/复用和方法论对齐三类审查。
6. **`engineering/git-commit`** — 提炼最小一致性提交。
7. **`operations/release`** — 发布前验收、版本说明、rollback plan、发布后检查。
8. **`operations/operate`** — 上线后的 observability、runbook、incident intake。
9. **`product/feedback-to-roadmap`** — 把反馈、数据和复盘整理成下一轮 roadmap，回到第 1 步。

### 上下文卫生

第 1-4 步的思考尽量保持在**一个不间断的上下文窗口**里——追问、PRD、任务拆解建立在同一份思考之上。之后每个 `coding-with-tdd` 任务从新 session 开始，以任务描述为准。session 快满时不要硬撑着降级推理——`misc/handoff` 后在新线程继续。

## 汇入口

一种会产生工作、然后并入主流程的起点情境。

- **Issue 和请求堆积** → **`governance/triage`**。通过分诊角色状态机移动 issues，产出 agent 可直接执行的 brief，之后由 `coding-with-tdd` 领取。分诊只针对**不是你创建的** issue——bug 报告、外来功能请求、任何原始到达的东西。`issue-breakdown` 产出的任务已经是 agent-ready，**不要再分诊**。

- **东西坏了** → **`governance/diagnose-lite`**。最小复现、假设、验证、修复、再验证。修复涉及公共 Interface 或长期决策时交给 `decision/decision-forge`；复盘发现缺少锁住 bug 的接缝时交给 `engineering/architecture`。

- **巨大而多雾的工程——greenfield 项目或一个 session 装不下的大特性** → **`governance/wayfinder`**。当从这里到目的地的路还看不见时，它在 issue tracker 上绘制一张调查型 tickets 的共享地图，一次解决一张——产出**决策，不是交付物**——直到迷雾散去、路线清晰。然后并入主流程的 `product/to-prd`（如果探路后发现工作量很小，直接进 `coding-with-tdd`）。`decision-forge` 收敛的是一个 session 能装下的想法；wayfinder 服务装不下的那种。

## 代码库健康

不是特性工作——是保养。

- **`engineering/architecture`** — 有空闲就跑，保持代码库对 agent 友好。它发现深化机会；选中一个就*产生了一个想法*，可以带进主流程的 `decision-forge`。
- **`governance/repo-health`** — 从维护者视角检查仓库健康度：ownership、依赖、安全、文档新鲜度、架构漂移、质量门禁。
- **`engineering/zoom-out`** — 对不熟悉的代码区域上升一层抽象，先拿到系统地图（相关模块、调用者、依赖方向）再动手。

## 底层词汇

运行在其他 skills *之下*的引用层。当问题出在**用词**而不是流程上时直接调用；或让上面的 skills 自己拉取。

- **`decision/domain-modeling`** — 锐化项目的*领域*语言：质疑模糊术语、拆解一词多义（"账户"身兼三职）、把难以逆转的决策记为 ADR。它是 `decision-forge` 和 `triage` 追问时维护 `CONTEXT.md` 术语表的主动功课。

## 跨 session

- **`misc/handoff`** — 线程满了、或需要分叉（比如进入一个 `prototype` session）时，把对话压缩成 markdown 文档。你不是原地继续——而是**开新 session 并引用那份文档**把上下文带过去。它是上下文窗口之间的桥，双向可用。想要**新 session** 又需要**保留当前对话**时用它。
- **`/compact`**（内建）— 留在**同一个对话**里，让早先的轮次被摘要。适合**阶段之间的刻意停顿**、不介意丢失逐字历史时用。不要在阶段中途 compact——agent 会迷路。`handoff` 分叉；`/compact` 继续。

## 独立使用

完全在主流程之外。

- **`engineering/prototype`** — 回答一个设计问题的一次性小程序：这个状态模型成立吗，或这个 UI 该长什么样。从第一天起就是一次性的——留下答案，代码进一次性分支。
- **`engineering/research`** — 把阅读功课委派给**后台 agent**：针对**一手来源**调研问题，在仓库留下带引用的 markdown 文件。它读的时候你继续干活。产出的文件是带*进*主流程 `decision-forge` 的输入——调研喂养思考，不替代思考。
- **`misc/resolving-merge-conflicts`** — 解决进行中的 git merge/rebase 冲突，基于一手来源理解双方意图。
- **`misc/terse-communication`** — 中英双语极简沟通模式，适合 debug / 设计 / 审查 / 架构决策场景。
- **`misc/personal-skill-builder`** — 创建、优化和评审新的 agent skills。

## 前置条件

**`misc/setup-forgeflow`** — 在第一次跑工程流程之前运行，配置其他 skills 假定存在的 issue tracker、triage label 词汇和领域文档布局。自定义 issue tracker 也支持。
