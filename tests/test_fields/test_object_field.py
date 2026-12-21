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
