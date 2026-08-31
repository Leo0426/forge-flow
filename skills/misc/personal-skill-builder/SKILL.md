---
name: personal-skill-builder
description: >
  仅在 ForgeFlow 源仓库中创建、编辑、审查或精简完整 Skill 能力包，并同步双端调用元数据、注册、
  发行物和验证门禁。普通仓库中的 Agent 文档与通用 Skill 使用 forgeflow:writing-for-agents。
---

# Personal Skill Builder

把想法、prompt 或重复工作方式转化为可复用的 ForgeFlow Skill。这个维护能力只在 ForgeFlow 源仓库运行；它不在安装了 ForgeFlow 的普通消费仓库里创建本项目专属目录或注册项。

编写前应用 `forgeflow:writing-for-agents` 的 pointer、信息层级、完成条件和 pruning 原则；本 skill 再负责 ForgeFlow 专属的结构、注册和交付闭环。

## 核心原则

- 先证明能力边界，再增加新 Skill；已有能力能够深化时优先修改已有 Skill。
- 能从仓库推断的信息直接读取，最多只问一个会改变边界或调用模式的关键问题。
- 调用模式是 Interface 的一部分，Claude Code 与 Codex 必须表达同一个 user/model invocation 语义。
- 主文件只保留所有路径都需要的步骤；分支专用长参考通过明确 pointer 披露。
- 长度服从功能，不设行数目标；每一行都必须改变调用、执行或验证行为。
- 交付包含 canonical source、注册、router、生成的 Plugin 发行物和验证结果，不把“写完 SKILL.md”当成完成。

## 使用流程

### 1. 对齐仓库和能力边界

先确认当前目录是 ForgeFlow 源仓库：`.claude-plugin/plugin.json` 的插件名是 `forgeflow`，并且 `skills/`、`tools/build_plugins.py`、顶层 README 和 router 都存在。任一标记缺失时停止，不创建 ForgeFlow 目录；说明此能力只维护 ForgeFlow 本身，并改用 `forgeflow:writing-for-agents` 创建或编辑普通仓库的通用 Skill。

先读取：

- `CONTEXT.md` 与相关 ADR，使用现有领域词汇。
- Agent 指令中对 Skill、Bucket、注册和构建的约定。
- 所有已有 Skill 的 name、description 和相邻能力正文。
- 插件 manifest、bucket README、router 与验证脚本。

先判断当前请求是新建能力，还是编辑、审查或精简已有 Skill。

新建时，明确能力解决的具体问题、输入、输出、停止条件和不适用场景，并做 deletion test：

```text
不新增这个 Skill 时，复杂度会散落到多个调用方，还是直接消失？
```

如果能力只是已有 Skill 的一个步骤、参考表或更严格完成条件，深化原 Skill；只有它有独立触发条件、完整工作流和稳定边界时才新增。

维护已有 Skill 时，固定它当前的触发边界、invocation mode、承诺行为和注册位置，再把请求映射为要改变的可观察行为。检查修改是否让它与相邻 Skill 产生新的重叠；纯审查或精简不要求证明一个新的独立能力，也不做 deletion test。

完成条件：源仓库身份已经由上述标记确认。新建分支能用一句话说明新能力与最相近 Skill 的区别，并指出为何合并会增加认知成本；维护分支已经固定现有边界、调用模式、拟改行为，以及是否引入相邻能力重叠。

### 2. 选择 Bucket、名称和调用模式

名称使用小写 kebab-case，并与目录名和 frontmatter `name` 完全一致。Bucket 服从仓库现有定义，不为一个 Skill 新建 Bucket。

调用模式按 `forgeflow:writing-for-agents` 提供的 Skill 调用机制判断：

- **Model-invoked**：Agent 必须自主发现，或其他 Skill 需要调用。Description 是常驻 context pointer，包含真正不同的触发分支。
- **User-invoked**：只会由人有意识地手动开始，Agent 和其他 Skill 无需自主发现。Description 面向人，保持简洁。

Invocation mode 不是副作用权限；写文件、修改代码、commit 或外部操作仍以当前用户请求与 runtime 授权为准。不要仅因为一个能力会产生修改就把它设成 user-invoked。

User-invoked 必须同时设置：

- Claude Code：`disable-model-invocation: true`。
- Codex：`agents/openai.yaml` 中 `policy.allow_implicit_invocation: false`。

完成条件：name 全局唯一、Bucket 合理、两端 invocation 决策一致且有明确理由。

### 3. 设计 Skill Interface

定义调用者必须知道的最小 Interface：

- 何时触发，何时不触发。
- 需要读取哪些输入和仓库事实。
- 依次执行哪些步骤，各自何时完成。
- 哪些条件会停止、降级或交给相邻 Skill。
- 输出 artifact、格式和验证证据。
- 哪些副作用需要用户授权。

用叙述段落和 bullet 描述步骤，不用“动作 / 输入 / 输出”三列表格替代工作流。每一步都说明判断标准与边界；所有分支共享的规则放在主文件，只有部分分支需要的参考再拆出。

