import unittest

from a3dataclass import errors, models


class User(models.Dataclass):
    score = models.IntegerField(required=False)


class TestIntegerField(unittest.TestCase):
    def test_cast_to_python(self):
        user = User()

        # success
        for v in ["1", 1]:
            user.score = v
            self.assertTrue(isinstance(user.score, int))

        # failed
        with self.assertRaises(errors.ValidationError):
            user.score = "a"

    def test_choices(self):
        class _User(models.Dataclass):
            score = models.IntegerField(required=False, choices=[1, 2, 3])

        user = _User()
        with self.assertRaises(errors.ValidationError):
            user.score = 4

    def test_to_json(self):
        score = 1
        user = User()
        user.score = score
        self.assertEqual(user.to_json()["score"], score)

        user.score = None
        self.assertEqual(user.to_json()["score"], None)
