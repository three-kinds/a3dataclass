import unittest

from a3dataclass import errors, models, validators
from a3dataclass.validators.abstract_limit_validator import AbstractIntLimitValidator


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

    def test_abstract_limit_validator_not_implemented(self):
        validator = validators.MinValueValidator(1)
        with self.assertRaises(NotImplementedError):
            AbstractIntLimitValidator._clean(validator, 1)  # pyright: ignore[reportAbstractUsage]
        with self.assertRaises(NotImplementedError):
            AbstractIntLimitValidator._check_if_valid(  # pyright: ignore[reportAbstractUsage]
                validator, 1, 1
            )
        with self.assertRaises(NotImplementedError):
            AbstractIntLimitValidator._get_error_message(validator, 1)  # pyright: ignore[reportAbstractUsage]
