# CONTEXT.md 格式

## 结构

```md
# {上下文名称}

{一到两句话描述这个上下文是什么、为什么存在。}

## Language

**Order**:
{对该术语的一到两句描述}
_Avoid_: Purchase, transaction

**Invoice**:
交付后发送给客户的付款请求。
_Avoid_: Bill, payment request

**Customer**:
下单的个人或组织。
_Avoid_: Client, buyer, account
```

## 规则

- **有立场。** 同一概念存在多个词时，选出最好的那个，其余列入 `_Avoid_`。
- **定义要紧凑。** 最多一到两句。定义它*是什么*，不是它做什么。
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

Skill 自行推断适用哪种结构：

- 存在 `CONTEXT-MAP.md`，读取它找到各上下文
- 只有根目录 `CONTEXT.md`，就是单一上下文
- 两者都不存在，第一个术语确定时惰性创建根目录 `CONTEXT.md`

存在多个上下文时，推断当前话题属于哪一个。不确定就问。
