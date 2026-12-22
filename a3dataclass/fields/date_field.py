from datetime import date, datetime

from a3dataclass.config import Config
from a3dataclass.constants import JsonType, OpenAPIFormat
from a3dataclass.errors import ValidationError
from a3dataclass.fields.abstract_field import AbstractField


class DateField(AbstractField[date]):
    def __set__(self, instance: object, value: date | str | None) -> None:
        super().__set__(instance, value)

    def _cast_to_python(self, value: date | str) -> date:
        if isinstance(value, datetime):
            # datetime is a subclass of date: strip the time part
            return value.date()
        if isinstance(value, date):
            return value

        try:
            return datetime.strptime(str(value), Config.DateFormat).date()
        except ValueError:
            raise ValidationError(
                self.get_field_name(),
                f'Value "{value}" must has the correct format ({Config.DateFormat})，and must be a valid date.',
            )

    def to_json(self, cleaned_value: date | None) -> str | None:
        if cleaned_value is None:
            return None
        return cleaned_value.strftime(Config.DateFormat)

    def _get_json_type(self) -> str:
        return JsonType.String

    def _get_openapi_format(self) -> str:
        return OpenAPIFormat.Date
