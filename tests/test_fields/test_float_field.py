import unittest

from a3dataclass import errors, models


class User(models.Dataclass):
    score = models.FloatField(required=False)


class TestFloatField(unittest.TestCase):
    def test_cast_to_python(self):
        user = User()

        # success
        for v in ["1.2", 1.2]:
            user.score = v
            self.assertTrue(isinstance(user.score, float))

        # failed
        with self.assertRaises(errors.ValidationError):
            user.score = "a.b"

    def test_to_json(self):
        score = 1.0
        user = User()
        user.score = score
        self.assertEqual(user.to_json()["score"], score)

        user.score = None
        self.assertEqual(user.to_json()["score"], None)
