---
name: handoff
description: 把当前对话压缩成一份交接文档，供另一个 agent 接手继续工作。
argument-hint: "下一个会话将用来做什么？"
disable-model-invocation: true
---

撰写一份交接文档，总结当前对话，让一个全新的 agent 能接续工作。保存到用户操作系统的临时目录——不要放进当前工作区。

文档中包含一个"建议 skills"章节，列出接手的 agent 应该调用的 skills。

不要复制已被其他产物（spec、计划、ADR、issue、commit、diff）捕获的内容。改为通过路径或 URL 引用它们。

删除所有敏感信息，例如 API key、密码或个人身份信息。

如果用户传了参数，把它当作下一个会话工作重点的描述，据此裁剪文档内容。
