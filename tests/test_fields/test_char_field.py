import unittest

from a3dataclass import errors, models


class User(models.Dataclass):
    name = models.CharField()


class TestCharField(unittest.TestCase):
    def test_choices(self):
        male = "male"
        female = "female"

        class _User(models.Dataclass):
            gender = models.CharField(choices=[male, female])

        user = _User()
        user.gender = female

        with self.assertRaises(errors.ValidationError) as e:
            user.gender = "xxx"
        self.assertIn("choice", str(e.exception))

    def test_cast_to_python(self):
        user = User()
        user.name = 1
        self.assertEqual(user.name, "1")

    def test_to_json(self):
        user = User()
        user.name = "Alice"
        self.assertEqual(user.to_json()["name"], "Alice")

    def test_pattern(self):
        class _User(models.Dataclass):
            code = models.CharField(pattern=r"^[A-Z]{2}$")

        user = _User()
        user.code = "AB"
        with self.assertRaises(errors.ValidationError):
            user.code = "ab"

    def test_generate_openapi_document(self):
        self.assertEqual(
            User.generate_openapi_document()["properties"]["name"],
            {"type": "string"},
        )

        class _User(models.Dataclass):
            code = models.CharField(
                min_length=2, max_length=4, pattern=r"^[A-Z]+$", choices=["AB", "ABC"]
            )

        self.assertEqual(
            _User.generate_openapi_document()["properties"]["code"],
            {
                "type": "string",
                "minLength": 2,
                "maxLength": 4,
                "pattern": r"^[A-Z]+$",
                "enum": ["AB", "ABC"],
            },
        )

    def test_generate_meta_document(self):
        self.assertEqual(
            User.generate_meta_document()["fields"]["name"],
            {
                "class_name": "CharField",
                "verbose_name": None,
                "required": True,
                "description": None,
                "min_length": None,
                "max_length": None,
                "choices": None,
                "pattern": None,
            },
        )

        field = models.CharField(choices=["a", "b"])
        self.assertEqual(field.generate_meta_document()["choices"], ["a", "b"])
