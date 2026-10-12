---
name: wayfinder
description: >
  把超出单个 agent session 容量的大块工作，规划成 issue tracker 上一张共享的
  调查型 tickets 地图，逐个解决直到通往目的地的路径清晰。产出决策，不产出交付物。
disable-model-invocation: true
---

# 大型任务探路

一个松散的想法到来了——大到一个 agent session 装不下，且笼罩在迷雾中：从这里到**目的地**的路径还看不见。探路（wayfinding）是找到那条路，而不是朝目的地猛冲。这个 skill 把路线绘制成仓库 issue tracker 上的一张**共享地图**，然后一次一个地解决地图上的 tickets，直到路线清晰。

每次探路的目的地各不相同，而命名目的地是绘图的第一步——它决定了每一张 ticket 的形状。目的地可能是一份可以交接和迭代的 spec、一个在规划开始前必须锁定的决策，或一次就地完成的变更（比如数据结构迁移）。地图与领域无关——工程工作、课程内容，任何符合这个形状的都行。

## 规划，不执行

Wayfinder 默认是**规划**：每张 ticket 解决一个决策，当路线清晰——出发做事之前再无待决事项——地图就完成了。想直接动手干活的冲动，通常正是你已抵达地图边缘、该交接出去的信号。某次探路可以在 **Notes** 中覆盖这一默认——把执行也纳入地图——但没有覆盖时，产出决策，不产出交付物。

## 用名字指代

每张地图和 ticket 都是一个 issue，所以它有**名字**——它的标题。在人类阅读的一切内容里——叙述、地图的 Decisions so far——都用名字指代，绝不用裸的 id、编号或 slug。一堵 `#42、#43、#44` 的墙无法阅读；名字一眼可读。id 和 URL 不会消失——名字包裹着它的链接——但它们藏在名字*里面*，绝不代替名字出现。

## 地图

地图是本仓库 issue tracker 上的单个 issue，带 `wayfinder:map` 标签——这是规范产物。它的 tickets 是地图的子 issue。

地图是**索引**，不是仓库。它列出已做的决策并指向持有细节的 tickets；一个决策只存在于一个地方——它的 ticket——所以地图从不复述决策，只给出要点并链接。

**地图、子 tickets、blocking 关系和 frontier 查询的物理形态取决于具体 tracker。** Issue tracker 配置应该已经提供给你——如果没有，先运行 `forgeflow:setup-forgeflow`。查阅 tracker 文档的 "Wayfinding operations" 章节，了解*本*仓库如何表达这些操作。如果没有配置任何 tracker，默认使用本地 markdown tracker。

### 地图正文

整张地图的低分辨率视图，每个 session 加载一次。开放的 tickets **不**列在这里——它们是开放的子 issue，用查询获取。

```markdown
## Destination

<抵达这张地图终点是什么样子——本次探路正在寻路通往的 spec、决策或变更。
一到两行；每个 session 在选择 ticket 之前先对准它。>

## Notes

<领域；每个 session 应查阅的 skills；本次探路的固定偏好>

## Decisions so far

<!-- 索引——每张已关闭 ticket 一行：足以判断相关性，细节点开链接看 ticket -->

- [<已关闭 ticket 标题>](链接) — <答案的一行要点>

## Not yet specified

<!-- 见"战争迷雾"：范围内但还无法成 ticket 的迷雾；随 frontier 推进逐步毕业 -->

## Out of scope

<!-- 见"范围之外"：被判定超出目的地的工作；已关闭，永不毕业 -->
```

### Tickets

每张 ticket 是地图的**子 issue**；tracker 的 issue id 就是它的身份。正文是那个问题，大小控制在一个 100K token 的 agent session 内：

```markdown
## Question

<这张 ticket 要解决的决策或调查>
```

