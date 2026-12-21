from typing import Any, List

from a3dataclass.errors import ValidationError
from a3dataclass import validators
from a3dataclass.fields.abstract_field import AbstractField
from a3dataclass.constants import JsonType, OpenAPIFormat
from a3dataclass.fields.utils import set_nonempty_kv


class CharField(AbstractField[str]):
    def __init__(
        self,
        min_length: int | None = None,
        max_length: int | None = None,
        choices: List[str] | None = None,
        pattern: str | None = None,
        *args,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)

        self._min_length = min_length
        self._max_length = max_length
        self._choices = choices
        self._pattern = pattern

        if self._min_length is not None:
            self._validators.append(validators.MinLengthValidator(self._min_length))
        if self._max_length is not None:
            self._validators.append(validators.MaxLengthValidator(self._max_length))
        if self._pattern is not None:
            self._validators.append(validators.RegexValidator(self._pattern))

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

    def _cast_to_python(self, value: Any) -> str:
        if isinstance(value, str):
            return value
        else:
            return str(value)

    def to_json(self, cleaned_value: str | None) -> str | None:
        return cleaned_value

    def _get_json_type(self) -> str:
        return JsonType.String

    def _get_openapi_format(self) -> str:
        return OpenAPIFormat.String

    def generate_openapi_document(self) -> dict:
        od = super().generate_openapi_document()

        set_nonempty_kv(od, "minLength", self._min_length)
        set_nonempty_kv(od, "maxLength", self._max_length)
        set_nonempty_kv(od, "pattern", self._pattern)

        if self._choices is not None:
            od["enum"] = self._choices

        return od

    def generate_meta_document(self) -> dict:
        od = super().generate_meta_document()

        od["min_length"] = self._min_length
        od["max_length"] = self._max_length
        od["choices"] = self._choices if self._choices is not None else None
        od["pattern"] = self._pattern

        return od
