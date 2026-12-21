from a3dataclass.errors import ValidationError
from a3dataclass.constants import JsonType, OpenAPIFormat
from a3dataclass.fields.abstract_field import AbstractField


class BooleanField(AbstractField[bool]):
    def __set__(self, instance: object, value: bool | str | int | None) -> None:
        super().__set__(instance, value)

    def _cast_to_python(self, value: bool | str | int) -> bool:
        if isinstance(value, bool):
            return value

        value = str(value).lower()

        if value in ("t", "true", "1"):
            return True

        if value in ("f", "false", "0"):
            return False

        raise ValidationError(
            self.get_field_name(), f'Value "{value}" is not a valid boolean.'
        )

    def to_json(self, cleaned_value: bool | None) -> bool | None:
        return cleaned_value

    def _get_json_type(self) -> str:
        return JsonType.Boolean

    def _get_openapi_format(self) -> str:
        return OpenAPIFormat.Boolean
