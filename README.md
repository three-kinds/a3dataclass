# a3dataclass

English | [简体中文](README_ZH.md)

`a3dataclass` is a library for JSON modeling, strict validation, and OpenAPI generation.

## 1. Features

- **Class-based JSON modeling**: Declare JSON structures as Python classes using `Dataclass` and field descriptors.
- **Full JSON-to-Python type mapping**: Supports all JSON types with `BooleanField`, `CharField`, `IntegerField`, `FloatField`, `DecimalField`, `DateField`, `DateTimeField`, `ListField`, `ObjectField`, and `DictField`.
- **Validation on assignment**: Values are cast to Python types and validated immediately during initialization (`Order(**data)`) or attribute assignment (`order.amount = "10.5"`).
- **Strict constraints & custom validators**: Built-in support for required fields, static or callable defaults, `choices`, `min_length` / `max_length`, `min_value` / `max_value`, `pattern`, `unique` list items, and custom field `validators`.
- **Model-level validation (`full_clean`)**: Override `_clean_model()` to perform cross-field validation when `full_clean()` or `to_json()` is called.
- **Unstructured dict support**: `DictField` accepts arbitrary JSON objects when strict key-level validation is not needed.
- **Model inheritance**: Subclass existing models to inherit fields or override them with new definitions.
- **OpenAPI schema generation**: Export OpenAPI 3.0 / 3.1 compatible schema documents with `generate_openapi_document()`.
- **Meta documents & dynamic models**: Export model definitions via `generate_meta_document()` and dynamically rebuild model classes with `build_variant_model_class_from_meta_document()`.
- **Precise error paths**: `ValidationError` reports the exact location of invalid data in nested objects and lists (e.g., `tags[1]: Value is not unique.`).

## 2. Installation

Requires **Python 3.11+**.

Install from PyPI with `pip`:

```bash
pip install a3dataclass
```

Or add it to your project with [uv](https://docs.astral.sh/uv/):

```bash
uv add a3dataclass
```

## 3. Quick Start

### Define models and validate data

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
        # Cross-field validation runs during full_clean() or to_json()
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

# JSON values are automatically cast to Python types
assert isinstance(order.amount, Decimal)
assert isinstance(order.shipping_address, Address)

# Serialize back to a JSON-compatible dict
print(json.dumps(order.to_json()))
# {"order_id": "ORD-1234", "amount": "99.50", "tags": ["new", "vip"], "shipping_address": {"city": "Shanghai", "zip_code": "200000"}}

# Invalid assignments raise ValidationError immediately
try:
    order.tags = ["a", "a"]
except errors.ValidationError as e:
    print(e)  # tags[1]: Value is not unique.

# Model-level validation runs on full_clean() or to_json()
try:
    Order(order_id="ORD-1234", amount="120.00").to_json()
except errors.ValidationError as e:
    print(e)  # shipping_address: Required for orders of 100 or more.
```

### Generate OpenAPI schemas

Call `generate_openapi_document()` on any `Dataclass` to get an OpenAPI 3.0 / 3.1 compatible schema:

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

### Optional: UTC datetimes and dynamic models

Enable `Config.UseUTC` to serialize `DateTimeField` values as UTC RFC 3339 strings (with a `Z` suffix) and parse ISO 8601 strings with timezone offsets:

```python
from a3dataclass.config import Config

Config.UseUTC = True  # Defaults to False
```

Use meta documents to dynamically create model variants at runtime:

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
