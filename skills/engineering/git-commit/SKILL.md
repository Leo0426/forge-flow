---
name: git-commit
description: 从当前变更中提炼最小一致性提交，并生成高质量 git commit。
command: true
disable-model-invocation: true
---

# Git 提交

从当前工作区生成一个最小且语义清晰的 git commit。

## 输入参数

- `message`：直接使用的 commit message（可选）
- `scope`：限定提交范围（路径 / 模块 / 变更域）（可选）
- `dry-run`：仅分析，不执行 commit（可选）

## 原则

- 最小单元：一次 commit 只表达一个意图。
- 语义优先：commit 描述为什么，不只是列出做了什么。
- 不污染历史：不混入无关改动。
- 已暂存优先：staged 视为用户已确认意图。
- 失败优先：无法保证质量时拒绝提交。

## 预检

```bash
git rev-parse --is-inside-work-tree
git status --short
```

终止条件：

- 非 git 仓库。
- 无任何变更。

## 分析

```bash
git diff --stat
git diff
git diff --cached --stat
git diff --cached
```

提取结构化信息：

| 维度 | 内容 |
| --- | --- |
| 变更类型 | feat / fix / refactor / test / docs / chore |
| 影响范围 | 模块 / 包 / 子系统 |
| 文件分布 | 是否集中 |
| 调用关系 | 是否同一调用链 |

## 一致性判定

最小一致变更集合必须满足至少两条：

- 同一目录 / 模块。
- 同一变更类型。
- 修改同一调用链。
- 围绕同一问题。

否则判定为多主题修改。没有 staged 时，只选择用户指定或最清晰的一组；已有 staged 时遵循下方策略，不自行改写用户选择。

## 类型与 Scope 推断

type 判定优先级：

1. `fix`：修复错误 / 测试失败。
2. `feat`：新增能力。
3. `refactor`：不改变行为。
4. `test` / `docs` / `chore`。

scope 推断规则：

- 优先使用顶级目录或主要模块名。
- 多模块时使用最小公共路径。
- 无法判断时省略 scope。

## Staged 策略

- staged 视为用户明确选择；已有 staged 时保留其精确内容，不按文件重新 `git add`。同一文件未暂存的其他块，即使不冲突，也不属于本次提交。
- `scope` 可以授权补充特定内容，但不能让范围外的既有 staged 被一并提交。先检查完整 index 是否均属本次意图；无法无损隔离时说明冲突并暂停，不擅自重置用户 index。
- 没有 staged 时，按已授权范围精确暂存文件或修改块；同一文件混有无关修改时不能整文件暂存。

拒绝条件：

- staged 文件属于多个意图。
- staged 与 unstaged 在同一文件里互相冲突。

## 决策

创建 commit 前输出：

- 是否可提交。
- commit 类型与 scope。
- files 候选。
- message 草案。

## 执行

`dry-run` 只报告候选与消息，不暂存、不提交。执行时使用非交互式命令：仅在需要增加已授权内容时精确暂存；已有 staged 的默认分支跳过暂存。

提交前检查完整 `git diff --cached`，逐块确认与本次选定范围一致；`--stat` 只作摘要。确认后执行 `git commit -m "<message>"`，不传文件路径，避免路径提交绕过 index。

已有调用授权且范围清楚时直接执行；若发现其他进程改变了 index 或无法保留无关改动，暂停并报告。

不要使用 `git reset --hard`、`git checkout --`、`git clean` 等破坏性命令。

## 验证

```bash
git log -1 --oneline
git status --short
```

## 输出

- commit hash 和 message。
- 本次提交包含的文件。
- 剩余未提交改动。
