---
name: ask-forgeflow
description: 询问当前情境该用哪个 Skill 或执行路径。ForgeFlow 全部 Skills 之上的路由器。
disable-model-invocation: true
---

# ForgeFlow 使用指南

你记不住每个 skill，所以来问。这个 skill 只做路由：每次选出**一个**最合适的下一步，然后停止。它不代替目标 skill 执行，也不自动越过 user-invoked 边界；用户需要显式运行推荐命令。

路由表中的 `forgeflow:<name>` 是跨平台 Skill ID，不是可直接复制的命令。按当前 runtime 渲染调用方式：

- Claude Code：`/forgeflow:<name>`。
- Codex CLI / IDE：`$forgeflow:<name>`，也可用 `/skills` picker 选择。
- 无法识别 runtime：分别给出 Claude Code 与 Codex 两种写法并标注，不能猜一种。

如果用户明确要看完整路线，可以展示后续候选序列，但仍只把第一项标为“下一步”。**执行路径**会按当前情境组合多个 Skills；下面的路径是路由参考，不是本次自动执行计划。

在说明候选 Skill 的能力或建议跳过某个步骤之前，先读取对应 `SKILL.md`，核对触发边界、前置条件和完成条件。下面的摘要只用于筛选候选，不是执行契约；只加载本次涉及的候选，不遍历全部正文。

## 主路径：想法 → 上线

大多数工作走的路。你有一个想法，想把它做出来。

1. **`forgeflow:discovery`** — 先判断值不值得做：验证问题、用户、替代方案和 MVP 成功指标。0-1 的价值判断从这里开始；已经确认要做的存量需求可以跳过。
2. **`forgeflow:to-spec`** — 把想法或对话上下文整理成轻量 PRD。变更已有功能时，对照当前行为记录差异和兼容条件。
3. **`forgeflow:decision-forge`** — 收敛设计与工程决策：问题界定、方案比较、场景压力测试、决策固化。
   **分支——答案掌握在另一位知情人手里吗？** 推荐 `forgeflow:to-questionnaire` 生成一份异步问卷；答案返回后再继续当前决策，不让 Agent 猜测外部事实。
   **分支——每个问题都能在对话里敲定吗？** 如果某个问题需要可运行的答案（状态模型、业务逻辑、必须亲眼看的 UI），绕道原型，两个方向都用 `forgeflow:handoff` 搭桥：
   - `forgeflow:handoff` 交接出去，开一个新 session 读那份文档，
   - `forgeflow:prototype` 用一次性代码回答问题，
   - 再 `forgeflow:handoff` 把学到的带回来，在原来的思路线程里引用它。
4. **分支——这是多 session 的构建吗？**
   - **是** → **`forgeflow:to-tickets`** 把工作拆成可独立验证的任务。要逐票交付，在新会话显式运行 **`forgeflow:implement`**。若已有规格和配套工单，且希望在独立工作树并行、将整份规格集成到一条分支，推荐 **`forgeflow:implement-spec`**。
   - **否** → 把当前已确认范围直接交给 **`forgeflow:implement`**。
   - 已有规格和工单，想知道有没有漏拆或冲突时，推荐 **`forgeflow:review-spec`**，得到只读的覆盖报告。
5. **`forgeflow:implement`** — 编排 `forgeflow:coding-with-tdd` 的 vertical slices、持续验证和 `forgeflow:code-review` 的 Standards / Spec 双轴审查。
6. **`forgeflow:git-commit`** — 用户明确要求后，提炼最小一致性提交。需要准备 PR 时，使用 **`forgeflow:pr`** 编写最终行为、验证证据与影响说明；创建或更新 PR 仍以当前授权为准。
7. **`forgeflow:release`** — 发布前验收、版本说明、rollback plan、发布后检查。
8. **`forgeflow:operate`** — 上线后的 observability、runbook、incident intake。
9. **`forgeflow:feedback-to-roadmap`** — 把反馈、数据和复盘整理成下一轮 roadmap，回到第 1 步。

### 上下文卫生

在阶段交界处决定怎样继续。下一阶段需要逐字决策依据且窗口足够时，继续当前会话。已写成自足规格的任务可以交给新上下文中的 worker；需要跨工具、仓库或人员交接时，推荐 `forgeflow:handoff`。同一会话仍需保留背景但空间不足时，可在当前工具支持的情况下压缩上下文。下个任务完全独立时可直接开新会话。

## 汇入口

一种会产生工作、然后并入主路径的起点情境。

- **实施中途改需求，需要重排在途工作** → **`forgeflow:to-tickets`**。带上旧规格、新决定或提议及已开工的任务，评估哪些旧验收仍有效、哪些后继要改依赖，以及接下来可以领哪张票。

- **Issue 和请求堆积** → **`forgeflow:triage`**。通过分诊角色状态机移动 issues，产出 agent 可直接执行的 brief，之后由 `forgeflow:implement` 领取。分诊只针对**不是你创建的** issue——bug 报告、外来功能请求、任何原始到达的东西。`forgeflow:to-tickets` 产出的任务已经是 agent-ready，**不要再分诊**。

- **收到 PR / MR 审查意见** → **`forgeflow:code-review`**。带上评论或线程链接，逐条核对当前代码并得到处理结论。

