"""10D. Finite experimental reporting logic. No transaction interface."""
from enum import Enum


class Status(Enum):
    YES = "satisfied_within_scope"
    NO = "violated"
    GAP = "unknown"
    OUT = "out_of_scope"


def criterion(values):
    if type(values) is not dict or set(values) != set("MEPIO"):
        return Status.GAP
    states = set(values.values())
    for state in (Status.NO, Status.GAP, Status.OUT):
        if state in states:
            return state
    return Status.YES if states == {Status.YES} else Status.GAP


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
