# 分诊标签

ForgeFlow skills 用两个类别 roles 加六个状态 roles 表达分诊结果。此文件将这些 roles 映射到本仓库 issue tracker 实际使用的 label 字符串。每个已分诊的 issue 恰好携带一个类别角色和一个状态角色。

## 类别角色

| ForgeFlow 规范 role | 本仓库 label  | 含义             |
| ------------------- | ------------- | ---------------- |
| `bug`               | `bug`         | 某处坏了         |
| `enhancement`       | `enhancement` | 新功能或改进     |

## 状态角色

| ForgeFlow 规范 role | 本仓库 label      | 含义                                         |
| ------------------- | ----------------- | -------------------------------------------- |
| `needs-triage`      | `needs-triage`    | 新进入，待维护者评估并路由                   |
| `needs-info`        | `needs-info`      | 阻塞：等待报告者补充，补齐后回流 needs-triage |
| `ready-for-agent`   | `ready-for-agent` | 已明确，Agent 可无人工干预直接领取           |
| `ready-for-human`   | `ready-for-human` | 需要人工参与，Agent 不得独立完成                 |
| `wontfix`           | `wontfix`         | 终态：主动拒绝，不会处理                     |
| `resolved`          | `resolved`        | 终态：正常处理完毕                           |

## 状态流转

```
新 issue
   needs-triage
         needs-info (补齐后) needs-triage
         ready-for-agent (处理完) resolved
         ready-for-human (处理完) resolved
         wontfix
```

## 使用说明

- 修改“本仓库 label”列以匹配你实际使用的 label 字符串。
- 当 skill 提到某个 role（例如"应用 ready-for-agent triage label"）时，使用此表右侧列对应的字符串。
- `needs-info` 信息补齐后必须回流至 `needs-triage`，不可直接跳转至 `ready-for-*`。
- 普通实现队列中，Agent 只领取依赖已满足的 `ready-for-agent` issue，`ready-for-human` 交给人类。带 `wayfinder:` 标签的决策 tickets 走独立探路协议，不纳入此队列；本地沿用 `Status:` 记录生命周期，HITL 由 Agent 主持与人对话，不得代替人决策。
