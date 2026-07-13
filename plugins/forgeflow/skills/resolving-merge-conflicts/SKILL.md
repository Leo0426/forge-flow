---
name: resolving-merge-conflicts
description: 当需要解决进行中的 git merge/rebase 冲突时使用。
---

1. **查看 merge/rebase 的当前状态。** 检查 git 历史和冲突文件。

2. **为每处冲突找到一手来源。** 深入理解每个变更为什么被做出、原始意图是什么。阅读 commit message，查看 PR，查看最初的 issue/ticket。

3. **逐个 hunk 解决。** 尽可能同时保留双方意图。确实不兼容时，选择符合本次 merge 既定目标的一方，并记下取舍。**不要**发明新行为。永远解决冲突；绝不 `--abort`。

4. 找到项目的**自动化检查**并运行——通常是 typecheck、测试、格式化，按此顺序。修复 merge 造成的破坏。

5. **完成 merge/rebase。** 暂存所有内容并提交。如果是 rebase，持续 continue 直到所有 commit 都完成 rebase。
