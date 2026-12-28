# Changelog

## Unreleased

- `to-tickets` 支持实施中途调整验收与依赖，`implement` 与 `implement-spec` 可按确认后的规格恢复受影响的工作。
- 新增 `review-spec`，在开工前核对规格与工单的双向覆盖。
- `to-spec` 和 `release` 衔接存量行为变更与发布后的规格同步。`code-review` 支持逐条核实和处理已有评审意见。

## v0.4.0 — 2026-12-10

- 六个命令采用新名称：`zoom-out` → `map-code`、`diagnose-lite` → `diagnose-bugs`、`wayfinder` → `map-decisions`、`personal-skill-builder` → `maintain-forgeflow-skill`、`to-prd` → `to-spec`、`issue-breakdown` → `to-tickets`。更新插件后请使用新名；已有决策地图继续使用 `wayfinder:*` 工单标签。
- 新增 `implement-spec` 整规格并行集成与 `teach` 跨会话授课。架构评估增加离线 HTML 候选报告，诊断增加人工复现与复测脚本，规格和工单之间传递已约定的公共测试入口。
- 精简项目文档，移除外部能力对比及映射资料，保留 README 致谢和第三方许可声明。

## v0.3.0 — 2026-10-12

- 新增 `pr` PR 描述与 `retro` 会话复盘。
- 汉化全部 31 个 Skill 的显示名称与主标题、部分参考标题及人工操作向导提示，保留调用标识和协议字段。
- 补齐任务依赖、Agent Brief 交接、会话认领、暂停恢复及验证后状态回写；支持已有消费仓库升级运行时协议和核验外部 tracker 能力。
- 强化 Discovery 证据隔离、测试独立期望值、宽范围重构拆分、架构热点筛选和旧测试替换条件；统一 CONTEXT／ADR 权威来源及人工参与状态。
- 修复 Git 暂存范围、合并冲突保护与原型生产交接边界；补齐原型场景回放、决策依赖检查、诊断证据、审查规范发现和路由交接规则。
- 修复 Wizard 清屏回退与输入编辑，封装运行步骤，覆盖脚本运行中编辑的隔离行为。
- 构建改为临时生成、入口校验后替换，常规替换失败恢复旧输出；统一验证门禁覆盖双端注册、发行物同步及 27 项回归测试，并验证 Python 3.9／3.12 兼容性。
- 发布前校验递增版本和标签冲突，发布时优先归档 Unreleased；同步 Claude Code／Codex 元数据、发行物和第三方来源记录。
- 重整 README：前置安装与首次使用，提供任务选路、完整能力索引、配置升级及维护者开发发布流程。

## v0.2.1 — 2026-07-13

- fix(skills): sync setup-forgeflow templates and PHILOSOPHY with current skill set

## v0.2.0 — 2026-07-13

- feat(tools): add release pipeline and install/update docs
- fix(skills): repair stale cross-references to renamed skills
- docs: fix stale path references in CLAUDE.md, AGENTS.md and CONTEXT.md
- feat(skills): add wayfinder port and ask-forgeflow router
- feat(skills): add six Chinese skill workflows

## v0.1.0 — 2026-06-09

- 引导 ForgeFlow 框架：17 个初始 skills，按 6 个 bucket 组织
- 添加 Claude Code / Codex 插件构建脚本与 marketplace 清单
