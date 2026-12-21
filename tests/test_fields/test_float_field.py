import unittest

from a3dataclass import errors, models


class User(models.Dataclass):
    score = models.FloatField(required=False)


class TestFloatField(unittest.TestCase):
    def test_cast_to_python(self):
        user = User()

        # success
        for v in ["1.2", 1.2, 1]:
            user.score = v
            self.assertTrue(isinstance(user.score, float))

        # failed
        with self.assertRaises(errors.ValidationError):
            user.score = "a.b"

    def test_to_json(self):
        score = 1.0
        user = User()
        user.score = score
        self.assertEqual(user.to_json()["score"], score)

        user.score = None
        self.assertEqual(user.to_json()["score"], None)

    def test_min_max_value(self):
        class _User(models.Dataclass):
            score = models.FloatField(min_value=1.5, max_value=10.5)

        user = _User()
        user.score = 1.5
        user.score = 10.5

        with self.assertRaises(errors.ValidationError):
            user.score = 1.4
        with self.assertRaises(errors.ValidationError):
            user.score = 10.6

    def test_generate_openapi_document(self):
        self.assertEqual(
            User.generate_openapi_document()["properties"]["score"],
            {"type": "number", "format": "float"},
        )

        field = models.FloatField(min_value=1.5, max_value=10.5)
        self.assertEqual(
            field.generate_openapi_document(),
            {
                "type": "number",
                "format": "float",
                "minimum": 1.5,
                "maximum": 10.5,
            },
        )

    def test_generate_meta_document(self):
        self.assertEqual(
            User.generate_meta_document()["fields"]["score"],
            {
                "class_name": "FloatField",
                "verbose_name": None,
                "required": False,
                "description": None,
                "min_value": None,
                "max_value": None,
            },
        )

        field = models.FloatField(min_value=1.5, max_value=10.5)
        meta = field.generate_meta_document()
        self.assertEqual(meta["min_value"], 1.5)
        self.assertEqual(meta["max_value"], 10.5)
