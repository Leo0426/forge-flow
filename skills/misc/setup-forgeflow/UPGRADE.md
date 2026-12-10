# 升级已有仓库的运行时协议

插件更新只替换 Skill；不会刷新消费仓库已有的配置副本。此流程用于用户要求升级、适配或发现旧协议冲突时。在已授权范围内直接执行保留定制的升级；只有无法从配置和证据确定的选择才询问，不重做初始化问卷。

1. **固定现状。** 读取已有 AGENTS.md / CLAUDE.md 的 Agent skills 区块及其实际引用的 tracker、label、domain 文件；路径可以不是 `docs/agents/`。记录 tracker 类型、路径、六个 role 和类别映射、领域布局、自定义规则、可用工具与允许操作。保留用户定制，不用模板整体覆盖；不因升级切换 tracker、增加 harness 或重建领域文档。
   对照 [domain.md](domain.md) 回读权威词汇表及地图链接。已有 `GLOSSARY.md` 或 `GLOSSARY-MAP.md` 时，将兼容路径写进消费配置，继续维护原有文件。存在多份候选时，沿已有指令辨明每份覆盖的限界上下文，仅在权威来源冲突时请维护者裁决。
   检查这些配置里显式引用的 ForgeFlow 命令，按 `zoom-out` → `map-code`、`diagnose-lite` → `diagnose-bugs`、`wayfinder` → `map-decisions`、`personal-skill-builder` → `maintain-forgeflow-skill`、`to-prd` → `to-spec`、`issue-breakdown` → `to-tickets` 更新调用。原有平台前缀照用。工单继续使用 `wayfinder:*` 类型标签，地图操作仍从 `Wayfinding operations` 章节读取。
2. **对照当前契约。** 本地 tracker 对照 [issue-tracker-local.md](issue-tracker-local.md) 和 [triage-labels.md](triage-labels.md)，按差异合并：实现票与决策探路分流；类型标签和状态分离；Parent 仅表达归属，Blocked-by 才表达依赖；仅 resolved 满足依赖，wontfix 须重新评估；允许 Agent 主持真实用户参与的 HITL；补认领互斥、会话所有权和暂停恢复协议。外部 tracker 保留原生关系及操作，同时对照 [外部工单协议](issue-tracker-external.md) 补齐能力矩阵和 Wayfinding operations；只按已验证能力补等价规则，无法验证的读写/互斥能力明确保留 blocker。
   本地多工作树集成须共享权威工单位置；GitHub 探路须能分页列完指定地图的子票；GitLab 的 MR 描述使用当前项目的 MR 模板。仅更新已选择 tracker 的适用分支。
3. **核验旧票。** 在配置指定范围内列出相关旧票，读取实际地图、父项、依赖、评论和结论。Parent 只有在地图指针、原生父子关系或正文提供确定证据时才补；文件夹相同不等于同一父项。Blocked-by 缺失不能填成 none，只有明确无依赖的证据才可填写；未知状态不转换成 ready，旧 closed 不自动转换成 resolved。记录未知关系并阻止领取受影响票，继续升级不受影响的配置和工单。现有 Assignee 不清空、不抢占；旧认领须确认原会话已停止，才能按新协议恢复。保留编号、链接、历史和自定义字段。
4. **同步并验证。** 原地更新实际配置和已有 harness 的引用，保留周边指令；只有字段确需迁移且有证据时修改旧票。逐一回读路径、role 映射、父项和依赖引用；检查 active 票的未知依赖、循环、wontfix blocker 和认领归属。对照验证三种场景：resolved blocker 可解锁；wontfix/未知 blocker 不解锁；HITL 暂停不会被误报为完成。外部验证只执行授权操作，不为测试创建或关闭真实工单。
5. **报告。** 列出已更新文件、工单迁移证据、保留的定制及尚未知的关系/能力，区分“配置已升级”与“所有旧票已可领取”。没有证据的部分保持 blocker，不宣称迁移全部完成。再次运行应只产生新的差异，不重复区块或历史条目。
