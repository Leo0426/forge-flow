---
name: setup-forgeflow
description: 在 AGENTS.md / CLAUDE.md 和 `docs/agents/` 中搭建 `## Agent skills` 区块，让 ForgeFlow skills 知道此仓库的 issue tracker、triage label 词汇和领域文档布局。在首次使用工程类 skills 前运行；如果它们看起来缺少运行时上下文，也运行它。
disable-model-invocation: true
---

# 初始化 ForgeFlow

搭建 ForgeFlow skills 每仓库配置：
- **Domain docs** — `CONTEXT.md` 和 ADR 的位置，以及读取它们的规则
- **Issue tracker** — issues 存放在哪里（默认本地 markdown；也支持显式配置 GitHub / GitLab / 其他系统）
- **Triage labels** — 六个规范状态 roles，以及 `bug` / `enhancement` 类别使用的字符串
这是 prompt 驱动的 skill，不是确定性脚本。先探索，展示发现，与用户确认，然后写入。

## 流程

### 1. 探索
查看当前仓库，理解起始状态。读取已有内容，不要假设：

- `git remote -v` 和 `.git/config` — 是否存在远端仓库，仅作为可选外部 tracker 线索
- 仓库根目录的 `AGENTS.md` 和 `CLAUDE.md` — 哪些存在？其中是否已有 `## Agent skills` 区块？
- 仓库根目录的 `CONTEXT.md` 和 `CONTEXT-MAP.md`
- `docs/adr/` 和任何 `src/*/docs/adr/` 目录
- `docs/agents/` — 这个 skill 之前的输出是否已经存在？
- `.scratch/` — 说明本地 markdown issue tracker 约定已在使用

完成条件：上述位置全部检查并记录 found / absent；既有 `## Agent skills` 内容和本地 tracker 迹象没有被忽略。

### 2. 展示发现并询问

总结已有内容和缺失内容。然后带用户逐一完成三个决策，**一次一个**——展示一个部分，获得答案，再进入下一个。不要一次性把三个都倒出来。

**A 部分 — Issue tracker**

> Issue tracker 是此仓库 issues 存放的位置。`forgeflow:issue-breakdown`、`forgeflow:wayfinder` 和 `forgeflow:triage` 依赖它；`forgeflow:to-prd` 可以把 PRD 一并落盘，`forgeflow:diagnose-lite` 本身不发布 issue。只有你明确选择并具备可验证访问方式时，才配置外部 tracker。请选择你实际跟踪工作的地方。

默认：建议 **本地 markdown**，即使 `git remote` 指向 GitHub 或 GitLab 也不默认发布到外部系统。仅在用户明确要求时选择外部 tracker：

- **本地 markdown** — issues 作为文件存放在 `.scratch/<feature>/` 下（默认，适合个人项目和离线协作）
- **GitHub / GitLab** — 先确认仓库标识、可用且已认证的 connector 或 `gh` / `glab`、是否覆盖外部 PR、允许的读写操作，以及创建 issue、评论、label 和关闭的实际命令。缺少访问能力时不能写成“已配置”；改用本地 tracker，或让用户先完成认证。
- **其他**（Jira、Linear 等）— 收集实例/项目标识、可用且已认证的访问工具、issue 查询与创建方式、状态/label 更新方式、评论和关闭方式，以及 PR 是否在范围内。无法验证访问方式时使用本地 tracker。

**B 部分 — Triage Labels**

> `forgeflow:issue-breakdown` 和 `forgeflow:triage` 通过状态流转处理 issues。它们需要应用与你实际配置相符的 label 字符串。如果你的仓库已使用不同 label 名称（如 `bug:triage` 而非 `needs-triage`），在这里映射，避免创建重复标签。

六个规范状态 roles：
- `needs-triage` — 维护者需要评估
- `needs-info` — 等待报告者补充信息
- `ready-for-agent` — 已完全明确，Agent 可无人工干预直接领取
- `ready-for-human` — 需要人类处理
- `wontfix` — 不会处理
- `resolved` — 正常处理完毕

另收集两个类别映射：`bug` 和 `enhancement`。默认值均等于名称。询问用户是否需要覆盖八个映射；如果没有既有 label，默认值即可。

**C 部分 — Domain docs**

> `forgeflow:architecture`、`forgeflow:diagnose-lite` 和 `forgeflow:coding-with-tdd` 会读取 `CONTEXT.md` 学习项目领域语言，读取 `docs/adr/` 了解过往架构决策。它们需要知道是单一上下文还是多上下文，才能看对位置。

确认布局：
- **单一上下文** — 仓库根目录有一个 `CONTEXT.md` + `docs/adr/`，大多数仓库是这样
- **多上下文** — 根目录的 `CONTEXT-MAP.md` 指向每个上下文各自的 `CONTEXT.md`（通常是 monorepo）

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
对于 GitHub、GitLab 或其他 issue tracker，只根据第 2 步已经确认的仓库/项目标识、访问工具、认证状态、PR 范围和读写操作编写 `docs/agents/issue-tracker.md`；任何未知操作必须标为不可用，不得臆造命令。

完成条件：选定的 Agent 指令文件只有一个最新 `## Agent skills` 区块，三个 `docs/agents/*.md` 文件均存在且与确认内容一致，八个 label 映射完整。

### 5. 完成
告诉用户初始化完成，列出已更新的 Agent 指令文件，并说明哪些 ForgeFlow skills 现在会读取这些文件。外部 tracker 只有在一次只读查询实际成功后才能标记为可用；否则明确保留的认证或访问 blocker。提示他们之后可以直接编辑 `docs/agents/*.md`；只有想切换 issue tracker、增加另一种 harness 或重头开始时才需要重新运行此 skill。

完成条件：本地 tracker 的目标路径已经验证可解析，或外部 tracker 的只读查询已成功；未验证项明确标为 blocker，没有被汇报为初始化成功。
