# 工单跟踪

此仓库的 issues 和 PRD 以 markdown 文件形式存放在 `.scratch/` 目录下。

## 约定

- 每个功能一个目录：`.scratch/<feature-slug>/`
- PRD 文件：`.scratch/<feature-slug>/PRD.md`
- 实现 issues：`.scratch/<feature-slug>/issues/<NN>-<slug>.md`，按依赖顺序从 `01` 开始编号；现有编号保持稳定，新增只用未占用编号
- `Parent:` 指向已存在的 PRD 或父 issue，使用相对于当前文件的路径；无父项时省略
- `Blocked-by:` 是唯一依赖来源，同功能目录内用编号，跨功能用相对于当前文件的路径，逗号分隔；无依赖写 `none`
- `Assignee:` 非空表示已认领。实现任务仅在 `ready-for-agent`、未认领且所有 blockers 为 `resolved` 时可由 Agent 领取；HITL 任务用 `ready-for-human`
- `wontfix` 不是依赖完成证明；遇到被拒绝、丢失或状态不明的 blocker，以及循环依赖，先重新评估依赖，不自动解锁
- 类别记录在每个 issue 文件顶部附近的 `Category:` 行，值使用 `triage-labels.md` 中 `bug` 或 `enhancement` 对应的实际字符串
- Triage 状态记录在每个 issue 文件顶部附近的 `Status:` 行（role 字符串见 `triage-labels.md`）
- 评论和对话历史追加到文件底部的 `## 评论` 标题下

## 当 skill 说"发布到 issue tracker"时

在 `.scratch/<feature-slug>/` 下创建新文件（如需要则创建目录）。

## 当 skill 说"获取相关工单"时

读取引用路径处的文件。用户通常会直接传入路径或 issue 编号；按类别或状态筛选时分别查询 `Category:` 与 `Status:` 行，并用 `triage-labels.md` 反向解析规范 role。

## 实现任务生命周期

领取前回读状态、依赖及 `Assignee:`，只认领无人占用的 ready 任务，或继续本轮已拥有的任务；认领写入后回读，并发领取需要可靠互斥机制。整票验收、适用验证及审查通过后，在 `## 评论` 追加证据，把 `Status:` 更新为 `resolved` 的实际映射，释放本轮认领并回读，随后查询后继 frontier。Partial / blocked 保留未完成状态并记录恢复入口；会话退出只释放本轮且已停止工作的认领，不改他人的字段。

`forgeflow:implement` 就地交付任务。`forgeflow:implement-spec` 跨工作树集成已拆票的规格时，由协调者维护原工作树中的同一份 tracker，为 worker 提供可读的规格、工单及验收指针。子工作树可能没有被忽略的 `.scratch/`。以集成分支上的验收和审查为完结依据，在原票记录集成提交并核实状态后再解锁后继。

## Wayfinding operations

`forgeflow:map-decisions` 的地图和 tickets 在本地 tracker 下的物理形态：

- **地图**：`.scratch/<effort-slug>/MAP.md`，顶部标注 `Labels: wayfinder:map`。正文即地图正文（Destination / Notes / Decisions so far / Not yet specified / Out of scope）。
- **子 ticket**：`.scratch/<effort-slug>/issues/<NN>-<slug>.md`，使用稳定且未占用的编号。顶部标注 `Parent: ../MAP.md`、`Labels: wayfinder:<type>`（`research` / `prototype` / `grilling` / `task` 之一）和 `Status:` 行。`Status:` 沿用六个状态的实际映射，仅承载生命周期及参与方式；类型由 `Labels:` 决定。
- **分流**：地图及带 `wayfinder:` 标签的 ticket 不进入普通实现任务的分诊/领取队列。AFK 用 `ready-for-agent`，HITL 用 `ready-for-human`；Agent 可主持 HITL 会话，但不能替人回答。旧文件已有其他状态时先解析实际含义，未知状态不推断为开放。
- **开放状态**：`needs-triage`、`needs-info`、`ready-for-agent`、`ready-for-human`；`resolved`、`wontfix` 为关闭状态。已知状态先通过 triage 映射还原为规范 role。
- **认领**：`Assignee:` 非空即已认领，同时以 `Claim-session:` 记录唯一会话/worker 标识及评论中的恢复入口。同一开发者不代表同一会话；点名票也须回读地图归属、状态、参与方式、依赖及所有权。使用已配置的可靠互斥机制完成检查、写入和回读；普通文件赋值加回读不构成互斥。无可靠机制时只允许已确认的单一调度者串行分配和写入，否则保留 blocker。其他会话或归属不明的认领不能覆盖。
- **Blocking**：复用上面的 `Blocked-by:` 约定，blockers 均为 `resolved` 才解锁。`wontfix` 时需明确记录该依赖已不再需要并更新关系，不能凭“已关闭”自动解锁。
- **Frontier 查询**：只查询当前地图的 `wayfinder:` 子 tickets，筛选开放、依赖已满足、`Assignee:` 为空的文件，按编号排序；`needs-info` 仍等待输入，`needs-triage` 先澄清参与方式，不能据此启动 AFK 工作。缺失的依赖字段按未知处理，不当作 `none`。
- **暂停与恢复**：partial / blocked / HITL 等待退出前追加进展、未决输入和下一步入口，保持未完成状态；只清除本轮已停止工作的 Assignee / Claim-session 并回读。仍运行 worker 的认领保留；旧票恢复前确认原会话已停止并记录交接，不凭时间久清除认领。恢复重新核验所有权、状态和依赖。
- **地图更新**：同样使用可靠互斥或已确认的单一调度者；写前回读并合并本轮增量，保留其他会话内容，不重复追加指针。
- **解决**：答案写入 issue 底部的 `## Resolution` 章节，`Status:` 置为 `resolved` 对应的实际字符串，清除本轮已停止工作的认领并回读，再在 `MAP.md` 的 Decisions so far 追加一行指针（`[<标题>](issues/<NN>-<slug>.md) — <一行要点>`）。范围外 ticket 使用 `wontfix` 对应字符串并在地图的 Out of scope 留指针；检查依赖它的 tickets 是否需要调整。
