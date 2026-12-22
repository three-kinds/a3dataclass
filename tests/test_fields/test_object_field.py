import unittest

from a3py.simplified.datetime import str2date

from a3dataclass import errors, models


class Country(models.Dataclass):
    name = models.CharField()
    birthday = models.DateField()


class User(models.Dataclass):
    country = models.ObjectField(model_class=Country, required=False)


class TestObjectField(unittest.TestCase):
    def test_cast_to_python(self):
        user = User()

        # success
        for v in [
            Country(name="China", birthday="1949-10-01"),
            {"name": "USA", "birthday": "1776-07-04"},
        ]:
            user.country = v
            self.assertTrue(isinstance(user.country, Country))

        # failed
        with self.assertRaises(errors.ValidationError):
            user.country = User()  # type: ignore

    def test_to_json(self):
        country = Country(name="China", birthday=str2date("1949-10-01"))
        user = User()
        user.country = country
        self.assertEqual(
            user.to_json()["country"], {"name": "China", "birthday": "1949-10-01"}
        )
        user.country = None
        self.assertEqual(user.to_json()["country"], None)

    def test_invalid_nested_dict(self):
        user = User()

        # Invalid field value inside dict raises during model __init__
        with self.assertRaises(errors.ValidationError) as cm:
            user.country = {"name": "USA", "birthday": "invalid"}
        self.assertEqual(
            str(cm.exception),
            'country.birthday: Value "invalid" must has the correct format '
            "(%Y-%m-%d)，and must be a valid date.",
        )

        # Missing required field inside dict raises during nested full_clean()
        with self.assertRaises(errors.ValidationError) as cm:
            user.country = {"name": "USA"}
        self.assertEqual(str(cm.exception), "country.birthday: This field is required.")

        # Neither a dict nor an instance of the model class
        with self.assertRaises(errors.ValidationError) as cm:
            user.country = 123  # type: ignore
        self.assertIn("Value must be a dict or type Country", str(cm.exception))

    def test_generate_openapi_document(self):
        self.assertEqual(
            User.generate_openapi_document()["properties"]["country"],
            {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "birthday": {"type": "string", "format": "date"},
                },
                "required": ["name", "birthday"],
            },
        )

    def test_generate_meta_document(self):
        meta = User.generate_meta_document()["fields"]["country"]
        self.assertEqual(meta["class_name"], "ObjectField")
        self.assertEqual(meta["model_class_name"], "country")
        self.assertEqual(
            list(meta["model_class_meta"]["fields"].keys()), ["name", "birthday"]
        )
