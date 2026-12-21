from typing import Any, List
from a3dataclass.errors import ValidationError
from a3dataclass import validators
from a3dataclass.fields.abstract_field import AbstractField
from a3dataclass.constants import JsonType, OpenAPIFormat
from a3dataclass.fields.utils import set_nonempty_kv, T


class ListField(AbstractField[List[T]]):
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

    def _cast_to_python(self, value: list) -> List[Any]:
        if not isinstance(value, list):
            raise ValidationError(
                self.get_field_name(), f'Value "{value}" must be a list.'
            )

        rl = list()
        for i, v in enumerate(value):
            try:
                cleaned_value = self._element_field.clean(v)
            except ValidationError as e:
                e.set_parent(self.get_field_name(), i)
                raise e
            rl.append(cleaned_value)

        if self._unique:
            all_set = set()
            for i, v in enumerate(rl):
                if v in all_set:
                    raise ValidationError(
                        self.get_field_name(), "Value is not unique.", i
                    )
                else:
                    all_set.add(v)

        return rl

    def to_json(self, cleaned_value: List[T] | None) -> List[T] | None:
        if cleaned_value is None:
            return None

        rl = list()
        for cv in cleaned_value:
            v = self._element_field.to_json(cv)
            rl.append(v)
        return rl

    def _get_json_type(self) -> str:
        return JsonType.Array

    def _get_openapi_format(self) -> str:
        return OpenAPIFormat.Array

    def generate_openapi_document(self) -> dict:
        od = super().generate_openapi_document()

        od["items"] = self._element_field.generate_openapi_document()

        set_nonempty_kv(od, "minLength", self._min_length)
        set_nonempty_kv(od, "maxLength", self._max_length)
        set_nonempty_kv(od, "uniqueItems", self._unique)

        return od

    def generate_meta_document(self) -> dict:
        od = super().generate_meta_document()

        od["element_field_meta"] = self._element_field.generate_meta_document()

        od["min_length"] = self._min_length
        od["max_length"] = self._max_length
        od["unique"] = self._unique

        return od
