import re
import unittest

from a3dataclass import errors, models, validators


class T(unittest.TestCase):
    def test_pattern(self):
        class _User(models.Dataclass):
            code = models.CharField(
                validators=[
                    validators.RegexValidator(
                        pattern="^HI-[0-9]{4}$",
                        error_message="Code must be in format HI-1234.",
                    )
                ]
            )

        user = _User()
        user.code = "HI-1234"

        with self.assertRaises(errors.ValidationError):
            user.code = "hi-1234"

    def test_flags(self):
        class _User(models.Dataclass):
            code = models.CharField(
                validators=[
                    validators.RegexValidator(
                        pattern="^HI-[0-9]{4}$",
                        flags=re.IGNORECASE,
                        error_message="Code must be in format HI-1234.",
                    )
                ]
            )

        user = _User()
        user.code = "HI-1234"
        user.code = "hi-1234"

        with self.assertRaises(errors.ValidationError):
            user.code = "xx-1234"

    def test_inverse_match(self):
        error_message = "Please use better password."

        class _User(models.Dataclass):
            password = models.CharField(
                validators=[
                    validators.RegexValidator(
                        pattern="12345",
                        flags=0,
                        inverse_match=True,
                        error_message=error_message,
                    )
                ]
            )

        user = _User()
        with self.assertRaises(errors.ValidationError) as e:
            user.password = "123456"
        self.assertIn(error_message, str(e.exception))
        # success
        user.password = "abc123"

    def test_default_arguments(self):
        validator = validators.RegexValidator()
        validator("anything")

        inverse_validator = validators.RegexValidator(inverse_match=True)
        with self.assertRaises(validators.ValidatorError) as cm:
            inverse_validator("anything")
        self.assertEqual(str(cm.exception), "Enter a valid value.")
