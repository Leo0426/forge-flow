# 好测试与坏测试

## 好测试

**集成风格**：通过真实接口测试，而不是 mock 内部部分。

```typescript
// 好：测试可观察行为
test("user can checkout with valid cart", async () => {
  const cart = createCart();
  cart.add(product);
  const result = await checkout(cart, paymentMethod);
  expect(result.status).toBe("confirmed");
});
```

特征：

- 测试用户/调用方关心的行为
- 只使用公共 API
- 能经受内部重构
- 描述做什么，而不是怎么做
- 每个测试只有一个逻辑断言

## 坏测试

**实现细节测试**：与内部结构耦合。

```typescript
// 坏：测试实现细节
test("checkout calls paymentService.process", async () => {
  const mockPayment = jest.mock(paymentService);
  await checkout(cart, payment);
  expect(mockPayment.process).toHaveBeenCalledWith(cart.total);
});
```

危险信号：

- Mock 内部协作者
- 测试私有方法
- 断言调用次数/顺序
- 没有行为变化的重构会弄坏测试
- 测试名称描述怎么做，而不是做什么
- 通过外部手段而不是接口验证

```typescript
// 坏：绕过接口进行验证
test("createUser saves to database", async () => {
  await createUser({ name: "Alice" });
  const row = await db.query("SELECT * FROM users WHERE name = ?", ["Alice"]);
  expect(row).toBeDefined();
});

// 好：通过接口验证
test("createUser makes user retrievable", async () => {
  const user = await createUser({ name: "Alice" });
  const retrieved = await getUser(user.id);
  expect(retrieved.name).toBe("Alice");
});
```

## 独立的期望值

期望值要能揭示实现错误，不能让测试与实现共享同一个错误来源。对于汇总金额的例子：

```typescript
// 坏：把生产实现的求和算法再写一遍，无法发现两处共有的错误
const expected = items.reduce((sum, item) => sum + item.price, 0);
expect(total(items)).toBe(expected);

// 好：根据明确的业务例子，独立给出已知结果
expect(total([{ price: 10 }, { price: 5 }])).toBe(15);
```

复杂结果可来自独立验算的 fixture 或可信参考数据，并注明来源。属性测试可检查顺序无关、守恒等领域约束；允许计算测试关系，但不能用被测函数生成自己的 oracle。测试失败时先核对业务契约，不直接把 actual 复制为 expected。
