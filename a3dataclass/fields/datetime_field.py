from datetime import UTC, date, datetime

from a3dataclass.config import Config
from a3dataclass.constants import JsonType, OpenAPIFormat
from a3dataclass.errors import ValidationError
from a3dataclass.fields.abstract_field import AbstractField


class DateTimeField(AbstractField[datetime]):
    def __set__(self, instance: object, value: datetime | date | str | None) -> None:
        super().__set__(instance, value)

    def _cast_to_python(self, value: datetime | date | str) -> datetime:
        if isinstance(value, datetime):
            return self._normalize_aware(value)

        elif isinstance(value, date):
            return datetime(year=value.year, month=value.month, day=value.day)

        try:
            if Config.DateTimeUTC:
                return self._normalize_aware(datetime.fromisoformat(str(value)))
            return datetime.strptime(str(value), Config.DateTimeFormat)
        except ValueError:
            expected_format = (
                "ISO 8601 / RFC 3339" if Config.DateTimeUTC else Config.DateTimeFormat
            )
            raise ValidationError(
                self.get_field_name(),
                f'Value "{value}" must has the correct format ({expected_format}) and must be a valid datetime.',
            )

    @staticmethod
    def _normalize_aware(value: datetime) -> datetime:
        if Config.DateTimeUTC and value.tzinfo is not None:
            return value.astimezone(UTC)
        return value

    def to_json(self, cleaned_value: datetime | None) -> str | None:
        if cleaned_value is None:
            return None
        if Config.DateTimeUTC:
            if cleaned_value.tzinfo is None:
                cleaned_value = cleaned_value.replace(tzinfo=UTC)
            else:
                cleaned_value = cleaned_value.astimezone(UTC)
            return cleaned_value.strftime(Config.DateTimeFormat) + "Z"
        return cleaned_value.strftime(Config.DateTimeFormat)

    def _get_json_type(self) -> str:
        return JsonType.String

    def _get_openapi_format(self) -> str:
        return OpenAPIFormat.DateTime
