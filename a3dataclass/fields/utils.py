from typing import Any, TypeVar


T = TypeVar("T")


def set_nonempty_kv(d: dict, key: str, v: Any):
    if v not in [None, ""]:
        d[key] = v
