import unittest
from datetime import date, datetime

from a3dataclass import errors, models


class User(models.Dataclass):
    birthday = models.DateField(required=False)


class TestDateField(unittest.TestCase):
    def test_cast_to_python(self):
        user = User()

        # success
        for v in ["2021-01-01", date.today(), datetime(2021, 1, 1, 12, 30)]:
            user.birthday = v
            self.assertTrue(isinstance(user.birthday, date))
            self.assertFalse(isinstance(user.birthday, datetime))

        # failed
        with self.assertRaises(errors.ValidationError):
            user.birthday = "2021-13-01"

    def test_to_json(self):
        birthday = "2021-01-01"
        user = User()
        user.birthday = birthday
        self.assertEqual(user.to_json()["birthday"], birthday)

        user.birthday = None
        self.assertEqual(user.to_json()["birthday"], None)

    def test_generate_openapi_document(self):
        self.assertEqual(
            User.generate_openapi_document()["properties"]["birthday"],
            {"type": "string", "format": "date"},
        )
