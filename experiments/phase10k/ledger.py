"""Finite branch-indexed stock. All external flows are declared, in integer units."""
from dataclasses import dataclass


def natural(x):
    if type(x) is not int or x < 0:
        raise ValueError("nonnegative integer required")
    return x


def label(x):
    if type(x) is not str or not x.strip():
        raise ValueError("empty identity")
    return x


@dataclass(frozen=True)
class Lot:
    gross: int
    tag: int

    def __post_init__(self):
        if natural(self.tag) > natural(self.gross):
            raise ValueError("tag exceeds capacity")

    def __add__(self, other):
        return Lot(self.gross + other.gross, self.tag + other.tag)


ZERO = Lot(0, 0)


def allocations(capacities, tracked):
    """All integral routings of one fungible tag, including fee/exit bins."""
    caps = tuple(natural(c) for c in capacities)
    remaining = sum(caps)
    if natural(tracked) > remaining:
        raise ValueError("infeasible tracked total")

    def visit(i, left, total):
        if i == len(caps):
            yield ()
            return
        after = total - caps[i]
        for x in range(max(0, left - after), min(left, caps[i]) + 1):
            for suffix in visit(i + 1, left - x, after):
                yield (x,) + suffix

    yield from visit(0, tracked, remaining)


@dataclass(frozen=True)
class Transfer:
    inputs: tuple
    outputs: tuple  # (new name, Lot) pairs
    inflow: Lot = ZERO
    exit: Lot = ZERO
    fee: Lot = ZERO


@dataclass(frozen=True)
class Stock:
    live: tuple = ()
    seen: frozenset = frozenset()
    funded: Lot = ZERO
    left: Lot = ZERO
    fees: Lot = ZERO

    def apply(self, tx):
        if (type(tx) is not Transfer or type(tx.inputs) is not tuple
                or type(tx.outputs) is not tuple or
                any(type(x) is not Lot for x in (tx.inflow, tx.exit, tx.fee))):
            raise ValueError("transfer")
        live = dict(self.live)
        entering = tx.inflow
        for key in tx.inputs:
            if label(key) not in live:
                raise ValueError("absent or already spent")
            entering += live.pop(key)
        leaving = tx.exit + tx.fee
        for output in tx.outputs:
            if type(output) is not tuple or len(output) != 2 or type(output[1]) is not Lot:
                raise ValueError("output")
            key, lot = output
            if label(key) in self.seen or key in live:
                raise ValueError("reused output identity")
            live[key] = lot
            leaving += lot
        if entering != leaving:
            raise ValueError("balance of gross or tagged stock")
        result = Stock(tuple(sorted(live.items())), self.seen.union(live),
                       self.funded + tx.inflow, self.left + tx.exit, self.fees + tx.fee)
        if sum(live.values(), ZERO) + result.left + result.fees != result.funded:
            raise AssertionError("prefix balance")
        return result


class Ledger:
    """One immutable assignment at each node. Different assignments use separate trees."""
    def __init__(self):
        self._nodes = {None: (None, None, Stock())}

    def add(self, name, parent, tx):
        if label(name) in self._nodes or parent not in self._nodes:
            raise ValueError("duplicate node or unknown parent")
        snapshot = self._nodes[parent][2].apply(tx)
        self._nodes[name] = parent, tx, snapshot

    def stock(self, tip):
        if tip is None or tip not in self._nodes:
            raise ValueError("unknown view")
        return self._nodes[tip][2]

    def path(self, tip):
        self.stock(tip)
        path = []
        while tip is not None:
            path.append(tip)
            tip = self._nodes[tip][0]
        return tuple(reversed(path))

    def transfers(self, tip):
        return tuple(self._nodes[node][1] for node in self.path(tip))

    def replay(self, tip):
        state = Stock()
        for node in self.path(tip):
            state = state.apply(self._nodes[node][1])
        return state


@dataclass(frozen=True)
class View:
    tip: str
    hours: int


class Observations:
    """Atomic in this sequential model only. Even A→B→A invalidates the old handle."""
    def __init__(self, ledger):
        self._ledger = ledger
        self._history = []

    @property
    def history(self):
        return tuple(self._history)

    def observe(self, tip, hours):
        self._ledger.stock(tip)
        view = View(tip, natural(hours))
        self._history.append(view)
        return view

    def active(self, handle):
        if not self._history or handle is not self._history[-1]:
            raise ValueError("stale observation")
        return self._ledger.stock(handle.tip)
