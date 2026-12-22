import unittest

from a3dataclass import errors, models


class TestLengthValidators(unittest.TestCase):
    def test_validators(self):
        class _User(models.Dataclass):
            name = models.CharField(min_length=3, max_length=8)

        user = _User()
        with self.assertRaises(errors.ValidationError):
            user.name = "a" * 2

        with self.assertRaises(errors.ValidationError):
            user.name = "a" * 10

        # success
        user.name = "aaabbb"
