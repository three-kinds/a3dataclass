import unittest

from a3dataclass import errors, models


class TestValueValidators(unittest.TestCase):
    def test_validators(self):
        class _User(models.Dataclass):
            age = models.IntegerField(min_value=0, max_value=100)

        user = _User()
        with self.assertRaises(errors.ValidationError):
            user.age = -1

        with self.assertRaises(errors.ValidationError):
            user.age = 1000

        # success
        user.age = 18
