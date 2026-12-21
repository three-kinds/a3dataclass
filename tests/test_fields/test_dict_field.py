import unittest

from a3dataclass import errors, models


class User(models.Dataclass):
    others = models.DictField()


class TestDictField(unittest.TestCase):
    def test_cast_to_python(self):
        user = User()

        # success
        user.others = {}
        self.assertTrue(isinstance(user.others, dict))

        # failed
        with self.assertRaises(errors.ValidationError):
            user.others = "123"  # type: ignore

    def test_to_json(self):
        user = User()
        user.others = {}
        self.assertEqual(user.to_json()["others"], {})

    def test_generate_openapi_document(self):
        self.assertEqual(
            User.generate_openapi_document()["properties"]["others"],
            {"type": "object"},
        )
