"""Bounded JSON parsing and validation against the packaged schema subset."""

from functools import lru_cache
from importlib.resources import files
import json
import re
from typing import TypeAlias

from .exceptions import ResourceLimitError, UnsupportedSchemaVersion, ValidationError

SCHEMA_VERSION = "1.0.0"
MAX_JSON_BYTES = 1_048_576
MAX_JSON_DEPTH = 24
MAX_JSON_NODES = 40_000
MAX_SAFE_INTEGER = (1 << 53) - 1

JsonValue: TypeAlias = "None | bool | int | str | list[JsonValue] | dict[str, JsonValue]"
Document: TypeAlias = dict[str, JsonValue]
Input: TypeAlias = Document | str | bytes

SCHEMAS = frozenset({
    "dependency_inventory", "adversarial_trajectory", "asset_migration", "assessment_result",
    "bitcoin_core_observation", "cryptographic_evidence", "cryptographic_threat_model",
    "utxo_exposure_inventory", "empirical_wallet_evidence", "mainnet_wallet_observation",
    "utxo_temporal_eligibility", "empirical_exposure_report",
    "authorization_architecture", "dependency_evidence",
    "dependency_completion_policy", "evidence_conditioned_assessment",
    "migration_report", "migration_comparison",
    "migration_strategy_family", "migration_strategy_assessment",
    "migration_sensitivity_study", "migration_sensitivity_assessment",
})


@lru_cache(maxsize=len(SCHEMAS))
def _schema(name: str) -> Document:
    if name not in SCHEMAS:
        raise ValidationError("Unknown schema name")
    return json.loads(files("crv").joinpath("schemas", f"{name}-{SCHEMA_VERSION}.json").read_bytes())


def schema(name: str, *, version: str = SCHEMA_VERSION) -> Document:
    """Return a detached copy of a supported JSON Schema."""
    if version != SCHEMA_VERSION:
        raise UnsupportedSchemaVersion("Unsupported assessment schema version")
    return json.loads(canonical(_schema(name)))


def canonical(value: JsonValue) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False, separators=(",", ":"))


def _reject_number(_: str) -> None:
    raise ValidationError("Only canonical JSON integer numbers are supported")


def _integer(value: str) -> int:
    if len(value) > 17:
        raise ValidationError("JSON integer exceeds the supported exact range")
    if value == "-0":
        raise ValidationError("Negative zero is unsupported")
    return int(value)


def _unique_object(pairs: list[tuple[str, JsonValue]]) -> Document:
    result: Document = {}
    for key, value in pairs:
        if key in result:
            raise ValidationError("Duplicate JSON object key")
        result[key] = value
    return result


def _decode(value: str | bytes) -> JsonValue:
    if len(value) > MAX_JSON_BYTES:
        raise ResourceLimitError("JSON byte limit exceeded")
    try:
        if type(value) is bytes:
            value = value.decode("utf-8")
        if len(value.encode("utf-8")) > MAX_JSON_BYTES:
            raise ResourceLimitError("JSON byte limit exceeded")
        return json.loads(
            value, object_pairs_hook=_unique_object, parse_int=_integer,
            parse_float=_reject_number, parse_constant=_reject_number,
        )
    except (UnicodeError, json.JSONDecodeError):
        raise ValidationError("Expected a UTF-8 JSON document") from None
    except RecursionError:
        raise ResourceLimitError("JSON nesting limit exceeded") from None


def _copy_json(value: JsonValue, remaining: list[int], depth: int = 0, *, string_limit: int = 128) -> JsonValue:
    if depth > MAX_JSON_DEPTH or remaining[0] <= 0:
        raise ResourceLimitError("JSON depth or node limit exceeded")
    remaining[0] -= 1
    if type(value) is dict:
        if len(value) > remaining[0]:
            raise ResourceLimitError("JSON node limit exceeded")
        result = {}
        for key, child in value.items():
            if type(key) is not str or len(key) > 64 or not key.isascii():
                raise ValidationError("Object keys must be short ASCII strings")
            remaining[1] -= len(key)
            result[key] = _copy_json(child, remaining, depth + 1, string_limit=string_limit)
        return result
    if type(value) is list:
        if len(value) > remaining[0]:
            raise ResourceLimitError("JSON node limit exceeded")
        return [_copy_json(child, remaining, depth + 1, string_limit=string_limit) for child in value]
    if type(value) is str:
        if len(value) > string_limit or not value.isascii():
            raise ValidationError("Strings must be short ASCII strings")
        remaining[1] -= len(value)
        if remaining[1] < 0:
            raise ResourceLimitError("JSON string budget exceeded")
        return value
    if type(value) is int and abs(value) <= MAX_SAFE_INTEGER:
        return value
    if value is None or type(value) is bool:
        return value
    raise ValidationError("Expected JSON values with exact safe-range integers")


def _check(value: JsonValue, rule: Document, defs: Document, loc: str) -> None:
    def fail() -> None:
        raise ValidationError(f"Invalid or unsupported value at {loc}")

    if "$ref" in rule:
        _check(value, defs[rule["$ref"].removeprefix("#/$defs/")], defs, loc)
        return
    if "const" in rule and value != rule["const"]:
        fail()
    if "enum" in rule and value not in rule["enum"]:
        fail()
    kind = rule.get("type")
    if kind == "object":
        if type(value) is not dict:
            fail()
        properties = rule["properties"]
        if value.keys() - properties.keys() or set(rule["required"]) - value.keys():
            fail()
        for key, child in value.items():
            _check(child, properties[key], defs, f"{loc}.{key}")
    elif kind == "array":
        if type(value) is not list or not rule.get("minItems", 0) <= len(value) <= rule["maxItems"]:
            fail()
        if rule.get("uniqueItems") and len({canonical(item) for item in value}) != len(value):
            fail()
        for item in value:
            _check(item, rule["items"], defs, f"{loc}[]")
    elif kind == "string":
        if type(value) is not str or ("pattern" in rule and re.fullmatch(rule["pattern"], value) is None):
            fail()
    elif kind == "integer":
        if type(value) is not int or not rule["minimum"] <= value <= rule["maximum"]:
            fail()
    elif kind == "boolean" and type(value) is not bool:
        fail()


def read_document(value: Input, name: str) -> Document:
    if type(value) in (str, bytes):
        value = _decode(value)
    string_limit = 32_768 if name in ("cryptographic_evidence", "empirical_wallet_evidence") else 128
    document = _copy_json(value, [MAX_JSON_NODES, MAX_JSON_BYTES], string_limit=string_limit)
    if type(document) is not dict:
        raise ValidationError("Expected a JSON object")
    if "schema_version" in document and document["schema_version"] != SCHEMA_VERSION:
        raise UnsupportedSchemaVersion("Unsupported assessment schema version")
    rule = _schema(name)
    _check(document, rule, rule["$defs"], "$")
    if len(canonical(document)) > MAX_JSON_BYTES:
        raise ResourceLimitError("Canonical JSON byte limit exceeded")
    return document


def normalize(value: JsonValue, *, ordered: bool = False) -> JsonValue:
    """Where the input contract has arrays, only the stage sequence is ordered."""
    if type(value) is dict:
        return {key: normalize(item, ordered=key == "stages") for key, item in value.items()}
    if type(value) is list:
        values = [normalize(item) for item in value]
        return values if ordered else sorted(values, key=canonical)
    return value
