"""Xato javoblari. Validatsiya xatosi: {"errors": {maydon: [{"code": ..., "message": ...}]}}.

Frontend `code` bo'yicha o'z tilida xabar chiqaradi, serverda i18n kerak emas.
"""

from __future__ import annotations

from rest_framework.exceptions import ErrorDetail, ValidationError
from rest_framework.views import exception_handler as drf_exception_handler


def _items(detail) -> list[dict[str, str]]:
    if isinstance(detail, ErrorDetail):
        return [{"code": str(detail.code), "message": str(detail)}]
    if isinstance(detail, list):
        result: list[dict[str, str]] = []
        for item in detail:
            result.extend(_items(item))
        return result
    return [{"code": "invalid", "message": str(detail)}]


def _flatten(detail) -> dict[str, list[dict[str, str]]]:
    if isinstance(detail, dict):
        flat: dict[str, list[dict[str, str]]] = {}
        for field, value in detail.items():
            if isinstance(value, dict):  # ichma-ich serializer: "parent.child" ko'rinishida
                for sub_field, sub_value in _flatten(value).items():
                    flat[f"{field}.{sub_field}"] = sub_value
            else:
                flat[str(field)] = _items(value)
        return flat
    return {"non_field_errors": _items(detail)}


def api_exception_handler(exc, context):
    response = drf_exception_handler(exc, context)
    if response is not None and isinstance(exc, ValidationError):
        response.data = {"errors": _flatten(exc.detail)}
    return response
