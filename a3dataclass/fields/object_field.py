from typing import Type, TYPE_CHECKING, TypeVar

from a3py.simplified.case import camel2snake
from a3dataclass.errors import ValidationError
from a3dataclass.fields.abstract_field import AbstractField
from a3dataclass.constants import JsonType, OpenAPIFormat

if TYPE_CHECKING:
    from a3dataclass.dataclass import Dataclass

T = TypeVar("T", bound="Dataclass")


class ObjectField(AbstractField[T]):
    def __init__(self, model_class: Type[T], *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._model_class = model_class

    def __set__(self, instance: object, value: T | dict | None) -> None:
        super().__set__(instance, value)

    def _cast_to_python(self, value: T | dict) -> T:
        if isinstance(value, self._model_class):
            obj_instance = value
        elif isinstance(value, dict):
            try:
                obj_instance = self._model_class(**value)
            except ValidationError as e:
                e.set_parent(self.get_field_name())
                raise e
        else:
            raise ValidationError(
                self.get_field_name(),
                f'Value must be a dict or type {self._model_class.__name__}, not "{type(value)}".',
            )

        try:
            obj_instance.full_clean()
        except ValidationError as e:
            e.set_parent(self.get_field_name())
            raise e

        return obj_instance

    def to_json(self, cleaned_value: T | None) -> dict | None:
        if cleaned_value is None:
            return None
        return cleaned_value.to_json()

    def _get_json_type(self) -> str:
        return JsonType.Object

    def _get_openapi_format(self) -> str:
        return OpenAPIFormat.Object

    def generate_openapi_document(self) -> dict:
        od = super().generate_openapi_document()

        sub_od = self._model_class.generate_openapi_document()
        od.update(sub_od)

        return od

    def generate_meta_document(self) -> dict:
        od = super().generate_meta_document()

        od["model_class_meta"] = self._model_class.generate_meta_document()
        od["model_class_name"] = camel2snake(self._model_class.__name__)

        return od
