from a3dataclass import validators
from a3dataclass.constants import JsonType, OpenAPIFormat
from a3dataclass.errors import ValidationError
from a3dataclass.fields.abstract_field import AbstractField
from a3dataclass.fields.utils import set_nonempty_kv


class FloatField(AbstractField[float]):
    def __init__(
        self,
        min_value: float | None = None,
        max_value: float | None = None,
        *args,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)

        self._min_value = min_value
        self._max_value = max_value

        if self._min_value is not None:
            self._validators.append(validators.MinValueValidator(self._min_value))
        if self._max_value is not None:
            self._validators.append(validators.MaxValueValidator(self._max_value))

    def __set__(self, instance: object, value: float | str | None) -> None:
        super().__set__(instance, value)

    def _cast_to_python(self, value: float | str) -> float:
        if isinstance(value, float):
            return value

        try:
            return float(str(value))
        except (TypeError, ValueError):
            raise ValidationError(
                self.get_field_name(), f'Value "{value}" is not a valid float number.'
            )

    def to_json(self, cleaned_value: float | None) -> float | None:
        return cleaned_value

    def _get_json_type(self) -> str:
        return JsonType.Number

    def _get_openapi_format(self) -> str:
        return OpenAPIFormat.Float

    def generate_openapi_document(self) -> dict:
        od = super().generate_openapi_document()

        set_nonempty_kv(od, "minimum", self._min_value)
        set_nonempty_kv(od, "maximum", self._max_value)

        return od

    def generate_meta_document(self) -> dict:
        od = super().generate_meta_document()

        od["min_value"] = self._min_value
        od["max_value"] = self._max_value

        return od