- **东西坏了** → **`forgeflow:diagnose-bugs`**。最小复现、假设、验证、修复、再验证。修复涉及公共 Interface 或长期决策时交给 `forgeflow:decision-forge`；复盘发现缺少锁住 bug 的接缝时交给 `forgeflow:architecture`。

- **跨会话仍有多个相互依赖的决策要解决** → **`forgeflow:map-decisions`**。在工单系统中列出待决问题和依赖，逐项记录结论。路线确定后，交给 `forgeflow:to-spec` 写成需求文档，范围已明确的小任务也可直接交给 `forgeflow:implement`。单次对话即可收敛的设计选择用 `forgeflow:decision-forge`。

实现或诊断结束后，如果要回顾这次 Agent 协作中哪里反复出错、缺少反馈或浪费时间，推荐显式运行 **`forgeflow:retro`**。它依据会话证据改进协作环境，不替代产品反馈或整体仓库健康检查。

## 代码库健康

不是特性工作——是保养。

- **`forgeflow:architecture`** — 有空闲就跑，保持代码库对 agent 友好。它发现深化机会；选中一个就*产生了一个想法*，可以带进主路径的 `forgeflow:decision-forge`。
- **`forgeflow:repo-health`** — 从维护者视角检查仓库健康度：ownership、依赖、安全、文档新鲜度、架构漂移、质量门禁。
- **`forgeflow:map-code`** — 对不熟悉的代码区域上升一层抽象，先拿到系统地图（相关模块、调用者、依赖方向）再动手。

## 底层词汇

运行在其他 skills *之下*的引用层。当问题出在**用词**而不是流程上时直接调用；或让上面的 skills 自己拉取。

- **`forgeflow:domain-modeling`** — 锐化项目的*领域*语言：质疑模糊术语、拆解一词多义（"账户"身兼三职）、把难以逆转的决策记为 ADR。它是 `forgeflow:decision-forge` 和 `forgeflow:triage` 追问时维护 `CONTEXT.md` 术语表的主动功课。

## 跨 session

- **`forgeflow:handoff`** — 线程满了、或需要分叉（比如进入一个 prototype session）时，把对话压缩成 markdown 文档。你不是原地继续——而是**开新 session 并引用那份文档**把上下文带过去。它是上下文窗口之间的桥，双向可用。想要**新 session** 又需要**保留当前对话**时用它。
- **`forgeflow:teach`** — 想用多次会话学会一项具体技能时，按目标和已有学习记录安排短课、练习和反馈。若只想听懂上一条回答，推荐 `forgeflow:terse-communication` 的单次重讲分支。
- **`/compact`**（内建）— 留在**同一个对话**里，让早先的轮次被摘要。适合**阶段之间的刻意停顿**、不介意丢失逐字历史时用。不要在阶段中途 compact——agent 会迷路。`handoff` 分叉；`/compact` 继续。

## 独立使用

完全在主路径之外。

- **`forgeflow:prototype`** — 回答一个设计问题的一次性小程序：这个状态模型成立吗，或这个 UI 该长什么样。默认交付本地原型、场景证据和结论；生产集成进入已授权的实现任务，Git 归档按明确任务范围执行。
- **`forgeflow:research`** — 把阅读功课委派给**后台 agent**：针对**一手来源**调研问题，在仓库留下带引用的 markdown 文件。它读的时候你继续干活。产出的文件是带*进*主路径 `forgeflow:decision-forge` 的输入——调研喂养思考，不替代思考。
- **`forgeflow:wizard`** — 只在 Agent 已做完可代办工作、流程仍剩登录、MFA、凭据揭示、人工审批或最终切换时，生成交给人运行的安全交互式 Bash 向导。它不代替人运行阻塞脚本，也不接管 Agent 本可直接完成的步骤。
- **`forgeflow:resolving-merge-conflicts`** — 解决进行中的 git merge/rebase 冲突，基于一手来源理解双方意图。
- **`forgeflow:terse-communication`** — 中英双语极简沟通；用户没看懂时补上下文、换说法，而不只是缩短文字。
- **`forgeflow:writing-for-agents`** — 在非 ForgeFlow 源仓库中创建、审查或精简 AGENTS.md、CLAUDE.md、通用 Skill 内容/元数据和它们指向的参考文档；控制 pointer、两类 load 和完成条件。
- **`forgeflow:maintain-forgeflow-skill`** — 只在 ForgeFlow 源仓库中创建、编辑、审查或精简完整 Skill 能力包，并闭环注册、发行和验证。

## 前置条件

**`forgeflow:setup-forgeflow`** — 首次运行工程流程前初始化 issue tracker、triage label 词汇和领域文档布局；插件更新后或发现协议冲突时，也用它升级已有配置。升级沿用自定义路径和映射，不重做首次配置问卷。

## 输出契约

```text
下一步：<当前 runtime 的确切调用；无法识别时给出两种带标签的调用>
原因：<当前情境命中该 skill 的一条决定性边界>
准备输入：<调用时需要带上的最小上下文；没有则写“无”>
```

输出这一项后停止。不要开始目标工作，也不要一次推荐多个并列“下一步”。
