import unittest

from a3dataclass import errors, models


class User(models.Dataclass):
    score_list = models.ListField(
        models.IntegerField(), min_length=1, max_length=3, required=False, unique=True
    )


class TestListField(unittest.TestCase):
    def test_cast_to_python(self):
        user = User()

        # success
        for v in [["1", "2"], [1, 2], [1, "2"]]:
            user.score_list = v
            self.assertTrue(isinstance(user.score_list, list))

        # failed
        with self.assertRaises(errors.ValidationError):
            user.score_list = {1, 2}  # type: ignore

        with self.assertRaises(errors.ValidationError):
            user.score_list = ["a", "b"]

        with self.assertRaises(errors.ValidationError) as cm:
            user.score_list = ["1", 1]
        self.assertEqual("score_list[1]: Value is not unique.", str(cm.exception))

    def test_to_json(self):
        score_list = [1, 2]
        user = User()
        user.score_list = score_list
        self.assertEqual(user.to_json()["score_list"], score_list)

        user.score_list = None
        self.assertEqual(user.to_json()["score_list"], None)
