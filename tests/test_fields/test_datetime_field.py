import unittest
from datetime import date, datetime

from a3dataclass import errors, models


class User(models.Dataclass):
    created_time = models.DateTimeField(required=False)


class TestDateTimeField(unittest.TestCase):
    def test_cast_to_python(self):
        user = User()

        # success
        for v in ["2021-01-01T12:00:00.177249", datetime.now(), date.today()]:
            user.created_time = v
            self.assertTrue(isinstance(user.created_time, datetime))

        # failed
        with self.assertRaises(errors.ValidationError):
            user.created_time = "2021-13-01 12:00:00"

    def test_to_json(self):
        created_time = "2021-01-01T12:00:00.177249"
        user = User()
        user.created_time = created_time
        self.assertEqual(user.to_json()["created_time"], created_time)

        user.created_time = None
        self.assertEqual(user.to_json()["created_time"], None)
