"""Next-block temporal gates under an explicit chain context."""

from dataclasses import dataclass
from typing import Literal

from .._contract import Document, read_document
from ..exceptions import ValidationError

COINBASE_MATURITY = 100
LOCKTIME_THRESHOLD = 500_000_000
ELIGIBILITY = (
    "known_temporal_conditions_satisfied", "known_temporal_condition_unsatisfied",
    "coinbase_maturity_pending", "unconfirmed_dependency", "eligibility_unresolved", "unsupported_predicate",
)


@dataclass(frozen=True)
class ChainContext:
    """A next-block scenario anchored to a named tip and its median time past."""

    network: Literal["main", "regtest"]
    tip_height: int
    tip_hash: str
    median_time_past: int
    ruleset: Literal["modern", "archival_pre_cltv"]

    def __post_init__(self):
        read_document(self.to_dict(), "utxo_temporal_eligibility")
        if self.ruleset == "archival_pre_cltv" and (self.network != "main" or self.tip_height != 100):
            raise ValidationError("Archival rules are confined to the registered mainnet height-100 cohort")
        if self.ruleset == "modern" and self.network == "main" and self.tip_height < 709_632:
            raise ValidationError("Modern mainnet profile requires a tip at or after Taproot activation")

    @property
    def candidate_height(self) -> int:
        return self.tip_height + 1

    def to_dict(self) -> Document:
        return {"schema_version": "1.0.0", "contract": "utxo_temporal_eligibility", "network": self.network,
                "tip_height": self.tip_height, "tip_hash": self.tip_hash, "median_time_past": self.median_time_past,
                "ruleset": self.ruleset, "candidate_height": self.candidate_height}


def _temporal(route: dict, context: ChainContext) -> str:
    if route["predicate"] == "unsupported":
        return "unsupported"
    lock = route.get("locktime")
    if lock is None:
        return "satisfied"
    if context.ruleset != "modern":
        return "unresolved"
    cutoff = context.candidate_height if lock < LOCKTIME_THRESHOLD else context.median_time_past
    return "satisfied" if lock < cutoff else "unsatisfied"


def evaluate(row: dict, routes: list[dict], alternatives: str, context: ChainContext) -> tuple[str, list[str], int | None]:
    """Measure only supported coinbase and temporal gates for each route."""
    confirmations = row["confirmations"]
    coinbase = row["coinbase"]
    if type(confirmations) is not int or not 0 <= confirmations <= context.candidate_height or type(coinbase) is not bool:
        raise ValidationError("Output chain state is inconsistent with the declared tip")
    if confirmations == 0:
        if coinbase:
            raise ValidationError("A node-local unconfirmed row cannot be a coinbase output")
        return "unconfirmed_dependency", ["not_evaluated"] * len(routes), None
    created = context.candidate_height - confirmations
    if coinbase and created == 0:
        raise ValidationError("Genesis coinbase is outside the observable UTXO profile")
    if coinbase and context.candidate_height - created < COINBASE_MATURITY:
        return "coinbase_maturity_pending", ["not_evaluated"] * len(routes), created
    times = [_temporal(route, context) for route in routes]
    if "satisfied" in times:
        eligibility = "known_temporal_conditions_satisfied"
    elif times and all(status == "unsupported" for status in times):
        eligibility = "unsupported_predicate"
    elif times and all(status == "unsatisfied" for status in times) and alternatives == "supported_template":
        eligibility = "known_temporal_condition_unsatisfied"
    else:
        eligibility = "eligibility_unresolved"
    return eligibility, times, created
