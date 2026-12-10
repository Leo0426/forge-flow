# 杂项能力

`skills/misc/` 存放不属于特定工程阶段的横切能力，主要用于沟通压缩、能力创建与项目初始化。

## 当前能力

- [`terse-communication/`](terse-communication/SKILL.md)：中英双语极简沟通模式，压缩冗余，保留技术准确性与结构完整性。
- [`writing-for-agents/`](writing-for-agents/SKILL.md)：在非 ForgeFlow 源仓库中设计、审查和精简 Agent 会消费的文档，用 pointer、信息层级和完成条件降低执行偏差。
- [`maintain-forgeflow-skill/`](maintain-forgeflow-skill/SKILL.md)：在 ForgeFlow 源仓库中创建、编辑、审查、精简、注册并验证符合双端调用契约的 Agent Skills。
- [`setup-forgeflow/`](setup-forgeflow/SKILL.md)：首次初始化或升级已有 ForgeFlow 运行时协议，包括 issue tracker、triage labels 和领域文档布局；升级时保留仓库定制。
- [`handoff/`](handoff/SKILL.md)：把当前对话压缩成交接文档，供下一个 agent 会话接手继续工作。
- [`teach/`](teach/SKILL.md) 围绕学习目标生成互动短课，记录练习证据，支持跨会话续学。
- [`resolving-merge-conflicts/`](resolving-merge-conflicts/SKILL.md)：基于一手来源理解双方意图，解决进行中的 git merge/rebase 冲突。
- [`ask-forgeflow/`](ask-forgeflow/SKILL.md)：询问当前情境该用哪个 Skill 或执行路径——ForgeFlow 全部 Skills 之上的路由器。
