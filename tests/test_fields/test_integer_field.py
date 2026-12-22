import unittest
from decimal import Decimal

from a3dataclass import errors, models


class User(models.Dataclass):
    score = models.IntegerField(required=False)


class TestIntegerField(unittest.TestCase):
    def test_cast_to_python(self):
        user = User()

        # success
        for v in ["1", 1]:
            user.score = v
            self.assertTrue(isinstance(user.score, int))

        # failed
        with self.assertRaises(errors.ValidationError):
            user.score = "a"
        # Floats and decimals are rejected instead of being silently truncated
        with self.assertRaises(errors.ValidationError):
            user.score = 1.5  # type: ignore
        with self.assertRaises(errors.ValidationError):
            user.score = Decimal("1.5")  # type: ignore

    def test_choices(self):
        class _User(models.Dataclass):
            score = models.IntegerField(required=False, choices=[1, 2, 3])

        user = _User()
        with self.assertRaises(errors.ValidationError):
            user.score = 4

    def test_to_json(self):
        score = 1
        user = User()
        user.score = score
        self.assertEqual(user.to_json()["score"], score)

        user.score = None
        self.assertEqual(user.to_json()["score"], None)

    def test_generate_openapi_document(self):
        self.assertEqual(
            User.generate_openapi_document()["properties"]["score"],
            {"type": "integer", "format": "int64"},
        )

        field = models.IntegerField(min_value=1, max_value=10, choices=[1, 5, 10])
        self.assertEqual(
            field.generate_openapi_document(),
            {
                "type": "integer",
                "format": "int64",
                "minimum": 1,
                "maximum": 10,
                "enum": [1, 5, 10],
            },
        )

    def test_generate_meta_document(self):
        self.assertEqual(
            User.generate_meta_document()["fields"]["score"],
            {
                "class_name": "IntegerField",
                "verbose_name": None,
                "required": False,
                "description": None,
                "min_value": None,
                "max_value": None,
                "choices": None,
            },
        )

        field = models.IntegerField(min_value=1, max_value=10, choices=[1, 5, 10])
        meta = field.generate_meta_document()
        self.assertEqual(meta["min_value"], 1)
        self.assertEqual(meta["max_value"], 10)
        self.assertEqual(meta["choices"], [1, 5, 10])
