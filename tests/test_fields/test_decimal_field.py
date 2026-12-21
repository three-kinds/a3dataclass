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
