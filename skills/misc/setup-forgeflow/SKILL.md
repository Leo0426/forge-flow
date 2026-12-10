---
name: setup-forgeflow
description: 在 AGENTS.md / CLAUDE.md 和 `docs/agents/` 中搭建 `## Agent skills` 区块，让 ForgeFlow skills 知道此仓库的 issue tracker、triage label 词汇和领域文档布局。在首次使用工程类 skills 前运行；插件更新后升级已有配置，或运行时上下文缺失、冲突时也运行它。
disable-model-invocation: true
---

# 配置 ForgeFlow

搭建 ForgeFlow skills 每仓库配置：
- **Domain docs** — 权威领域词汇表、上下文地图（如有）和 ADR 的位置
- **Issue tracker** — issues 存放在哪里（默认本地 markdown；也支持显式配置 GitHub / GitLab / 其他系统）
- **Triage labels** — 六个规范状态 roles，以及 `bug` / `enhancement` 类别使用的字符串
这是 prompt 驱动的 skill，不是确定性脚本。先探索；首次配置走下方初始化流程，已有配置的协议升级走保留定制的分支。

## 流程

### 1. 探索
查看当前仓库，理解起始状态。读取已有内容，不要假设：

- `git remote -v` 和 `.git/config` — 是否存在远端仓库，仅作为可选外部 tracker 线索
- 仓库根目录的 `AGENTS.md` 和 `CLAUDE.md` — 哪些存在？其中是否已有 `## Agent skills` 区块？
- 仓库配置已指向的词汇表或上下文地图，以及根目录已有的 `CONTEXT.md`、`CONTEXT-MAP.md`、`GLOSSARY.md`、`GLOSSARY-MAP.md`
- `docs/adr/` 和任何 `src/*/docs/adr/` 目录
- `docs/agents/` — 这个 skill 之前的输出是否已经存在？
- `.scratch/` — 说明本地 markdown issue tracker 约定已在使用

完成条件：上述位置全部检查并记录 found / absent；既有 `## Agent skills` 内容和本地 tracker 迹象没有被忽略。

### 已有配置：协议升级分支

若用户要求更新/适配已有配置，或探索发现旧协议与当前 Skill 冲突，读取并执行 [UPGRADE.md](UPGRADE.md)，完成后直接报告结果，不进入下面的首次初始化问卷。已有配置中明确的选择沿用；用户已授权升级时不重复请求同一范围的确认。切换 tracker 或扩大 harness 范围仍需要用户明确选择。

### 2. 展示发现并询问

总结已有内容和缺失内容。然后带用户逐一完成三个决策，**一次一个**——展示一个部分，获得答案，再进入下一个。不要一次性把三个都倒出来。

**A 部分 — Issue tracker**

> Issue tracker 是此仓库 issues 存放的位置。`forgeflow:to-tickets`、`forgeflow:map-decisions` 和 `forgeflow:triage` 依赖它；`forgeflow:to-spec` 可以把 PRD 一并落盘，`forgeflow:diagnose-bugs` 本身不发布 issue。只有你明确选择并具备可验证访问方式时，才配置外部 tracker；同时说明普通工单与决策探路分别具备哪些能力。请选择你实际跟踪工作的地方。

默认：建议 **本地 markdown**，即使 `git remote` 指向 GitHub 或 GitLab 也不默认发布到外部系统。仅在用户明确要求时选择外部 tracker：

- **本地 markdown** — issues 作为文件存放在 `.scratch/<feature>/` 下（默认，适合个人项目和离线协作）
- **GitHub / GitLab** — 先确认仓库标识、可用且已认证的 connector 或 `gh` / `glab`、是否覆盖外部 PR、允许的读写操作，以及创建 issue、评论、label 和关闭的实际命令。缺少访问能力时不能写成“已配置”；改用本地 tracker，或让用户先完成认证。
- **其他**（Jira、Linear 等）— 收集实例/项目标识、可用且已认证的访问工具、issue 查询与创建方式、状态/label 更新方式、评论和关闭方式，以及 PR 是否在范围内。无法验证访问方式时使用本地 tracker。

**B 部分 — Triage Labels**

> `forgeflow:to-tickets` 和 `forgeflow:triage` 通过状态流转处理 issues。它们需要应用与你实际配置相符的 label 字符串。如果你的仓库已使用不同 label 名称（如 `bug:triage` 而非 `needs-triage`），在这里映射，避免创建重复标签。

六个规范状态 roles：
- `needs-triage` — 维护者需要评估
- `needs-info` — 等待报告者补充信息
- `ready-for-agent` — 已完全明确，Agent 可无人工干预直接领取
- `ready-for-human` — 需要人类处理
- `wontfix` — 不会处理
- `resolved` — 正常处理完毕

另收集两个类别映射：`bug` 和 `enhancement`。默认值均等于名称。询问用户是否需要覆盖八个映射；如果没有既有 label，默认值即可。外部 tracker 的决策探路还使用独立的五个类型标签（见下方外部协议），不把它们混成额外的 triage 状态；在配置草稿中一并展示。

