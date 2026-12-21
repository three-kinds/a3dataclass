# a3dataclass

[English](README.md) | 简体中文

`a3dataclass` 是一个用于 JSON 建模、严格校验和 OpenAPI 文档生成的库。

## 1. 特性

- **类式 JSON 建模**：使用 `Dataclass` 类与字段描述符（Field）以 Python 类的形式声明 JSON 结构。
- **完整的 JSON 与 Python 类型映射**：通过 `BooleanField`、`CharField`、`IntegerField`、`FloatField`、`DecimalField`、`DateField`、`DateTimeField`、`ListField`、`ObjectField` 与 `DictField` 支持全部 JSON 类型。
- **赋值即校验**：在初始化（`Order(**data)`）或属性赋值（`order.amount = "10.5"`）时，立即将值转换为对应的 Python 类型并进行校验。
- **丰富的内置约束与自定义验证器**：内置必填字段、静态默认值或可调用默认值（`default`）、`choices`、`min_length` / `max_length`、`min_value` / `max_value`、`pattern`、列表元素去重（`unique`）以及自定义字段 `validators` 等能力。
- **模型级校验（`full_clean`）**：重写 `_clean_model()`，可在 `full_clean()` 或 `to_json()` 被调用时执行跨字段校验。
- **支持不严格校验的字典字段**：当不需要严格的键级校验时，`DictField` 可接受任意的 JSON 对象。
- **模型继承**：可通过继承现有模型复用字段，或用新的字段定义覆盖原有字段。
- **OpenAPI 文档导出**：使用 `generate_openapi_document()` 导出兼容 OpenAPI 3.0 / 3.1 的 Schema 文档。
- **元文档与动态模型**：使用 `generate_meta_document()` 导出模型定义，并通过 `build_variant_model_class_from_meta_document()` 动态重建模型类。
- **精确的错误路径**：`ValidationError` 能精确定位嵌套对象和列表中数据的具体位置（例如 `tags[1]: Value is not unique.`）。

## 2. 安装

要求 **Python 3.11+**。

使用 `pip` 从 PyPI 安装：

```bash
pip install a3dataclass
```

或使用 [uv](https://docs.astral.sh/uv/) 添加到项目中：

```bash
uv add a3dataclass
```

## 3. 快速上手

### 定义模型并校验数据

```python
import json
from decimal import Decimal

from a3dataclass import errors, models


class Address(models.Dataclass):
    city = models.CharField(min_length=2)
    zip_code = models.CharField(required=False, pattern=r"^\d{6}$")


class Order(models.Dataclass):
    order_id = models.CharField(pattern=r"^ORD-[0-9]{4}$")
    amount = models.DecimalField(min_value="0.01")
    tags = models.ListField(
        models.CharField(), max_length=3, unique=True, required=False
    )
    shipping_address = models.ObjectField(Address, required=False)

    def _clean_model(self):
        # 跨字段校验会在 full_clean() 或 to_json() 时执行
        if self.shipping_address is None and self.amount >= Decimal("100"):
            raise errors.ValidationError(
                "shipping_address", "Required for orders of 100 or more."
            )


order = Order(
    order_id="ORD-1234",
    amount="99.50",
    tags=["new", "vip"],
    shipping_address={"city": "Shanghai", "zip_code": "200000"},
)

# JSON 值会被自动转换为对应的 Python 类型
assert isinstance(order.amount, Decimal)
assert isinstance(order.shipping_address, Address)

# 序列化为 JSON 兼容的字典
print(json.dumps(order.to_json()))
# {"order_id": "ORD-1234", "amount": "99.50", "tags": ["new", "vip"], "shipping_address": {"city": "Shanghai", "zip_code": "200000"}}

# 非法赋值会立即抛出 ValidationError
try:
    order.tags = ["a", "a"]
except errors.ValidationError as e:
    print(e)  # tags[1]: Value is not unique.

# 模型级校验会在 full_clean() 或 to_json() 时执行
try:
    Order(order_id="ORD-1234", amount="120.00").to_json()
except errors.ValidationError as e:
    print(e)  # shipping_address: Required for orders of 100 or more.
```

### 导出 OpenAPI 文档

对任意 `Dataclass` 调用 `generate_openapi_document()`，即可得到兼容 OpenAPI 3.0 / 3.1 的 Schema：

```python
print(json.dumps(Address.generate_openapi_document(), indent=2))
```

```json
{
  "type": "object",
  "properties": {
    "city": {
      "type": "string",
      "minLength": 2
    },
    "zip_code": {
      "type": "string",
      "pattern": "^\\d{6}$"
    }
  },
  "required": [
    "city"
  ]
}
```

### 可选：UTC 时间与动态模型

开启 `Config.UseUTC` 后，`DateTimeField` 的值会以 UTC RFC 3339 格式（带 `Z` 后缀）序列化，并可解析带时区偏移的 ISO 8601 字符串：

```python
from a3dataclass.config import Config

Config.UseUTC = True  # 默认为 False
```

使用元文档在运行时动态创建模型变体：

```python
class Event(models.Dataclass):
    name = models.CharField(min_length=3)
    created_at = models.DateTimeField()


meta = Event.generate_meta_document()
VariantEvent = models.Dataclass.build_variant_model_class_from_meta_document(
    meta, class_name="VariantEvent"
)

event = VariantEvent(name="Launch", created_at="2026-12-21T12:00:00Z")
print(event.to_json())
# {'name': 'Launch', 'created_at': '2026-12-21T12:00:00.000000Z'}
```
