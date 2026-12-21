import unittest

from a3dataclass import errors, models


class TestValidationError(unittest.TestCase):
    def test_header_without_parent(self):
        self.assertEqual(
            str(errors.ValidationError("name", "Required")), "name: Required"
        )
        self.assertEqual(
            str(errors.ValidationError("items", "Invalid", index=2)),
            "items[2]: Invalid",
        )
        self.assertEqual(
            str(errors.ValidationError("", "Invalid", index=1)), "[1]: Invalid"
        )
        self.assertEqual(str(errors.ValidationError("", "Invalid")), ": Invalid")

    def test_header_with_parent(self):
        e = errors.ValidationError("name", "Required")
        e.set_parent("user")
        self.assertEqual(str(e), "user.name: Required")

        e = errors.ValidationError("", "Required")
        e.set_parent("user")
        self.assertEqual(str(e), "user: Required")

        e = errors.ValidationError("", "Invalid", index=3)
        e.set_parent("users", index=2)
        self.assertEqual(str(e), "users[2][3]: Invalid")

        e = errors.ValidationError("name", "Invalid")
        e.set_parent("", index=1)
        self.assertEqual(str(e), "[1].name: Invalid")

    def test_set_parent_multiple_times(self):
        e = errors.ValidationError("city", "Required")
        e.set_parent("address")
        e.set_parent("addresses", index=1)
        self.assertEqual(str(e), "addresses[1].address.city: Required")

        e = errors.ValidationError("city", "Required")
        e.set_parent("", index=0)
        e.set_parent("addresses")
        self.assertEqual(str(e), "addresses[0].city: Required")

    def test_nested_model_error_path(self):
        class Item(models.Dataclass):
            code = models.CharField(pattern=r"^[A-Z]+$")

        class Box(models.Dataclass):
            items = models.ListField(models.ObjectField(Item))

        class Warehouse(models.Dataclass):
            boxes = models.ListField(models.ObjectField(Box))

        with self.assertRaises(errors.ValidationError) as cm:
            Warehouse(
                boxes=[
                    {"items": [{"code": "OK"}]},
                    {"items": [{"code": "OK"}, {"code": "bad-1"}]},
                ]
            )
        self.assertEqual(
            str(cm.exception), "boxes[1].items[1].code: Enter a valid value."
        )


if __name__ == "__main__":
    unittest.main()