完成条件：一个陌生 Agent 只凭公开 Interface 就能执行，不需要猜调用顺序、错误模式或完成状态。

### 4. 生成完整能力包

Model-invoked Skill 使用以下 frontmatter：

```markdown
---
name: skill-name
description: >
  <能力动词 + 核心输出>。<真正不同的触发分支和适用边界>。
---
```

User-invoked Skill 使用以下 frontmatter：

```markdown
---
name: skill-name
description: <面向人的简短结果说明>
disable-model-invocation: true
---
```

正文默认结构：

````markdown
# Skill 名称

<定位与边界。>

## 核心原则

- ...

## 使用流程

### 1. <步骤>

<做什么、为什么、边界和完成条件。>

## 输出格式

```text
<可直接使用的输出骨架>
```

## 禁止行为

- ...

## 一句话原则

<最高判断标准。>
````

每个 Skill 同时生成 `agents/openai.yaml`；字段格式与长度遵循 [`writing-for-agents/SKILL-MECHANICS.md`](../writing-for-agents/SKILL-MECHANICS.md) 的 Codex 元数据契约：

```yaml
interface:
  display_name: "Human Readable Name"
  short_description: "创建一个完整 Agent Skill，并说明它的核心结果和适用边界。"
```

User-invoked 时追加：

```yaml
policy:
  allow_implicit_invocation: false
```

完成条件：SKILL.md 与 Codex 元数据都存在，所有模板占位符已替换，调用语义一致。

### 5. 判断扩展文件

| 情况 | 处理 |
| --- | --- |
| 多个步骤都会查询的短规则 | 放在 SKILL.md 的文件内参考章节 |
| 仅部分分支需要的长示例、checklist、格式或语言规范 | 放在同 Skill 目录的独立 Markdown，并从触发分支链接 |
| 确定性逻辑适合自动验证 | 放入 `scripts/`，说明输入、输出、错误和安全边界 |
| 无独立参考需求 | 只保留 SKILL.md 与必需的 `agents/openai.yaml` |

不要按固定 30 行阈值拆文件。拆分只有在降低主路径认知成本、隐藏分支专用信息或建立单一事实源时才成立。

完成条件：每个扩展文件都有可达 pointer，没有不可达资料和跨 Skill 深层相对链接。

### 6. 完成仓库注册

按仓库实际规则同步所有入口，至少检查：

- canonical Skill 目录。
- Claude plugin manifest。
- 顶层 README 能力表和显式调用名列表。
- 所属 Bucket README。
- User-invoked router，例如 `forgeflow:ask-forgeflow`。
- Codex Plugin 发行物或其他版本化发行物。
- 第三方来源与许可声明（如果发生复制或实质性改编）。

只编辑 canonical source；生成目录通过构建命令刷新，不手工双写。

完成条件：磁盘、manifest、README、Bucket、router 与发行物对同一组 Skill 达成一致。

### 7. 自检并修复

创建或修改后逐项检查；失败时先自动修复，再交付：

```text
[ ] frontmatter 有成对 --- 边界
[ ] name、目录名和注册名一致，且全局唯一
[ ] description 与 invocation 模式匹配，有区分性
[ ] Claude disable flag 与 Codex implicit policy 严格一致
[ ] agents/openai.yaml 满足 writing-for-agents 定义的带引号字段与长度契约
[ ] 文档结构服务于实际分支；没有为了模板而强制添加空章节
[ ] 工作流中的每个步骤都有边界与可检查完成条件；纯参考型 Skill 有等价的覆盖门禁
[ ] 无占位符、no-op、重复事实和不可达参考
[ ] 相对链接、被调用 Skill、脚本和命令可解析
[ ] 顶层 README、Bucket README、manifest、显式调用名列表和 router 已同步
[ ] 构建、仓库检查、插件校验和 diff whitespace 检查已运行
[ ] 第三方许可与来源记录完整
```

无法运行的验证必须给出原因和剩余风险，不能写成通过。

## 输出格式

```text
skills/<bucket>/<skill-name>/
  SKILL.md
  agents/
    openai.yaml
  <按需 reference.md>
  <按需 scripts/...>

注册更新：
- <manifest>
- <top README>
- <bucket README>
- <router / explicit invocation list>

验证：
- <command>: pass / fail / not run
```

在仓库任务中直接写入文件并验证；只有用户明确要求“只给模板”时，才用独立代码块返回每个文件。

## 禁止行为

- 为已有 Skill 的一个小分支复制出边界模糊的新 Skill。
- 输出缺少 `---` 边界或残留占位符的 frontmatter。
- 只设置 Claude 或 Codex 一端的 user-invoked 策略。
- 强迫所有 description 使用同一种格式，忽略调用模式。
- 用固定行数决定是否拆参考文件。
- 把主路径步骤藏进多个文件，让 Agent 来回拼接。
- 只创建 Skill 目录，不完成注册、router、构建和验证。
- 手工修改生成发行目录，制造双重事实源。
- 实质性迁移第三方内容却不保留许可和来源。

## 一句话原则

先建立独立、可达、可验证的能力边界，再把它完整接入两个 Agent 运行时。
