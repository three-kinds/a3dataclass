class ValidationError(Exception):
    def __init__(self, field_name: str, message: str, index: int | None = None):
        self._message = message
        self._field_name = field_name
        self._index = index
        self._parent_field_name: str | None = None
        self._parent_index: int | None = None

    def set_parent(self, field_name: str, index: int | None = None):
        if self._parent_field_name is not None or self._parent_index is not None:
            header = self._build_header()
            self._field_name = header
            self._index = None

            self._parent_field_name = None
            self._parent_index = None

        self._parent_field_name = field_name
        self._parent_index = index

    def _build_header(self) -> str:
        parent_name = ""
        if self._parent_field_name not in [None, ""]:
            parent_name = f"{self._parent_field_name}"
        if self._parent_index is not None:
            parent_name = f"{parent_name}[{self._parent_index}]"

        name = ""
        if self._field_name not in [None, ""]:
            name = self._field_name
        if self._index is not None:
            name = f"{name}[{self._index}]"

        if parent_name == "":
            return name

        if name.startswith("["):
            return f"{parent_name}{name}"

        if name == "":
            return parent_name

        return f"{parent_name}.{name}"

    def __str__(self) -> str:
        header = self._build_header()
        return f"{header}: {self._message}"
