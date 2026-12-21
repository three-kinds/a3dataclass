import unittest
from decimal import Decimal

from a3dataclass import errors, models


class User(models.Dataclass):
    score = models.DecimalField(required=False)


class TestDecimalField(unittest.TestCase):
    def test_cast_to_python(self):
        user = User()

        # success
        for v in ["1.2", "1", Decimal("1.2")]:
            user.score = v
            self.assertTrue(isinstance(user.score, Decimal))

        # failed
        with self.assertRaises(errors.ValidationError):
            user.score = "a.b"

    def test_to_json(self):
        user = User()
        user.score = "1"
        self.assertEqual(user.to_json()["score"], "1")

        user.score = None
        self.assertIsNone(user.to_json()["score"])

    def test_min_max_value(self):
        class _User(models.Dataclass):
            score = models.DecimalField(min_value="1.5", max_value=Decimal("10.5"))

        user = _User()
        user.score = "1.5"
        user.score = Decimal("10.5")

        with self.assertRaises(errors.ValidationError):
            user.score = "1.4"
        with self.assertRaises(errors.ValidationError):
            user.score = "10.6"

    def test_generate_openapi_document(self):
        self.assertEqual(
            User.generate_openapi_document()["properties"]["score"],
            {"type": "string", "format": "decimal"},
        )

    def test_generate_meta_document(self):
        self.assertEqual(
            User.generate_meta_document()["fields"]["score"],
            {
                "class_name": "DecimalField",
                "verbose_name": None,
                "required": False,
                "description": None,
                "min_value": None,
                "max_value": None,
            },
        )

        field = models.DecimalField(min_value="1.5", max_value=Decimal("10.5"))
        meta = field.generate_meta_document()
        self.assertEqual(meta["min_value"], "1.5")
        self.assertEqual(meta["max_value"], "10.5")
