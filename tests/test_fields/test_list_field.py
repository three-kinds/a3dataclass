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

    def test_unique_with_unhashable_elements(self):
        class _User(models.Dataclass):
            items = models.ListField(models.DictField(), unique=True, required=False)

        user = _User()
        user.items = [{"a": 1}, {"b": 2}]
        self.assertEqual(user.items, [{"a": 1}, {"b": 2}])

        with self.assertRaises(errors.ValidationError) as cm:
            user.items = [{"a": 1}, {"a": 1}]
        self.assertEqual("items[1]: Value is not unique.", str(cm.exception))

    def test_to_json(self):
        score_list = [1, 2]
        user = User()
        user.score_list = score_list
        self.assertEqual(user.to_json()["score_list"], score_list)

        user.score_list = None
        self.assertEqual(user.to_json()["score_list"], None)

    def test_default_options_and_length_validators(self):
        class _User(models.Dataclass):
            values = models.ListField(models.IntegerField(), required=False)

        user = _User()
        # unique=False by default allows duplicates
        user.values = [1, 1, 2]
        self.assertEqual(user.values, [1, 1, 2])
        self.assertEqual(
            user.to_json()["values"],
            [1, 1, 2],
        )

        user.values = []
        self.assertEqual(user.values, [])

        limited_user = User()
        with self.assertRaises(errors.ValidationError):
            limited_user.score_list = []
        with self.assertRaises(errors.ValidationError):
            limited_user.score_list = ["1", "2", "3", "4"]

    def test_generate_openapi_document(self):
        self.assertEqual(
            User.generate_openapi_document()["properties"]["score_list"],
            {
                "type": "array",
                "items": {"type": "integer", "format": "int64"},
                "minItems": 1,
                "maxItems": 3,
                "uniqueItems": True,
            },
        )

        field = models.ListField(models.CharField())
        self.assertEqual(
            field.generate_openapi_document(),
            {
                "type": "array",
                "items": {"type": "string"},
            },
        )

    def test_generate_meta_document(self):
        meta = User.generate_meta_document()["fields"]["score_list"]
        self.assertEqual(meta["class_name"], "ListField")
        self.assertEqual(meta["min_length"], 1)
        self.assertEqual(meta["max_length"], 3)
        self.assertEqual(meta["unique"], True)
        self.assertEqual(meta["element_field_meta"]["class_name"], "IntegerField")