**C 部分 — Domain docs**

> 工程 Skill 需要知道当前任务采用哪套领域词汇，以及哪些 ADR 对该区域有效。先复用仓库已有的权威路径；同时存在多份候选文档且现有指令未说明分工时，请维护者指出每个上下文的权威来源。

确认布局：
- **单一上下文** — 多个包共用同一领域语言时也适用。新配置默认 `CONTEXT.md` 和 `docs/adr/`；已维护 `GLOSSARY.md` 或其他指定词汇表的仓库沿用原文件。
- **多个限界上下文** — 各自维护不同模型或词义（例如“客户”在销售与结算中含义不同）时，确认地图及各词汇表路径。新配置默认 `CONTEXT-MAP.md`，已有 `GLOSSARY-MAP.md` 则沿用其实际链接。包数和目录层数不足以确定此选择。

完成条件：tracker 类型及可验证访问方式、六个状态和两个类别映射、domain docs 布局都已由用户逐项确认；没有用 remote URL 推断用户选择。

### 3. 确认并编辑
向用户展示以下草稿：
- 要添加到 Agent 指令文件的 `## Agent skills` 区块，以及计划更新哪些文件
- `docs/agents/issue-tracker.md`、`docs/agents/triage-labels.md`、`docs/agents/domain.md` 的内容写入前让用户确认和编辑。

完成条件：四类目标内容的草稿和修改文件清单已展示，用户已经确认或给出修订。

### 4. 写入
**选择要编辑的文件：**

- `AGENTS.md` 与 `CLAUDE.md` 都存在：同步更新两者的 `## Agent skills` 区块。
- 只存在其中一个：更新已存在文件，并询问是否为另一种 Agent harness 创建对应文件；不要替用户扩大平台范围。
- 两者都不存在：询问要创建 `AGENTS.md`、`CLAUDE.md` 还是两者；若用户没有偏好，推荐两者以保持 Claude Code / Codex 一致。
- 任何目标文件已有 `## Agent skills` 区块时，原地更新，不追加重复区块，也不覆盖周边章节。

区块格式：

```markdown
## Agent skills
### Issue tracker
[一句话总结 issues 在哪里跟踪]。见 `docs/agents/issue-tracker.md`。
### Triage labels
[一句话总结 label 词汇]。见 `docs/agents/triage-labels.md`。
### Domain docs
[一句话总结布局："单一上下文" 或 "多上下文"]。见 `docs/agents/domain.md`。
```
然后以本 skill 目录下的模板为起点，写入三个 docs 文件：
- [issue-tracker-local.md](issue-tracker-local.md) — 本地 markdown issue tracker
- [triage-labels.md](triage-labels.md) — label 映射
- [domain.md](domain.md) — 领域文档消费规则 + 布局
对于 GitHub、GitLab 或其他 issue tracker，读取 [外部工单协议](issue-tracker-external.md)，按其中的通用工单与 `Wayfinding operations` 能力清单编写 `docs/agents/issue-tracker.md`。只使用第 2 步已确认的仓库/项目、工具、认证、PR 范围和授权操作；未知操作标为不可用，不臆造命令。

外部 tracker 配置分支中，读取现有 labels 并复用映射；在已授权的写入范围内只创建缺少的 labels，再回读验证。已有同名标签不重复创建或改色；权限不足时逐项记录待人工配置项，不能仅写了映射就宣称已可用。本地 tracker 无需任何远端 label 操作。

外部操作验证应覆盖结构化工单读取（含标题、正文、labels 和所需评论）、分页查询、实际父子关系及 blocking 能力；启用外部 PR 分诊时确认返回数据确实包含用于判别作者关系的字段。使用当前已安装 CLI 的帮助和只读结果核对参数，不把其他 tracker 的选项或不可用字段照搬进配置。未授权的写入不为验证而试发。

完成条件：选定的 Agent 指令文件只有一个最新 `## Agent skills` 区块，三个 `docs/agents/*.md` 文件均存在且与确认内容一致，八个 label 映射完整；外部普通工单与决策探路能力分别核验，启用探路所需的五个类型标签及会话/依赖/恢复协议已检查，缺失项明确记录 blocker。

### 5. 完成
告诉用户初始化完成，列出已更新的 Agent 指令文件，并说明哪些 ForgeFlow skills 现在会读取这些文件。外部 tracker 只有在已声明的能力均完成核验、一次只读查询实际成功且所需标签存在时才能标记为完整可用。普通工单可用而决策探路缺协议时，明确报告“普通工单已配置；探路待配置”，列出差距，不把只读成功视为所有流程可用；只能读不能写时明确标为只读，保留写入 blocker；否则明确保留的认证或访问 blocker。提示他们之后可以直接编辑 `docs/agents/*.md`；插件更新后可重新运行此 skill 升级既有协议；切换 issue tracker、增加另一种 harness 或重头开始也使用此入口。

完成条件：本地 tracker 的目标路径已经验证可解析，或外部 tracker 的只读查询已成功；未验证项明确标为 blocker，没有被汇报为初始化成功。
