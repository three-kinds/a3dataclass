from a3dataclass.constants import JsonType, OpenAPIFormat
from a3dataclass.errors import ValidationError
from a3dataclass.fields.abstract_field import AbstractField


class DictField(AbstractField[dict]):
    def __set__(self, instance: object, value: dict | None) -> None:
        super().__set__(instance, value)

    def _cast_to_python(self, value: dict) -> dict:
        if isinstance(value, dict):
            return value

        raise ValidationError(
            self.get_field_name(), f'Value "{value}" is not a valid dict.'
        )

    def to_json(self, cleaned_value: dict | None) -> dict | None:
        return cleaned_value

    def _get_json_type(self) -> str:
        return JsonType.Object

    def _get_openapi_format(self) -> str:
        return OpenAPIFormat.Object
