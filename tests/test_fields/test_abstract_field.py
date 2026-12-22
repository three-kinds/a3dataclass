import unittest
from typing import Any

from a3dataclass import models
from a3dataclass.fields.abstract_field import AbstractField
from a3dataclass.fields.utils import set_nonempty_kv


class _ConcreteField(AbstractField[str]):
    def _cast_to_python(self, value: Any) -> str:
        return str(value)

    def to_json(self, cleaned_value: str | None) -> str | None:
        return cleaned_value

    def _get_json_type(self) -> str:
        return "string"

    def _get_openapi_format(self) -> str | None:
        return None


class TestAbstractField(unittest.TestCase):
    def test_abstract_methods_raise_not_implemented(self):
        field = _ConcreteField()
        with self.assertRaises(NotImplementedError):
            AbstractField._cast_to_python(field, "value")  # pyright: ignore[reportAbstractUsage]
        with self.assertRaises(NotImplementedError):
            AbstractField.to_json(field, "value")  # pyright: ignore[reportAbstractUsage]
        with self.assertRaises(NotImplementedError):
            AbstractField._get_json_type(field)  # pyright: ignore[reportAbstractUsage]
        with self.assertRaises(NotImplementedError):
            AbstractField._get_openapi_format(field)  # pyright: ignore[reportAbstractUsage]

    def test_field_name_and_contribute_to_cls(self):
        field = models.CharField()
        self.assertEqual(field.get_field_name(), "")

        class User(models.Dataclass):
            name = field

        self.assertEqual(field.get_field_name(), "name")
        self.assertIs(field._owner, User)
        # Class-level access returns the field itself
        self.assertIs(User.name, field)

    def test_openapi_document_with_defaults_and_metadata(self):
        class User(models.Dataclass):
            role = models.CharField(
                verbose_name="Role",
                description="User role",
                default="admin",
                required=False,
            )
            token = models.CharField(default=lambda: "generated", required=False)
            empty = models.CharField(verbose_name="", description="", required=False)

        doc = User.generate_openapi_document()
        self.assertEqual(
            doc["properties"]["role"],
            {
                "type": "string",
                "title": "Role",
                "description": "User role",
                "default": "admin",
            },
        )
        self.assertEqual(doc["properties"]["token"]["default"], "generated")
        self.assertNotIn("title", doc["properties"]["empty"])
        self.assertNotIn("description", doc["properties"]["empty"])
        self.assertNotIn("default", doc["properties"]["empty"])

    def test_meta_document(self):
        field = _ConcreteField(verbose_name="Name", description="Desc", required=False)
        self.assertEqual(
            field.generate_meta_document(),
            {
                "class_name": "_ConcreteField",
                "verbose_name": "Name",
                "required": False,
                "description": "Desc",
            },
        )

    def test_set_nonempty_kv(self):
        d = {}
        set_nonempty_kv(d, "none", None)
        set_nonempty_kv(d, "empty", "")
        set_nonempty_kv(d, "zero", 0)
        set_nonempty_kv(d, "false", False)
        set_nonempty_kv(d, "value", "x")
        self.assertEqual(d, {"zero": 0, "false": False, "value": "x"})
