import abc
from collections.abc import Callable
from typing import TYPE_CHECKING, Any, Generic, cast

from a3dataclass.errors import ValidationError
from a3dataclass.fields.utils import T, set_nonempty_kv
from a3dataclass.validators import ValidatorError

if TYPE_CHECKING:
    from a3dataclass.dataclass import Dataclass


class AbstractField(abc.ABC, Generic[T]):
    def __init__(
        self,
        verbose_name: str | None = None,
        default: T | Callable[[], T] | None = None,
        required: bool = True,
        validators: list[
            Callable[
                [
                    T,
                ],
                None,
            ]
        ]
        | None = None,
        description: str | None = None,
    ):
        self._verbose_name = verbose_name
        self._default = default
        self._required = required
        self._validators = validators or []
        self._description = description
        # struct
        self._owner: type[object] | None = None
        self._name: str | None = None

    def __set_name__(self, owner: type[object], name: str):
        self.contribute_to_cls(owner, name)

    def contribute_to_cls(self, owner: type[object], name: str):
        self._owner = owner
        self._name = name

    def get_field_name(self) -> str:
        if self._name is not None:
            field_name = self._name
        else:
            field_name = ""
        return field_name

    def __get__(self, instance: object | None, owner: type[object]) -> T | None:
        if instance is None:
            # Class-level access returns the field itself (e.g. User.name)
            return cast("T | None", self)
        assert self._name is not None
        value = instance.__dict__.get(self._name)
        if value is None and self._default is not None:
            if callable(self._default):
                default_func = self._default
                default_func = cast(Callable[[], T], default_func)
                value = default_func()
            else:
                value = self._default
        return value

    def __set__(self, instance: object, value: Any | None) -> None:
        clean_value = self.clean(value)
        assert self._name is not None
        instance.__dict__[self._name] = clean_value
        cast("Dataclass", instance)._has_full_cleaned = False

    def _basic_validate(self, value: Any | None) -> Any | None:
        if value is None and self._required:
            raise ValidationError(self.get_field_name(), "This field is required.")

        return value

    def _run_validators(self, value: T):
        for v in self._validators:
            try:
                v(value)
            except ValidatorError as e:
                raise ValidationError(self.get_field_name(), message=str(e)) from e

    def clean(self, value: Any | None) -> T | None:
        value = self._basic_validate(value)
        if value is None:
            return None

        py_value = self._cast_to_python(value)
        self._run_validators(py_value)
        return py_value

    @abc.abstractmethod
    def _cast_to_python(self, value: Any) -> T:
        raise NotImplementedError()

    @abc.abstractmethod
    def to_json(self, cleaned_value):
        raise NotImplementedError()

    # Below are openapi related.

    @abc.abstractmethod
    def _get_json_type(self) -> str:
        raise NotImplementedError()

    @abc.abstractmethod
    def _get_openapi_format(self) -> str | None:
        raise NotImplementedError()

    def is_required(self) -> bool:
        return self._required

    def generate_openapi_document(self) -> dict:
        od = {"type": self._get_json_type()}

        set_nonempty_kv(od, "format", self._get_openapi_format())
        set_nonempty_kv(od, "title", self._verbose_name)
        set_nonempty_kv(od, "description", self._description)

        if self._default is not None:
            if callable(self._default):
                value = self._default()
            else:
                value = self._default

            od["default"] = self.to_json(value)

        return od

    def generate_meta_document(self) -> dict:
        # It is used only for simple verification, so it's not support custom validators or default.
        return {
            "class_name": self.__class__.__name__,
            "verbose_name": self._verbose_name,
            "required": self._required,
            "description": self._description,
        }
