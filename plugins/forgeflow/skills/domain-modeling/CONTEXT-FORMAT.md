# CONTEXT.md 格式

## 写入边界

本文件是 ForgeFlow 的 CONTEXT 格式与写入边界的权威参考。`CONTEXT.md` 记录稳定领域语言：术语定义、消歧，以及理解这些概念必需的领域关系。业务状态或不变量只有在解释领域概念所必需时才简要纳入；不扩展成完整状态机、验收清单或实现说明。

| 新发现 | 记录位置 |
| --- | --- |
| 稳定领域术语、概念关系及必要的语义约束 | 当前上下文的 `CONTEXT.md` |
| 技术接口前后置条件、错误模式、缓存策略、代码模块职责 | 现有模块文档或本次规格／任务说明 |
| 完整业务流程、状态转换、验收场景 | 本次 PRD／规格或已有业务说明 |
| 难以逆转、脱离上下文会费解且有真实权衡的架构决策 | 按 [ADR 格式](ADR-FORMAT.md) 记录 |

先使用仓库已有文档位置；没有值得长期保留的新知识就不创建文件。不能仅因“接口或模块发生变化”就写入 CONTEXT，也不把所有技术记录升级成 ADR。

## 结构

```md
# {上下文名称}

{一到两句话描述这个上下文是什么、为什么存在。}

## Language

**Order**:
{对该术语的一到两句描述}
_Avoid_: Purchase, transaction

**Invoice**:
交付 **Order** 后发给 **Customer** 的付款请求。
_Avoid_: Bill, payment request

**Customer**:
下单的个人或组织。
_Avoid_: Client, buyer, account
```

## 规则

- **有立场。** 同一概念存在多个词时，选出最好的那个，其余列入 `_Avoid_`。
- **定义要紧凑。** 最多一到两句。定义它*是什么*，不是它做什么。
- 定义涉及同一术语表的其他概念时，将对应的规范名称加粗，用一句话说清两者的关系。
- **只收录本项目上下文特有的术语。** 通用编程概念（超时、错误类型、工具模式）不属于这里，哪怕项目大量使用。加入术语之前先问：这是本上下文独有的概念，还是通用编程概念？只有前者才收录。
- **出现自然聚类时用子标题分组。** 如果所有术语属于同一个内聚区域，平铺列表也可以。

## 单上下文与多上下文仓库

**单一上下文（大多数仓库）：** 仓库根目录一个 `CONTEXT.md`。

**多上下文：** 根目录的 `CONTEXT-MAP.md` 列出所有上下文、它们的位置以及相互关系：

```md
# Context Map

## Contexts

- [Ordering](./src/ordering/CONTEXT.md) — 接收和跟踪客户订单
- [Billing](./src/billing/CONTEXT.md) — 生成发票并处理支付
- [Fulfillment](./src/fulfillment/CONTEXT.md) — 管理仓库拣货和发货

## Relationships

- **Ordering → Fulfillment**：Ordering 发出 `OrderPlaced` 事件；Fulfillment 消费后开始拣货
- **Fulfillment → Billing**：Fulfillment 发出 `ShipmentDispatched` 事件；Billing 消费后生成发票
- **Ordering ↔ Billing**：共享 `CustomerId` 和 `Money` 类型
```

沿用仓库已配置的术语表及地图路径。没有配置且使用 ForgeFlow 默认命名时，按以下线索确定布局：

- 存在 `CONTEXT-MAP.md`，读取它找到各上下文
- 只有根目录 `CONTEXT.md`，就是单一上下文
- 两者都不存在，第一个术语确定时惰性创建根目录 `CONTEXT.md`

存在多个上下文时，推断当前话题属于哪一个。不确定就问。
