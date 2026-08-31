# Skill 调用与元数据

本文只覆盖 Skill 特有的分支。通用的 pointer、信息层级、完成条件与 pruning 规则见 [SKILL.md](SKILL.md)。

## 调用模式

### Model-invoked

当 Agent 必须自行发现这个能力，或其他 Skill 需要主动调用它时使用。

- Claude Code：frontmatter 不写 `disable-model-invocation`。
- Codex：`agents/openai.yaml` 不写 `policy.allow_implicit_invocation: false`。
- `description` 面向模型，使用 YAML `>` 多行格式，包含能力边界和真正不同的触发分支。

Model-invoked description 是常驻 context pointer；每个词都会在所有任务中付出 context load。只保留影响触发的内容。

### User-invoked

当这个能力只会由用户有意识地手动开始，且 Agent 或其他 Skill 无需自主发现它时使用。它把索引责任交给用户，以减少常驻 pointer 的 context load。

- Claude Code：frontmatter 写 `disable-model-invocation: true`。
- Codex：`agents/openai.yaml` 写 `policy.allow_implicit_invocation: false`。
- `description` 面向人，简洁说明结果，不堆触发词。

两端配置必须同步。User-invoked Skill 不能作为另一个 Skill 的自动依赖；需要它时，应告诉用户显式调用。

Invocation mode 只决定谁可以发起 Skill，不是副作用权限。任何写文件、修改代码、提交或外部操作仍然受当前用户请求与 Agent runtime 的授权边界约束；不能因为 Skill 是 model-invoked 就扩大权限，也不能仅因它会修改文件就判为 user-invoked。

`disable-model-invocation`、`command` 和 `argument-hint` 是 Claude Code frontmatter；面向 Codex 的独立 Skill 不写这些字段。双平台 Plugin 可以在 canonical Claude source 中保留，并在生成 Codex 发行物时只从顶层 frontmatter 移除，正文示例必须保持原样。

## Codex 元数据

每个 Skill 都携带 `agents/openai.yaml`：

```yaml
interface:
  display_name: "Human Readable Name"
  short_description: "创建或修改一个 Agent Skill，并说明它的核心结果与适用边界。"
```

`display_name` 和 `short_description` 都使用带引号的 YAML 字符串；`short_description` 必须是 25–64 个字符，并在最终文本上实际计数，不能把占位符当成合格值。

User-invoked Skill 追加：

```yaml
policy:
  allow_implicit_invocation: false
```

这两个字段服务 Skill picker；它们不替代 `SKILL.md` 的 frontmatter。

## Router

当 user-invoked Skill 多到人难以记忆时，用一个 user-invoked router 降低 cognitive load。Router 只解释“什么情况下选哪个 Skill”，不复制各 Skill 的执行流程，也不假装能自动调用另一个 user-invoked Skill。

新增、删除、改名或改变调用边界后，同步检查 router、顶层能力表、bucket README、插件清单和显式调用名列表。
