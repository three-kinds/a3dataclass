from typing import Any

from a3dataclass import validators
from a3dataclass.constants import JsonType
from a3dataclass.errors import ValidationError
from a3dataclass.fields.abstract_field import AbstractField
from a3dataclass.fields.utils import T, set_nonempty_kv


class ListField(AbstractField[list[T]]):
    def __init__(
        self,
        element_field: AbstractField[T],
        unique: bool = False,
        min_length: int | None = None,
        max_length: int | None = None,
        *args,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)

        self._element_field = element_field
        self._unique = unique

        self._min_length = min_length
        self._max_length = max_length
        if self._min_length is not None:
            self._validators.append(validators.MinLengthValidator(self._min_length))
        if self._max_length is not None:
            self._validators.append(validators.MaxLengthValidator(self._max_length))

    def __set__(self, instance: object, value: list | None) -> None:
        super().__set__(instance, value)

    def _cast_to_python(self, value: list) -> list[Any]:
        if not isinstance(value, list):
            raise ValidationError(
                self.get_field_name(), f'Value "{value}" must be a list.'
            )

        rl = []
        for i, v in enumerate(value):
            try:
                cleaned_value = self._element_field.clean(v)
            except ValidationError as e:
                e.set_parent(self.get_field_name(), i)
                raise
            rl.append(cleaned_value)

        if self._unique:
            seen_list: list[Any] = []
            seen_set: set[Any] | None = set()
            for i, v in enumerate(rl):
                if seen_set is not None:
                    try:
                        if v in seen_set:
                            raise ValidationError(
                                self.get_field_name(), "Value is not unique.", i
                            )
                        seen_set.add(v)
                        continue
                    except TypeError:
                        # Unhashable elements (e.g. dicts): fall back to equality checks
                        seen_list = list(seen_set)
                        seen_set = None
                if any(v == item for item in seen_list):
                    raise ValidationError(
                        self.get_field_name(), "Value is not unique.", i
                    )
                seen_list.append(v)

        return rl

    def to_json(self, cleaned_value: list[T] | None) -> list[T] | None:
        if cleaned_value is None:
            return None

        rl = []
        for cv in cleaned_value:
            v = self._element_field.to_json(cv)
            rl.append(v)
        return rl

    def _get_json_type(self) -> str:
        return JsonType.Array

    def _get_openapi_format(self) -> str | None:
        return None

    def generate_openapi_document(self) -> dict:
        od = super().generate_openapi_document()

        od["items"] = self._element_field.generate_openapi_document()

        set_nonempty_kv(od, "minItems", self._min_length)
        set_nonempty_kv(od, "maxItems", self._max_length)
        if self._unique:
            od["uniqueItems"] = True

        return od

    def generate_meta_document(self) -> dict:
        od = super().generate_meta_document()

        od["element_field_meta"] = self._element_field.generate_meta_document()

        od["min_length"] = self._min_length
        od["max_length"] = self._max_length
        od["unique"] = self._unique

        return od
