import copy
from typing import Any, cast

from a3py.practical.dynamic import find_all_subclasses
from a3py.simplified.case import snake2camel

from a3dataclass.constants import JsonType
from a3dataclass.fields.abstract_field import AbstractField
from a3dataclass.fields.list_field import ListField


class DataclassMetaClass(type):
    def __new__(mcs, name, bases, attrs: dict, **kwargs):
        # exclude self
        parents = [b for b in bases if isinstance(b, DataclassMetaClass)]
        if not parents:
            return super().__new__(mcs, name, bases, attrs, **kwargs)

        # `field_name_set`: subclass's field first, if parent class has the same field, it will be ignored
        field_name_set = set()
        fields = {}
        for field_name, field_instance in attrs.items():
            if isinstance(field_instance, AbstractField):
                field_name_set.add(field_name)
                fields[field_name] = field_instance

        # new class
        new_cls = cast(
            "type[Dataclass]", super().__new__(mcs, name, bases, attrs, **kwargs)
        )

        # parent fields
        mro_models = new_cls.mro()
        if len(mro_models) > 3:
            parent_models = []
            for kls in mro_models[1:-2]:
                if issubclass(kls, Dataclass) and kls != Dataclass:
                    parent_models.append(kls)

            for parent in parent_models:
                parent_fields = parent.get_fields()

                for pf_name, pf_field in parent_fields.items():
                    new_field = copy.deepcopy(pf_field)
                    new_field.contribute_to_cls(new_cls, pf_name)
                    if pf_name not in field_name_set:
                        fields[pf_name] = new_field
                        field_name_set.add(pf_name)

        # set private _fields
        new_cls._fields = fields
        return new_cls


class Dataclass(metaclass=DataclassMetaClass):
    _fields: dict[str, AbstractField]
    _has_full_cleaned: bool

    @classmethod
    def get_fields(cls) -> dict[str, AbstractField]:
        return cls._fields

    def __init__(self, **kwargs):
        self._has_full_cleaned = False
        field_name_list = self.get_fields().keys()

        for k, v in kwargs.items():
            if k in field_name_list:
                setattr(self, k, v)

    def __str__(self) -> str:
        name = self.__class__.__name__
        if not self._has_full_cleaned:
            name = f"[NOT-FULL-CLEANED]{name}"
        return name

    def _clean_fields(self):
        for field_name, field_instance in self.get_fields().items():
            value = getattr(self, field_name, None)
            if value is None:
                setattr(self, field_name, value)
            else:
                if isinstance(field_instance, ListField):
                    setattr(self, field_name, value)

    def _clean_model(self):
        """
        Clean the whole model.
        Raises:
            ValidationError: If something is invalid.

        """

    def full_clean(self):
        if not self._has_full_cleaned:
            self._clean_fields()
            self._clean_model()
            self._has_full_cleaned = True

    def to_json(self) -> dict:
        if not self._has_full_cleaned:
            self.full_clean()

        rd = {}
        for field_name, field_instance in self.get_fields().items():
            value = getattr(self, field_name, None)
            rd[field_name] = field_instance.to_json(value)

        return rd

    @classmethod
    def generate_openapi_document(cls) -> dict:
        required_list = []
        properties = {}

        for field_name, field_instance in cls.get_fields().items():
            if field_instance.is_required():
                required_list.append(field_name)

            properties[field_name] = field_instance.generate_openapi_document()

        od = {
            "type": JsonType.Object,
            "properties": properties,
        }
        if required_list:
            od["required"] = required_list

        return od

    @classmethod
    def generate_meta_document(cls) -> dict:
        fields = {}

        for field_name, field_instance in cls.get_fields().items():
            fields[field_name] = field_instance.generate_meta_document()

        return {"fields": fields}

    @classmethod
    def build_variant_model_class_from_meta_document(
        cls, document: dict[str, dict], class_name: str | None = None
    ) -> type["Dataclass"]:
        document = copy.deepcopy(document)
        fields = {}
        for field_name, meta_document in document["fields"].items():
            instance = _get_field_instance_by_meta(cls, meta_document)
            fields[field_name] = instance

        class_name = class_name or "Variant"
        variant: type[Dataclass] = type(class_name, (cls,), {})
        variant._fields = fields
        return variant


_all_inner_fields_classes: dict[str, type[AbstractField[Any]]] = {}


def _get_all_inner_field_class() -> dict[str, type[AbstractField[Any]]]:
    if len(_all_inner_fields_classes) == 0:
        field_class_list = find_all_subclasses(
            "a3dataclass.models", cast("type[AbstractField[Any]]", AbstractField)
        )
        for field_class in field_class_list:
            _all_inner_fields_classes[field_class.__name__] = field_class

    return _all_inner_fields_classes


def _get_field_instance_by_meta(
    base: type["Dataclass"], meta_document: dict
) -> AbstractField:
    inner_classes = _get_all_inner_field_class()

    class_name = meta_document.pop("class_name")
    field_class = inner_classes.get(class_name)
    assert field_class is not None, f"Unknown inner field class: {class_name}"

    if class_name == "ListField":
        element_field_meta = meta_document.pop("element_field_meta")
        meta_document["element_field"] = _get_field_instance_by_meta(
            base, element_field_meta
        )
    elif class_name == "ObjectField":
        model_class_meta = meta_document.pop("model_class_meta")
        model_class_name = meta_document.pop("model_class_name")
        meta_document["model_class"] = (
            base.build_variant_model_class_from_meta_document(
                model_class_meta, class_name=snake2camel(model_class_name)
            )
        )

    instance = field_class(**meta_document)
    return instance
