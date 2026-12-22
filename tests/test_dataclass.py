import unittest
from decimal import Decimal
from unittest.mock import patch

from a3dataclass import errors, models
from a3dataclass.dataclass import Dataclass, _all_inner_fields_classes


class TestDataclass(unittest.TestCase):
    def test_init_and_str(self):
        class User(models.Dataclass):
            name = models.CharField()
            age = models.IntegerField(required=False)

        user = User(name="Alice", age="18", unknown_field="ignored")
        self.assertEqual(str(user), "[NOT-FULL-CLEANED]User")
        self.assertEqual(user.name, "Alice")
        self.assertEqual(user.age, 18)
        self.assertFalse(hasattr(user, "unknown_field"))

        user.full_clean()
        self.assertEqual(str(user), "User")

    def test_inheritance_and_field_override(self):
        class Base(models.Dataclass):
            name = models.CharField(max_length=10)
            value = models.IntegerField()

        class Middle(Base):
            value = models.CharField()
            extra = models.BooleanField(required=False)

        class Leaf(Middle):
            leaf_field = models.IntegerField(required=False)

        # Subclass fields come first, followed by non-overridden parent fields
        self.assertEqual(list(Base.get_fields().keys()), ["name", "value"])
        self.assertEqual(list(Middle.get_fields().keys()), ["value", "extra", "name"])
        self.assertEqual(
            list(Leaf.get_fields().keys()), ["leaf_field", "value", "extra", "name"]
        )

        # Parent fields are deep-copied into subclasses
        self.assertIsNot(Leaf.get_fields()["name"], Base.get_fields()["name"])
        self.assertEqual(Leaf.get_fields()["name"].get_field_name(), "name")
        self.assertIsInstance(Leaf.get_fields()["value"], models.CharField)
        self.assertIsInstance(Base.get_fields()["value"], models.IntegerField)

        leaf = Leaf(name="Bob", value=123, extra="true", leaf_field="7")
        self.assertEqual(
            leaf.to_json(),
            {"name": "Bob", "value": "123", "extra": True, "leaf_field": 7},
        )

        # Non-Dataclass mixins in the MRO are ignored when collecting fields
        class AuditMixin:
            pass

        class WithMixin(Middle, AuditMixin):
            pass

        self.assertEqual(
            list(WithMixin.get_fields().keys()), ["value", "extra", "name"]
        )

    def test_full_clean_and_custom_clean_model(self):
        class User(models.Dataclass):
            name = models.CharField()
            nickname = models.CharField(required=False)
            tags = models.ListField(models.CharField(), required=False)

            def _clean_model(self):
                if self.name == "invalid":
                    raise errors.ValidationError(
                        "name", "Invalid name in _clean_model."
                    )

        user = User(name="Alice", tags=["a", "b"])
        self.assertFalse(user._has_full_cleaned)
        user.full_clean()
        self.assertTrue(user._has_full_cleaned)

        # Calling full_clean again is a no-op
        user.full_clean()
        self.assertTrue(user._has_full_cleaned)

        # Assigning a field resets _has_full_cleaned so full_clean runs again
        user.nickname = "Al"
        self.assertFalse(user._has_full_cleaned)
        user.full_clean()
        self.assertTrue(user._has_full_cleaned)

        bad_user = User(name="invalid")
        with self.assertRaises(errors.ValidationError) as cm:
            bad_user.full_clean()
        self.assertEqual(str(cm.exception), "name: Invalid name in _clean_model.")
        self.assertFalse(bad_user._has_full_cleaned)

        with self.assertRaises(errors.ValidationError):
            bad_user.to_json()
        self.assertFalse(bad_user._has_full_cleaned)

    def test_generate_openapi_document(self):
        class Profile(models.Dataclass):
            bio = models.CharField(required=False, max_length=100)

        class User(models.Dataclass):
            name = models.CharField(
                verbose_name="Name",
                description="User name",
                min_length=2,
                max_length=20,
            )
            age = models.IntegerField(
                required=False, min_value=0, max_value=150, choices=[18, 20]
            )
            score = models.FloatField(required=False, default=1.5)
            balance = models.DecimalField(required=False)
            is_active = models.BooleanField(default=lambda: True)
            birthday = models.DateField(required=False)
            created_at = models.DateTimeField(required=False)
            tags = models.ListField(
                models.CharField(),
                required=False,
                min_length=1,
                max_length=5,
                unique=True,
            )
            profile = models.ObjectField(Profile, required=False)
            metadata = models.DictField(required=False)

        doc = User.generate_openapi_document()
        self.assertEqual(doc["type"], "object")
        self.assertEqual(doc["required"], ["name", "is_active"])
        self.assertEqual(
            doc["properties"]["name"],
            {
                "type": "string",
                "title": "Name",
                "description": "User name",
                "minLength": 2,
                "maxLength": 20,
            },
        )
        self.assertEqual(
            doc["properties"]["age"],
            {
                "type": "integer",
                "format": "int64",
                "minimum": 0,
                "maximum": 150,
                "enum": [18, 20],
            },
        )
        self.assertEqual(
            doc["properties"]["score"],
            {"type": "number", "format": "float", "default": 1.5},
        )
        self.assertEqual(
            doc["properties"]["balance"], {"type": "string", "format": "decimal"}
        )
        self.assertEqual(
            doc["properties"]["is_active"],
            {"type": "boolean", "default": True},
        )
        self.assertEqual(
            doc["properties"]["birthday"], {"type": "string", "format": "date"}
        )
        self.assertEqual(
            doc["properties"]["created_at"], {"type": "string", "format": "date-time"}
        )
        self.assertEqual(
            doc["properties"]["tags"],
            {
                "type": "array",
                "items": {"type": "string"},
                "minItems": 1,
                "maxItems": 5,
                "uniqueItems": True,
            },
        )
        self.assertEqual(
            doc["properties"]["profile"],
            {
                "type": "object",
                "properties": {
                    "bio": {
                        "type": "string",
                        "maxLength": 100,
                    }
                },
            },
        )
        self.assertEqual(doc["properties"]["metadata"], {"type": "object"})

    def test_meta_document_round_trip(self):
        class Address(models.Dataclass):
            city = models.CharField(min_length=2)
            zip_code = models.CharField(required=False, pattern=r"^\d{6}$")

        class User(models.Dataclass):
            name = models.CharField(choices=["Alice", "Bob"])
            age = models.IntegerField(min_value=0, max_value=120, choices=[18, 19, 20])
            height = models.FloatField(min_value=0.5, max_value=3.0)
            weight = models.DecimalField(min_value="30.5", max_value=Decimal("200.5"))
            optional_decimal = models.DecimalField(required=False)
            tags = models.ListField(
                models.IntegerField(min_value=1),
                min_length=1,
                max_length=3,
                unique=True,
            )
            address = models.ObjectField(Address)
            addresses = models.ListField(models.ObjectField(Address), required=False)
            extra = models.DictField(required=False)
            birthday = models.DateField(required=False)
            created_at = models.DateTimeField(required=False)
            is_active = models.BooleanField(required=False)

        meta = User.generate_meta_document()
        self.assertEqual(meta, User.generate_meta_document())

        with patch.dict(_all_inner_fields_classes, {}, clear=True):
            # First build populates the inner field class cache
            variant_user_cls = (
                models.Dataclass.build_variant_model_class_from_meta_document(meta)
            )
            # Second build reuses the populated cache
            named_user_cls = (
                models.Dataclass.build_variant_model_class_from_meta_document(
                    meta, class_name="NamedUser"
                )
            )

        self.assertEqual(variant_user_cls.__name__, "Variant")
        self.assertEqual(named_user_cls.__name__, "NamedUser")

        user = variant_user_cls(
            name="Alice",
            age=18,
            height="1.75",
            weight="60.5",
            tags=["1", 2],
            address={"city": "Shanghai", "zip_code": "200000"},
            addresses=[{"city": "Beijing"}],
            extra={"k": "v"},
        )
        self.assertEqual(
            user.to_json(),
            {
                "name": "Alice",
                "age": 18,
                "height": 1.75,
                "weight": "60.5",
                "optional_decimal": None,
                "tags": [1, 2],
                "address": {"city": "Shanghai", "zip_code": "200000"},
                "addresses": [{"city": "Beijing", "zip_code": None}],
                "extra": {"k": "v"},
                "birthday": None,
                "created_at": None,
                "is_active": None,
            },
        )

        # Validators on nested list element fields are preserved
        with self.assertRaises(errors.ValidationError):
            variant_user_cls(
                name="Alice",
                age=18,
                height=1.75,
                weight="60.5",
                tags=[1, 1],
                address={"city": "Shanghai"},
            )

        # Validators on nested object fields are preserved
        with self.assertRaises(errors.ValidationError):
            variant_user_cls(
                name="Alice",
                age=18,
                height=1.75,
                weight="60.5",
                tags=[1],
                address={"city": "Shanghai", "zip_code": "abc"},
            )

    def test_build_variant_uses_rebuilt_descriptors(self):
        class User(models.Dataclass):
            name = models.CharField(min_length=2)

        meta = User.generate_meta_document()
        meta["fields"]["name"]["min_length"] = 5
        meta["fields"]["age"] = {"class_name": "IntegerField", "min_value": 18}

        for base_cls in (models.Dataclass, User):
            with self.subTest(base_cls=base_cls):
                variant_cls = base_cls.build_variant_model_class_from_meta_document(
                    meta
                )
                user = variant_cls(name="Alice", age="20")
                self.assertEqual(user.to_json(), {"name": "Alice", "age": 20})

                with self.assertRaises(errors.ValidationError):
                    variant_cls(name="Bob", age=20)
                with self.assertRaises(errors.ValidationError):
                    variant_cls(name="Alice", age=15)

    def test_unknown_inner_field_class(self):
        with self.assertRaises(AssertionError) as cm:
            Dataclass.build_variant_model_class_from_meta_document(
                {"fields": {"x": {"class_name": "NotAField"}}}
            )
        self.assertIn("Unknown inner field class: NotAField", str(cm.exception))
