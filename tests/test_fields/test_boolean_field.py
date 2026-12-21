import unittest

from a3dataclass import errors, models


class User(models.Dataclass):
    is_active = models.BooleanField()


class TestBooleanField(unittest.TestCase):
    def test_cast_to_python(self):
        user = User()

        # success
        for v in ["T", "True", "true", "1"]:
            user.is_active = v
            self.assertTrue(user.is_active)

        for v in ["F", "False", "false", "0"]:
            user.is_active = v
            self.assertFalse(user.is_active)

        for v in [True, False, 1, 0]:
            user.is_active = v
            self.assertEqual(user.is_active, bool(v))

        # failed
        with self.assertRaises(errors.ValidationError):
            user.is_active = "-a1"

    def test_to_json(self):
        user = User()
        user.is_active = True
        self.assertEqual(user.to_json()["is_active"], True)

    def test_generate_openapi_document(self):
        self.assertEqual(
            User.generate_openapi_document()["properties"]["is_active"],
            {"type": "boolean"},
        )

    def test_required(self):
        user = User()
        with self.assertRaises(errors.ValidationError):
            user.is_active = None

    def test_default(self):
        class _User1(models.Dataclass):
            is_active = models.BooleanField(default=True)

        class _User2(models.Dataclass):
            is_active = models.BooleanField(default=lambda: True)

        user = _User1()
        self.assertEqual(user.is_active, True)

        user = _User2()
        self.assertEqual(user.is_active, True)
