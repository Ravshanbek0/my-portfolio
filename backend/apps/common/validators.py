"""Maydon validatorlari."""

from __future__ import annotations

import re

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator, URLValidator

# Faqat http/https: `javascript:`, `data:`, `ftp:` va h.k. rad etiladi
http_url_validator = URLValidator(schemes=["http", "https"])

telegram_username_validator = RegexValidator(
    r"^[A-Za-z][A-Za-z0-9_]{4,31}$",
    "Telegram username: 5-32 belgi, lotin harflari, raqam va pastki chiziq (@ belgisiz).",
)

MAX_PDF_BYTES = 5 * 1024 * 1024


def validate_pdf_upload(file) -> None:
    if not file or getattr(file, "_committed", False):
        return
    if file.size > MAX_PDF_BYTES:
        raise ValidationError("PDF is too large (max 5 MB).", code="file_too_large")
    file.seek(0)
    head = file.read(5)
    file.seek(0)
    if head != b"%PDF-":
        raise ValidationError("Upload a valid PDF file.", code="invalid_pdf")


# --- Diagramma (case study) ---------------------------------------------------------------------

NODE_KINDS = {"client", "api", "service", "db", "external", "worker"}
_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
MAX_NODES = 30
MAX_EDGES = 60


def _check_l10n(value, where: str, *, required: bool) -> None:
    if value is None and not required:
        return
    if (
        not isinstance(value, dict)
        or set(value) != {"uz", "en"}
        or not all(isinstance(text, str) and len(text) <= 120 for text in value.values())
    ):
        raise ValidationError(
            '%(where)s must be {"uz": "...", "en": "..."} (max 120 chars each).',
            code="invalid_architecture",
            params={"where": where},
        )


def validate_architecture(value) -> None:
    """{"nodes": [{id, kind, x, y, label{uz,en}}], "edges": [{from, to, label?, bidirectional?}]}."""
    if value in ({}, None):
        return

    def fail(message: str, **params):
        raise ValidationError(message, code="invalid_architecture", params=params)

    if not isinstance(value, dict) or set(value) - {"nodes", "edges"}:
        fail('Architecture must be an object with only "nodes" and "edges".')
    nodes = value.get("nodes", [])
    edges = value.get("edges", [])
    if not isinstance(nodes, list) or not isinstance(edges, list):
        fail('"nodes" and "edges" must be lists.')
    if len(nodes) > MAX_NODES or len(edges) > MAX_EDGES:
        fail("Too many nodes or edges (max %(n)d nodes, %(e)d edges).", n=MAX_NODES, e=MAX_EDGES)

    ids: set[str] = set()
    for index, node in enumerate(nodes):
        where = f"nodes[{index}]"
        if not isinstance(node, dict) or set(node) != {"id", "kind", "x", "y", "label"}:
            fail("%(where)s must have exactly: id, kind, x, y, label.", where=where)
        if not isinstance(node["id"], str) or not _ID_RE.match(node["id"]):
            fail("%(where)s.id must be 1-40 letters, digits, - or _.", where=where)
        if node["id"] in ids:
            fail("Duplicate node id: %(id)s.", id=node["id"])
        ids.add(node["id"])
        if node["kind"] not in NODE_KINDS:
            fail(
                "%(where)s.kind must be one of: %(kinds)s.",
                where=where,
                kinds=", ".join(sorted(NODE_KINDS)),
            )
        for axis in ("x", "y"):
            coordinate = node[axis]
            if (
                isinstance(coordinate, bool)
                or not isinstance(coordinate, int)
                or not 0 <= coordinate <= 20
            ):
                fail("%(where)s.%(axis)s must be an integer 0-20.", where=where, axis=axis)
        _check_l10n(node["label"], f"{where}.label", required=True)

    for index, edge in enumerate(edges):
        where = f"edges[{index}]"
        if not isinstance(edge, dict) or not {"from", "to"} <= set(edge) <= {
            "from",
            "to",
            "label",
            "bidirectional",
        }:
            fail("%(where)s may only have: from, to, label, bidirectional.", where=where)
        for end in ("from", "to"):
            if edge[end] not in ids:
                fail("%(where)s.%(end)s refers to an unknown node.", where=where, end=end)
        _check_l10n(edge.get("label"), f"{where}.label", required=False)
        if "bidirectional" in edge and not isinstance(edge["bidirectional"], bool):
            fail("%(where)s.bidirectional must be true or false.", where=where)


def validate_string_list(value, *, max_items: int = 20, max_length: int = 100) -> None:
    if not isinstance(value, list) or len(value) > max_items:
        raise ValidationError(
            "Must be a list of at most %(n)d strings.", code="invalid_list", params={"n": max_items}
        )
    for item in value:
        if not isinstance(item, str) or not item.strip() or len(item) > max_length:
            raise ValidationError(
                "Each item must be a non-empty string up to %(n)d chars.",
                code="invalid_list",
                params={"n": max_length},
            )


def validate_project_names(value) -> None:
    validate_string_list(value, max_items=20, max_length=100)
