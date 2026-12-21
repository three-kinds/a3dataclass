from datetime import date, datetime

from a3dataclass.config import Config
from a3dataclass.constants import JsonType, OpenAPIFormat
from a3dataclass.errors import ValidationError
from a3dataclass.fields.abstract_field import AbstractField


class DateTimeField(AbstractField[datetime]):
    def __set__(self, instance: object, value: datetime | date | str | None) -> None:
        super().__set__(instance, value)

    def _cast_to_python(self, value: datetime | date | str) -> datetime:
        if isinstance(value, datetime):
            return value

        elif isinstance(value, date):
            return datetime(year=value.year, month=value.month, day=value.day)

        try:
            return datetime.strptime(str(value), Config.DateTimeFormat)
        except ValueError:
            raise ValidationError(
                self.get_field_name(),
                f'Value "{value}" must has the correct format ({Config.DateTimeFormat})，"and must be a valid datetime.',
            )

    def to_json(self, cleaned_value: datetime | None) -> str | None:
        if cleaned_value is None:
            return None
        return cleaned_value.strftime(Config.DateTimeFormat)

    def _get_json_type(self) -> str:
        return JsonType.String

    def _get_openapi_format(self) -> str:
        return OpenAPIFormat.Datetime
