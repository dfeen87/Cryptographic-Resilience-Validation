"""10D. Finite experimental reporting logic. No transaction interface."""
from dataclasses import dataclass
from enum import Enum


class Status(Enum):
    YES = "satisfied_within_scope"
    NO = "violated"
    GAP = "unknown"
    OUT = "out_of_scope"


def criterion(values):
    if type(values) is not dict or set(values) != set("MEPIO"):
        return Status.GAP
    if any(type(value) is not Status for value in values.values()):
        return Status.GAP
    states = set(values.values())
    for state in (Status.NO, Status.GAP, Status.OUT):
        if state in states:
            return state
    return Status.YES if states == {Status.YES} else Status.GAP


@dataclass(frozen=True)
class Claim:
    architecture: str
    policy: str
    build: str
    threat: str
    event: str
    interval: tuple[int, int]
    assets: str
    domain: str


@dataclass(frozen=True)
class Appraisal:
    condition: str
    claim: Claim
    status: Status
    source: str
    reason: str
    validity: tuple[int, int]


def text(value):
    return type(value) is str and bool(value.strip())


def interval(value):
    return (type(value) is tuple and len(value) == 2
            and all(type(t) is int and t >= 0 for t in value) and value[0] <= value[1])


def valid_claim(claim):
    return (type(claim) is Claim and interval(claim.interval) and all(map(text, (
        claim.architecture, claim.policy, claim.build, claim.threat, claim.event,
        claim.assets, claim.domain))))


def qualify(claim, appraisals, as_of):
    """Aggregate supplied appraisals for a single claim. Source appraisal is external."""
    conditions = dict.fromkeys("MEPIO", Status.GAP)
    if not valid_claim(claim) or type(as_of) is not int or as_of < 0 or type(appraisals) is not tuple:
        return Status.GAP, conditions, ("invalid_request",)

    accepted = {condition: set() for condition in conditions}
    issues = set()
    for item in appraisals:
        if (type(item) is not Appraisal or not text(item.condition)
                or item.condition not in conditions or type(item.status) is not Status
                or not valid_claim(item.claim) or not text(item.source)
                or not text(item.reason) or not interval(item.validity)):
            issues.add("invalid_appraisal")
            continue
        if item.claim != claim:
            issues.add(f"{item.condition}:scope_mismatch")
            continue
        if not item.validity[0] <= as_of <= item.validity[1]:
            issues.add(f"{item.condition}:outside_validity")
            continue
        accepted[item.condition].add(item.status)

    for condition, states in accepted.items():
        if not states:
            issues.add(f"{condition}:missing_appraisal")
        elif Status.NO in states and Status.YES in states:
            conditions[condition] = Status.NO
            issues.add(f"{condition}:contradictory_appraisals")
        else:
            conditions[condition] = min(states, key=(Status.NO, Status.GAP, Status.OUT, Status.YES).index)

    result = criterion(conditions)
    return Status.GAP if result is Status.YES and issues else result, conditions, tuple(sorted(issues))


def eligible(*, authentic, identity, consistent, fresh, complete, budget, witness, boundary):
    """Admit to a scoped computation only. These are abstract predicates, never wire data."""
    return all(v is True for v in (authentic, identity, consistent, fresh, complete,
                                   budget, witness, boundary))


def advance(stage, event, serial, amount, expected, valid):
    """One predecessor, exactly one optional equal successor and no external flows."""
    if type(stage) is not int or stage not in (0, 1) or type(serial) is not int:
        raise ValueError("invalid stage")
    if valid is not True or serial != stage + 1 or event != ("authorize", "confirm")[stage]:
        raise ValueError("ineligible event")
    if type(amount) is not int or type(expected) is not int or amount != expected or amount < 0:
        raise ValueError("outside value model")
    return stage + 1


def balance(stage, value):
    if type(stage) is not int or stage not in (0, 1, 2) or type(value) is not int or value < 0:
        raise ValueError("outside ledger")
    return (value if stage < 2 else 0, value if stage == 1 else 0,
            value if stage == 2 else 0)
