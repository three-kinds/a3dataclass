from decimal import Decimal, DecimalException

from a3dataclass import validators
from a3dataclass.constants import JsonType, OpenAPIFormat
from a3dataclass.errors import ValidationError
from a3dataclass.fields.abstract_field import AbstractField


class DecimalField(AbstractField[Decimal]):
    def __init__(
        self,
        min_value: Decimal | str | None = None,
        max_value: Decimal | str | None = None,
        *args,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)

        if min_value is not None:
            min_value = self._cast_to_python(min_value)
        if max_value is not None:
            max_value = self._cast_to_python(max_value)
        self._min_value = min_value
        self._max_value = max_value

        if self._min_value is not None:
            self._validators.append(validators.MinValueValidator(self._min_value))
        if self._max_value is not None:
            self._validators.append(validators.MaxValueValidator(self._max_value))

    def __set__(self, instance: object, value: Decimal | str | None) -> None:
        super().__set__(instance, value)

    def _cast_to_python(self, value: Decimal | str) -> Decimal:
        if isinstance(value, Decimal):
            return value

        try:
            return Decimal(value)
        except DecimalException:
            raise ValidationError(
                self.get_field_name(), f'Value "{value}" is not a valid decimal number.'
            )

    def to_json(self, cleaned_value: Decimal | None) -> str | None:
        if cleaned_value is None:
            return None
        return str(cleaned_value)

    def _get_json_type(self) -> str:
        return JsonType.String

    def _get_openapi_format(self) -> str:
        return OpenAPIFormat.Decimal

    # The OpenAPI tool does not currently support this feature.
    # def generate_openapi_document(self) -> dict:
    #     od = super().generate_openapi_document()
    #
    #     set_nonempty_kv(od, "minimum", str(self._min_value))
    #     set_nonempty_kv(od, "maximum", str(self._max_value))
    #
    #     return od

    def generate_meta_document(self) -> dict:
        od = super().generate_meta_document()

        od["min_value"] = str(self._min_value)
        od["max_value"] = str(self._max_value)

        return od
