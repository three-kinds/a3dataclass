from decimal import Decimal
from typing import Any

from a3dataclass import validators
from a3dataclass.constants import JsonType, OpenAPIFormat
from a3dataclass.errors import ValidationError
from a3dataclass.fields.abstract_field import AbstractField
from a3dataclass.fields.utils import set_nonempty_kv


class IntegerField(AbstractField[int]):
    def __init__(
        self,
        min_value: int | None = None,
        max_value: int | None = None,
        choices: list[int] | None = None,
        *args,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)

        self._min_value = min_value
        self._max_value = max_value
        self._choices = choices

        if self._min_value is not None:
            self._validators.append(validators.MinValueValidator(self._min_value))
        if self._max_value is not None:
            self._validators.append(validators.MaxValueValidator(self._max_value))

    def _basic_validate(self, value: Any) -> Any:
        value = super()._basic_validate(value)
        if (
            self._choices is not None
            and value is not None
            and value not in self._choices
        ):
            raise ValidationError(
                self.get_field_name(), f'Value "{value}" is not a valid choice.'
            )
        return value

    def __set__(self, instance: object, value: int | str | None) -> None:
        super().__set__(instance, value)

    def _cast_to_python(self, value: int | str) -> int:
        if isinstance(value, int):
            return value

        # Reject floats and decimals silently: int(1.5) == 1 would truncate the value
        if isinstance(value, float | Decimal):
            raise ValidationError(
                self.get_field_name(), f'Value "{value}" is not a valid integer number.'
            )

        try:
            return int(value)
        except (TypeError, ValueError):
            raise ValidationError(
                self.get_field_name(), f'Value "{value}" is not a valid integer number.'
            )

    def to_json(self, cleaned_value: int | None) -> int | None:
        return cleaned_value

    def _get_json_type(self) -> str:
        return JsonType.Integer

    def _get_openapi_format(self) -> str:
        return OpenAPIFormat.Int64

    def generate_openapi_document(self) -> dict:
        od = super().generate_openapi_document()

        set_nonempty_kv(od, "minimum", self._min_value)
        set_nonempty_kv(od, "maximum", self._max_value)

        if self._choices is not None:
            od["enum"] = self._choices

        return od

    def generate_meta_document(self) -> dict:
        od = super().generate_meta_document()

        od["min_value"] = self._min_value
        od["max_value"] = self._max_value
        od["choices"] = self._choices if self._choices is not None else None

        return od
