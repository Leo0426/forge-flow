---
name: triage
description: >
  通过分诊角色状态机推进 issue 和外部 PR 的处理：分类、验证、必要时追问收敛，
  并撰写 agent 可直接执行的 brief。消费 setup-forgeflow 配置的 triage label 词汇。
disable-model-invocation: true
---

# 任务分诊

在项目 issue tracker 上，通过一个小型分诊角色状态机推进 issues。

如果仓库把外部 pull request 也当作请求入口（见 issue tracker 配置），分诊同样覆盖它们：**PR 就是附带代码的 issue**——同样的角色、同样的状态、同样的状态机，只在下文标注"对于 PR"的地方有差异。裸编号 `#42` 按 tracker 配置解析为 issue 或 PR。

分诊过程中发布到 issue tracker 的每条评论或 issue，**必须**以此声明开头：

```
> *此内容由 AI 在分诊过程中生成。*
```

## 参考文档

- [AGENT-BRIEF.md](AGENT-BRIEF.md) — 如何撰写耐久的 agent brief
- [OUT-OF-SCOPE.md](OUT-OF-SCOPE.md) — `.out-of-scope/` 知识库的工作方式

## 角色

两个**类别**角色：

- `bug` — 某处坏了
- `enhancement` — 新功能或改进

六个**状态**角色：

- `needs-triage` — 维护者需要评估
- `needs-info` — 等待报告者补充信息
- `ready-for-agent` — 已完全明确，AFK agent 可直接领取
- `ready-for-human` — 下一步需要人工参与，Agent 不得独立完成
- `wontfix` — 不会处理
- `resolved` — 正常处理完毕

对于 PR，同样的状态针对附带的代码解读：`ready-for-agent` 表示已附上 brief、agent 应对 diff 执行下一步；`ready-for-human` 表示下一步需要人工参与；brief 必须说明待做动作及验收条件。等待人工合并只是检查与审查均已通过的一种情况，不能仅凭这个状态推导可合并。

每个已分诊的 issue 应恰好携带一个类别角色和一个状态角色。如果状态角色冲突，先标记并询问维护者，再做任何其他事。

以上是规范角色名——issue tracker 中实际使用的 label 字符串可能不同。映射关系应该已经提供给你；如果没有，先运行 `forgeflow:setup-forgeflow`。

状态流转：未打标签的 issue 通常先进入 `needs-triage`；从那里流向 `needs-info`、`ready-for-agent`、`ready-for-human` 或 `wontfix`；处理完毕进入 `resolved`。报告者回复后，`needs-info` 回到 `needs-triage`。维护者可以随时覆盖——看起来异常的流转要先标记并询问，再执行。

## 调用方式

维护者调用 `/triage` 并用自然语言描述诉求。理解请求并行动。示例：

- "给我看看有什么需要我关注的"
- "看一下 #42"（issue 或 PR）
- "把 #42 移到 ready-for-agent"
- "有哪些 agent 可以领的活？"

地图和带 `wayfinder:` 类型标签的决策 tickets 由 `forgeflow:map-decisions` 管理，发现队列先排除这些条目。用户点名它们时说明其类型并提示显式使用 `forgeflow:map-decisions`，不套用普通实现 issue 的类别要求或 agent brief；本地 `Status:` 字段不改变这一分流。

## 展示需要关注的内容

查询 issue tracker，按最旧优先展示三个分组：

1. **未打标签** — 从未分诊过。
2. **`needs-triage`** — 评估进行中。
3. **`needs-info` 且报告者在上次分诊记录后有新活动** — 需要重新评估。

当 PR 在范围内时，把外部 PR 也纳入这些分组，并给每行标注 `[PR]` 或 `[issue]`。发现流程只呈现*外部* PR（tracker 配置定义谁算外部）——协作者进行中的 PR 不是分诊工作。这个过滤只作用于发现流程；被明确点名的 PR 无论作者是谁都要分诊。

展示每项的数量和一行摘要，让维护者挑选。

## 分诊指定 issue 或 PR

1. **收集上下文。** 完整阅读 issue 或 PR（正文、评论、labels、作者、日期；对于 PR 还有 diff）。解析既有分诊记录，避免重复提问已解决的问题。使用项目领域词汇表探索代码库，遵守相关区域的 ADR。对代码库做两项检查：(a) **冗余检查** — 按领域概念（而不只是请求的措辞）搜索请求行为是否已有实现，并报告你查了哪里。如果已存在，按"已实现的 `wontfix`"处理（第 5 步）。(b) **既往拒绝检查** — 阅读 `.out-of-scope/*.md`，呈现与本请求相似的记录。

2. **给出建议。** 告诉维护者你的类别和状态建议及理由，附上与请求相关的代码库简报——包括是否已实现。等待维护者指示。

3. **验证声明。** 在任何追问之前，先确认声明是否成立。对于 bug，按报告者的步骤复现。对于 PR，确认 diff 做到了它声称的事——检出代码，运行相关测试或命令。报告结果：已确认（附代码路径）、失败、或细节不足（这是强烈的 `needs-info` 信号）。经过确认的验证能产出更有力的 agent brief。

4. **追问收敛（如需要）。** 如果请求需要进一步明确，结合 `forgeflow:decision-forge` 和 `forgeflow:domain-modeling` 一起推进——一次一个问题地把请求磨成型，同时锐化领域术语，决策落定时就地更新 `CONTEXT.md` / ADR。

5. **应用结果：**
   - `ready-for-agent` — 发布 agent brief 评论（[AGENT-BRIEF.md](AGENT-BRIEF.md)）。
   - `ready-for-human` — 结构同 agent brief，但注明为何不能委派（判断类决策、外部访问、设计决策、手动测试）。
   - `needs-info` — 发布分诊记录（模板见下）。
   - `wontfix` — 关闭，评论内容取决于*原因*：
     - **已实现** — 变更已存在于代码库中。指出它在哪里；**不要**写入 `.out-of-scope/`（该知识库记录的是*被拒绝*的请求，不是已构建的功能）。
     - **拒绝（bug）** — 礼貌解释后关闭。
     - **拒绝（enhancement）** — 写入 `.out-of-scope/`，在评论中链接，然后关闭（[OUT-OF-SCOPE.md](OUT-OF-SCOPE.md)）。
   - `needs-triage` — 应用该角色。如有部分进展可选择性评论。

## 快速状态覆盖

如果维护者说"把 #42 移到 ready-for-agent"，信任他们并直接应用角色。确认你即将执行的操作（角色变更、评论、关闭），然后行动。跳过追问。如果在没有追问收敛的情况下移入 `ready-for-agent`，询问是否需要撰写 agent brief。

## Needs-info 模板

```markdown
## 分诊记录

**目前已确认：**

- 要点 1
- 要点 2

**仍需要你（@reporter）提供：**

- 问题 1
- 问题 2
```

把追问过程中所有已解决的内容记入"目前已确认"，避免工作丢失。问题必须具体、可执行，不能是"请提供更多信息"。

## 恢复之前的分诊会话

如果 issue 或 PR 上已有分诊记录，先阅读它，检查报告者是否回答了未决问题，呈现更新后的全貌再继续。不要重复提问已解决的问题。
