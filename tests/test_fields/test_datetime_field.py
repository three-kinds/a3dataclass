import unittest
from datetime import UTC, date, datetime, timedelta, timezone
from typing import cast
from unittest.mock import patch

from a3dataclass import errors, models
from a3dataclass.config import Config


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

    def test_generate_openapi_document(self):
        self.assertEqual(
            User.generate_openapi_document()["properties"]["created_time"],
            {"type": "string", "format": "date-time"},
        )

    def test_utc_mode(self):
        self.assertFalse(Config.UseUTC)
        with patch.object(Config, "UseUTC", True):
            user = User()

            # ISO 8601 string with Z suffix
            user.created_time = "2021-01-01T12:00:00.177249Z"
            self.assertEqual(cast(datetime, user.created_time).tzinfo, UTC)
            self.assertEqual(
                user.to_json()["created_time"], "2021-01-01T12:00:00.177249Z"
            )

            # ISO 8601 string with +08:00 offset is normalized to UTC
            user.created_time = "2021-01-01T20:00:00.177249+08:00"
            self.assertEqual(cast(datetime, user.created_time).tzinfo, UTC)
            self.assertEqual(cast(datetime, user.created_time).hour, 12)
            self.assertEqual(
                user.to_json()["created_time"], "2021-01-01T12:00:00.177249Z"
            )

            # Legacy naive string is still accepted and treated as UTC on output
            user.created_time = "2021-01-01T12:00:00.177249"
            self.assertIsNone(cast(datetime, user.created_time).tzinfo)
            self.assertEqual(
                user.to_json()["created_time"], "2021-01-01T12:00:00.177249Z"
            )

            # Naive datetime object is kept naive internally and treated as UTC on output
            user.created_time = datetime(2021, 1, 1, 12, 0, 0, 177249)
            self.assertIsNone(user.created_time.tzinfo)
            self.assertEqual(
                user.to_json()["created_time"], "2021-01-01T12:00:00.177249Z"
            )

            # Aware datetime object with non-UTC offset is normalized to UTC
            tz_plus_8 = timezone(timedelta(hours=8))
            user.created_time = datetime(2021, 1, 1, 20, 0, 0, 177249, tzinfo=tz_plus_8)
            self.assertEqual(user.created_time.tzinfo, UTC)
            self.assertEqual(user.created_time.hour, 12)
            self.assertEqual(
                user.to_json()["created_time"], "2021-01-01T12:00:00.177249Z"
            )

            # date object is converted to midnight UTC
            user.created_time = date(2021, 1, 1)
            self.assertEqual(
                user.to_json()["created_time"], "2021-01-01T00:00:00.000000Z"
            )

            # Invalid string raises ValidationError
            with self.assertRaises(errors.ValidationError) as cm:
                user.created_time = "not-a-datetime"
            self.assertIn("ISO 8601 / RFC 3339", str(cm.exception))

        self.assertFalse(Config.UseUTC)
