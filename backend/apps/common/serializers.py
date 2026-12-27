from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

L10N_SCHEMA = {
    "type": "object",
    "properties": {"uz": {"type": "string"}, "en": {"type": "string"}},
    "required": ["uz", "en"],
}


@extend_schema_field(L10N_SCHEMA)
class L10nField(serializers.Field):
    """`<base>_uz` va `<base>_en` ustunlarini {"uz": ..., "en": ...} ga yig'adi."""

    def __init__(self, base: str, **kwargs):
        self.base = base
        kwargs["source"] = "*"
        kwargs["read_only"] = True
        super().__init__(**kwargs)

    def to_representation(self, obj):
        return {"uz": getattr(obj, f"{self.base}_uz"), "en": getattr(obj, f"{self.base}_en")}
