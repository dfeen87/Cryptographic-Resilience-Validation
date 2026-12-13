"""Canonical finite-state maintenance under Phase 16A model M."""
from dataclasses import dataclass
from fractions import Fraction
from math import isqrt


def natural(value):
    return type(value) is int and value >= 0


@dataclass(frozen=True)
class Model:
    n: int
    q: int
    d: int
    regime: int
    overlap: bool
    a: int = 1
    b: int = 1

    def __post_init__(self):
        if (not all(map(natural, (self.n, self.q, self.d, self.regime, self.a, self.b)))
                or not 1 <= self.q <= self.n or self.d == 0 or self.regime not in (3, 4)
                or type(self.overlap) is not bool):
            raise ValueError("invalid maintenance model")

    @property
    def R(self):
        return (self.q if self.regime == 3 else 2 * self.q - self.n) - self.b - 1

    @property
    def S(self):
        return self.n - self.q - self.a - self.b

    @property
    def cap(self):
        return 1 + max(0, self.R, self.S)


@dataclass(frozen=True)
class State:
    online: tuple
    slots: tuple


def clean(model):
    return State((1,) * model.n, (((),) if model.overlap else (0,)) * (model.d - 1))


def validate(model, state):
    slots = state.slots
    if len(slots) != model.d - 1:
        raise ValueError("wrong number of deadline slots")
    groups = (state.online, *slots) if model.overlap else (state.online,)
    for ages in groups:
        if (not isinstance(ages, tuple)
                or any(not natural(age) or not 1 <= age <= model.cap for age in ages)
                or tuple(sorted(ages, reverse=True)) != ages):
            raise ValueError("invalid sorted age group")
    if not model.overlap and any(not natural(size) for size in slots):
        raise ValueError("invalid revoked slot count")
    if sum(shape(state)) != model.n:
        raise ValueError("inconsistent lane population")


def shape(state):
    return (len(state.online), *(len(slot) if isinstance(slot, tuple) else slot
                                 for slot in state.slots))


def no_older(left, right):
    if (shape(left) != shape(right) or
            any(type(a) is not type(b) for a,b in zip(left.slots,right.slots))):
        return False
    groups = [(left.online, right.online)]
    groups.extend((x, y) for x, y in zip(left.slots, right.slots)
                  if isinstance(x, tuple) and isinstance(y, tuple))
    return all(a <= b for x, y in groups for a, b in zip(x, y))


def rank(ages):
    """Exact on supplied ages, hence exact on clipped ages only."""
    return min(j + sum(age > j for age in ages)
               for j in range(min(len(ages), max(ages, default=0)) + 1))


def advance(model, ages):
    return tuple(min(model.cap, a + 1) for a in ages)


def transitions(model, state, widths=None):
    validate(model, state)
    if widths is None:
        widths = range(len(state.online) + 1)
        ordered_scan = True
    else:
        widths = tuple(widths)
        if any(not natural(w) or w > len(state.online) for w in widths):
            raise ValueError("invalid start width")
        ordered_scan = False
    old_offline = model.n - len(state.online)
    offline_ages = tuple(age for slot in state.slots for age in slot) if model.overlap else ()
    for w in widths:
        selected, outside = state.online[:w], state.online[w:]
        offline = old_offline + w
        out_rank = rank(outside) if offline <= model.S else None
        if out_rank is None or offline + out_rank > model.S:
            if ordered_scan:
                break
            continue
        safety_rank = rank(outside + selected + offline_ages) if model.overlap else out_rank
        if safety_rank > model.R:
            continue
        if model.d == 1:
            released, slots = w, ()
        elif model.overlap:
            released = len(state.slots[0])
            slots = tuple(advance(model, slot) for slot in state.slots[1:]) + (advance(model, selected),)
        else:
            released, *late = state.slots
            slots = (*late, w)
        online = advance(model, outside) + (1,) * released
        yield w, State(online, slots)


def integer_bound(n, d, R, S):
    """A true result is inconclusive. Maximize the integer concave quadratic."""
    hi = min(R, S)
    if hi < 1:
        return False
    vertex = (S - d) // 2
    candidates = {min(hi, max(1, j)) for j in (vertex, vertex + 1)}
    return any(d * n <= (d + j) * (S - j) for j in candidates)


def unit_bound(model):
    if model.d != 1:
        raise ValueError("one-step model required")
    return any(w * (min(model.R, model.S - w + 1) if model.overlap
                    else 1 + min(model.R, model.S - w)) >= model.n
               for w in range(1, model.S))


