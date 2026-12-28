# 治理能力

`skills/governance/` 存放项目治理相关的能力，包括诊断、任务管理和仓库健康检查。

## 当前能力

- [`diagnose-bugs/`](diagnose-bugs/SKILL.md) 用可重复的失败信号定位 bug 或性能回退，在原场景复测修复；支持人工复现脚本。
- [`repo-health/`](repo-health/SKILL.md)：从维护者视角检查仓库健康度，包括 ownership、依赖、安全、文档新鲜度、架构漂移和质量门禁。
- [`to-tickets/`](to-tickets/SKILL.md)：使用 tracer bullet 垂直切片，把 PRD、计划或设计拆成可独立验证的工程任务，需求改变时核对已交付行为并调整工单依赖。
- [`review-spec/`](review-spec/SKILL.md) 在开工前核对规格和工单的双向覆盖，指出遗漏、冲突和受阻任务。
- [`triage/`](triage/SKILL.md)：通过分诊角色状态机推进 issue 和外部 PR 的处理——分类、验证、追问收敛，并撰写 agent 可执行的 brief。
- [`map-decisions/`](map-decisions/SKILL.md)：把超出单个 agent session 的大块工作规划成 issue tracker 上的调查型 tickets 地图，逐个解决直到通往目的地的路线清晰。
- [`retro/`](retro/SKILL.md)：根据真实 Agent 会话证据，提出导航、自动检查、审查规范和工具改进。