每张 ticket 携带一个 `wayfinder:<type>` 标签——`research`、`prototype`、`grilling`、`task` 之一（见 [Ticket 类型](#ticket-类型)）。外部 tracker 的地图及决策 tickets 只使用这组类型标签，生命周期使用 tracker 的开放/关闭状态，不再混入实现任务的 triage labels。本地 markdown 则保留六个 roles 对应的 `Status:` 字段和 `resolved` / `wontfix` 终态，供 frontier 查询；类型仍只由 `Labels:` 决定，普通 triage / implement 队列必须排除这些 tickets。

### 认领与恢复

做任何 ticket 工作前，回读所属地图、类型、参与方式、当前状态、依赖和所有权；用户点名也不能跳过这些检查。仅领取当前地图内、依赖已解决且参与方式明确的开放票，或恢复本轮仍拥有的票。未知状态/关系先澄清；等待输入的票不能当作 AFK ready。

Assignee 是可见认领标记，但开发者身份不等于 session 身份。认领时同时记录唯一会话/worker 标识和恢复入口（本地 `Claim-session:`，外部使用 tracker 配置的等价记录），避免同一开发者的多个 session 误认为彼此拥有同一票。认领必须在可靠互斥或条件更新机制下检查、写入、回读；普通赋值后回读不能证明原子性。配置未提供可靠机制时，只能由已确认的单一调度者串行分配和写入；不能确认串行前提就保持未认领并报告 blocker，不让多个 session 竞争写入。

已有认领属于其他会话或归属不明时跳过，不覆盖。恢复遗留票前须确认原会话及其 worker 已停止，记录交接，再在相同互斥机制下转移认领；不能仅凭时间久或同一 Assignee 判断已停止。

Partial、blocked 或 HITL 等待导致本轮停止时，先记录进展、未决输入和下一步入口，保持未完成状态（需要输入时使用配置的等待状态）；仅释放本轮且已停止工作的认领，并回读确认。仍运行的 worker 和他人认领必须保留。恢复时重验状态、依赖和所有权，不把上轮 partial 当作答案。


Blocking 使用 tracker 的**原生**依赖关系——这很关键，因为它能在 tracker 自己的 UI 里*可视化地*呈现 frontier，人不用打开地图就能看到哪些可以领。只有缺乏原生 blocking 的 tracker 才退回到正文约定。当 blockers 都已解决，或被明确记录为不再需要并移除依赖时，该 ticket 才是**无阻塞的**；因范围外关闭的 blocker 不算解决，须重新评估后继依赖；**frontier** 是开放、无阻塞、未认领的子 tickets——已知世界的边缘。

答案不写在正文里——它在解决时记录（见 [沿地图推进](#沿地图推进)）。解决 ticket 过程中产生的资产从 issue 链接过去，不粘贴进去。

## Ticket 类型

每张 ticket 要么是 **HITL**——human in the loop，与一个能为自己发言的人*共同*完成；要么是 **AFK**，由 agent 独立驱动。HITL ticket 只能通过那场实时交流来解决；agent 绝不代替人类的那一方（一个自问自答的追问 agent 就违反了这条）。

- **Research**（AFK）：阅读文档、第三方 API 或知识库等本地资源。产出一份 markdown 摘要作为链接资产。当需要当前工作目录之外的知识时使用（可调用 `forgeflow:research`）。
- **Prototype**（HITL）：通过制作一个便宜、粗糙、具体的可反应物来提高讨论保真度——大纲、初稿、stub，或通过 `forgeflow:prototype` 产出的 UI/逻辑代码。原型作为资产链接。当"它该长什么样"或"它该怎么表现"是核心问题时使用。
- **Grilling**（HITL）：通过 `forgeflow:decision-forge` 和 `forgeflow:domain-modeling` 进行对话，一次一个问题。默认类型。
- **Task**（HITL 或 AFK）：在能做出*决策*之前必须完成的手工工作——没什么可决定、可原型、可调研的，但讨论被它卡住。注册服务以便评估其 API、开通访问权限、搬运数据以便看清其形状。这是唯一*做事*而非*决策*的类型——它的存在理由是解锁一个决策，不是交付目的地。能独立完成的 agent 独立完成（AFK）；否则给人类一份精确的 checklist（HITL）。工作完成即解决；答案记录做了什么以及后续 tickets 依赖的事实（凭证位置、新 URL、行数等）。

## 战争迷雾

地图是*刻意*不完整的：看不见的不要画。在活跃 tickets 之外是**战争迷雾**——那些你能感到即将到来、却还无法钉住的决策和调查，因为它们悬在仍然开放的问题上。解决一张 ticket 会驱散它前方的迷雾，把此刻可以明确表述的部分毕业为新 tickets——一次一张，直到通往目的地的路清晰、再无 ticket 剩下。

地图的 **Not yet specified** 章节就是写下这层朦胧视野的地方：疑似的问题、之后要回头看的区域。它是*朝向*目的地的未探索边疆——这里的一切都在范围内，只是还不够锐利、成不了 ticket。视野允许多清楚就写多清楚；它同时也是协作者了解探路走向的路标。

**迷雾还是 ticket？** 判据是你现在能否精确陈述那个问题——*而不是*现在能否回答它。

- **成 ticket**：问题已经足够锐利——哪怕它被阻塞、暂时无法行动。
- **进 Not yet specified**：还无法把它表述得那么锐利。不要把迷雾预切成 ticket 大小的碎片：它比 ticket 更粗粒度，一片迷雾等 frontier 抵达时可能毕业成好几张 ticket，也可能一张都没有。

**Not yet specified** 不含已决定的（Decisions so far）、已是活跃 ticket 的，以及范围之外的（下一节）。

## 范围之外

迷雾只朝*目的地*方向聚集。目的地固定了范围，所以超出它的工作是**范围之外**——那不是迷雾，不属于 **Not yet specified**。它有自己的 **Out of scope** 章节：你有意识地排除出*本次*探路的工作。让它落在这里的是范围，不是锐利度。

范围之外的工作永不毕业——frontier 止步于目的地——只有重新划定目的地时它才会回来，而且是作为一次全新的探路，不是续作。

把某事排除出范围是一次划界动作，不是路线上的一步。当一张已存在的 ticket 被发现位于目的地之外——绘图时误划进来，或被某次解决暴露出来——**关闭它**（已关闭的 ticket 明确不在 frontier 上），并在 **Out of scope** 章节留一行：要点加上为何出界，链接那张已关闭的 ticket。它不进 **Decisions so far**——那里记录的是实际走过的路线，范围边界不是路线上的一步。

## 调用方式

两种模式。无论哪种，**每个 session 解决的 ticket 绝不超过一张。**

### 绘制地图

用户带着一个松散的想法调用。

1. **命名目的地。** 用 `forgeflow:decision-forge` 和 `forgeflow:domain-modeling` 开一场追问，钉住这张地图在寻路通往什么——spec、决策还是变更。目的地固定范围，所以最先敲定。
2. **描绘 frontier。** 再追问一轮，这次**广度优先**：在整个空间上扇形展开而不是在某条线上深挖，把开放的决策和现在就能迈出的第一步暴露出来。**如果这一步没有暴露任何迷雾**——通往目的地的路已经清晰，整段旅程小到一个 session 装得下——那就不需要地图。停下来，问用户想怎么继续。
3. **创建地图**（标签 `wayfinder:map`）：填好 Destination 和 Notes，Decisions so far 留空，迷雾勾勒进 **Not yet specified**。
4. **创建现在就能明确表述的 tickets**，作为地图的子 issue——然后在**第二遍**里补 blocking 边（issue 要先有 id 才能互相引用）。交叉引用也在第二遍使用真实 ID 或已存在的本地文件路径写入，不发布 `#<n>` 等占位引用。接线把它们分成 frontier 和被阻塞两类；所有还无法明确表述的留在迷雾里——即 **Not yet specified** 章节。
5. 停止——绘图就是一个 session 的工作；不要顺手解决 tickets。

### 沿地图推进

用户带着一张地图（URL 或编号）调用。指定 ticket 是**可选的**——不指定时，选下一个决策的是你，不是用户。

1. 加载**地图**——低分辨率视图，不是每张 ticket 的正文。
2. 选择候选 ticket。用户点名时先验证它，否则按顺序取 frontier 上的第一张；按上面的“认领与恢复”协议核验并认领后才能开始。无可领取票时报告阻塞原因或恢复入口。
3. 先读取 `wayfinder:<type>` 类型标签及参与方式，按对应的 Research / Prototype / Grilling / Task 协议解决；类型缺失或冲突时先澄清，不按正文猜测。HITL 必须与真实用户共同完成。**按需放大**：随时获取任何相关或已关闭 ticket 的完整正文；调用 `## Notes` 中点名的 skills。拿不准时，用 `forgeflow:decision-forge` 和 `forgeflow:domain-modeling`。
4. 仅在问题确已解决后记录答案并关闭：本地写 `## Resolution`、状态设为 `resolved` 的实际映射；外部按配置记录解决原因并关闭。释放本轮已停止工作的认领并回读，再在地图的 Decisions so far **追加一条上下文指针**。Partial / blocked / HITL 等待按暂停协议退出，不关闭。
5. 添加新浮现的 tickets（先建后接线）；把这个答案使之可明确表述的迷雾毕业成新 tickets，同时把已毕业的部分从 **Not yet specified** 清掉，让它只以新 ticket 的形式存在。如果答案揭示某张 ticket——这张或别的——位于目的地之外，**把它划出范围**而不是在路线上解决它。如果这个决策使地图的其他部分失效，更新或删除那些 tickets。

用户可能并行推进无阻塞的 tickets。地图和关系更新也必须使用可靠互斥/条件更新，或交给已确认的单一调度者串行处理；写入前回读最新内容，合并本轮增量，保留其他 session 的指针和迷雾，冲突时重新读取后处理，不覆盖旧快照。避免重复追加同一 ticket 指针。范围外票本地使用 `wontfix`，不能误入 Decisions so far；调整他人认领的票前先协调其会话。