def radical_pass(n, d, overlap):
    base = (10 if overlap else 9) * d + 6
    radicand = 6 * d * (4 * d + 6) if overlap else 18 * d * (d + 2)
    return n >= base and (n - base) ** 2 >= 4 * radicand


def radical_lower(d, overlap):
    base = (10 if overlap else 9) * d + 6
    radicand = 6 * d * (4 * d + 6) if overlap else 18 * d * (d + 2)
    floor = isqrt(4 * radicand)
    return base + floor + (floor * floor != 4 * radicand)


def exclusion(model, clean_start=True):
    if model.S < 1 or model.R < 1:
        return "positive outside rank is necessary"
    if clean_start and model.R < model.d * (2 if model.overlap else 1):
        return "M5 clean-start threshold"
    if not integer_bound(model.n, model.d, model.R, model.S):
        return "M6 integer-witness bound"
    if model.d == 1 and not unit_bound(model):
        return "M4 exact one-step bound"
    if (clean_start and (model.a, model.b) == (1, 1) and model.regime == 3
            and model.n < (6 if model.overlap else 4) * model.d + 8):
        return "M7 clean-start bound"
    if (model.a, model.b, model.regime) == (1, 1, 4):
        if not radical_pass(model.n, model.d, model.overlap):
            return "M8 radical bound"
        if not model.overlap and (model.n, model.d) == (66, 3) and model.R != 8:
            return "M8 n=66 even-R exclusion"
    return None


def centered_period(widths):
    """Choose a minimum at a prefix boundary and record integral potential."""
    if not widths or any(not natural(w) for w in widths):
        raise ValueError("invalid period")
    period, total = len(widths), sum(widths)
    potential = [0]
    for w in widths:
        potential.append(potential[-1] + period * w - total)
    return {"period": period, "total": total,
            "boundary": min(range(period), key=potential.__getitem__),
            "potential": potential, "mean": str(Fraction(total, period))}


@dataclass(frozen=True)
class Node:
    state: State
    parent: object = None
    width: int = 0


def loop_word(node):
    end = node.state
    widths = []
    while node.parent is not None:
        widths.append(node.width)
        node = node.parent
        if no_older(end, node.state):
            period = tuple(reversed(widths))
            prefix = []
            while node.parent is not None:
                prefix.append(node.width)
                node = node.parent
            return tuple(reversed(prefix)), period
    return None


def solve(model, *, max_steps=None, max_frontier=None, prune=True, use_bounds=True, keep_layers=False):
    from maintenance_reference import certify_cycle

    limits = (max_steps, max_frontier)
    if any(limit is not None and not natural(limit) for limit in limits):
        return {"status": "invalid_input", "reason": "invalid search budget"}
    reason = exclusion(model) if use_bounds else None
    if reason:
        return {"status": "theorem_exclusion", "reason": reason}
    first = clean(model)
    layer = [Node(first)]
    sizes = [1]
    layers = [[first]] if keep_layers else None
    while layer:
        depth = len(sizes) - 1
        if max_steps is not None and depth >= max_steps:
            return {"status": "unknown", "reason": "step_budget", "layer_sizes": sizes,
                    "remaining_frontier": len(layer)}
        if max_frontier is not None and len(layer) > max_frontier:
            return {"status": "unknown", "reason": "frontier_budget", "layer_sizes": sizes,
                    "remaining_frontier": len(layer)}
        groups = {}
        for parent in layer:
            for width, state in transitions(model, parent.state):
                node = Node(state, parent, width)
                word = loop_word(node)
                if word is not None:
                    try:
                        witness = certify_cycle(model, *word, max_unroll=1)
                    except ValueError as error:
                        return {"status": "unknown", "reason": str(error), "layer_sizes": sizes,
                                "remaining_frontier": len(layer)}
                    return {"status": "certified_infinite", "layer_sizes": sizes,
                            "certificate": witness}
                group = groups.setdefault(shape(state), {})
                if state in group:
                    continue
                if prune and any(no_older(other, state) for other in group):
                    continue
                if prune:
                    for other in list(group):
                        if no_older(state, other):
                            del group[other]
                group[state] = node
        layer = [node for group in groups.values() for node in group.values()]
        sizes.append(len(layer))
        if layers is not None:
            layers.append([node.state for node in layer])
    result = {"status": "proved_empty_layer", "layer_sizes": sizes}
    if layers is not None:
        from maintenance_reference import check_empty_layers
        result["checked_successors"] = check_empty_layers(model, layers)
        result["layers"] = layers
    return result
