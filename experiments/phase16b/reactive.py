"""Admissible deterministic bounded-detector games for Theorem 13g."""
from dataclasses import dataclass
from functools import cache


@dataclass(frozen=True)
class Game:
    N: int
    k: int
    A: int
    mu: int
    phi: int

    def __post_init__(self):
        if any(type(x) is not int or x < 0 for x in vars(self).values()) or self.k < 2:
            raise ValueError("expected natural parameters and k >= 2")

    @property
    def static_cost(self):
        return max(0, self.N - 1) // (self.k - 1)

    @property
    def value(self):
        if self.A < self.k:
            return 0
        if self.mu >= self.k - 1:
            return self.static_cost
        return min(self.static_cost, 1 + (self.A + self.phi - self.k) // (self.k - 1 - self.mu))


def static(game):
    return lambda h: bool(h) and len(h) % (game.k - 1) == 0


def reactive(game, *, ignore_phi=False):
    if game.A < game.k or game.mu >= game.k - 1:
        raise ValueError("reactive policy requires the intermediate branch")
    r = game.k - 1 - game.mu
    prior_cap = game.A + (0 if ignore_phi else game.phi) - game.k

    def policy(history):
        prior = current = 0
        for signal in history:
            if current >= r and prior <= prior_cap:
                prior += current
                current = 0
            current += signal
        return current >= r and prior <= prior_cap

    return policy


def optimal_policy(game):
    if game.A < game.k:
        return lambda _: False
    if game.mu >= game.k - 1 or game.value == game.static_cost:
        return static(game)
    return reactive(game)


def trace(game, policy, events):
    """Chronological realized play with pre-observation resets and spent budgets."""
    history, result = (), []
    epoch = captures = misses = false_alarms = resets = 0
    for t, (x, y) in enumerate(events):
        if t >= game.N or type(x) is not int or type(y) is not int or x not in (0, 1) or y not in (0, 1):
            raise ValueError("invalid event")
        reset = t > 0 and policy(history)
        resets += reset
        epoch = x + (0 if reset else epoch)
        captures += x
        misses += x * (1 - y)
        false_alarms += (1 - x) * y
        if captures > game.A or misses > game.mu or false_alarms > game.phi:
            raise ValueError(f"unreachable event at decision {t}")
        result.append({"t": t, "reset": bool(reset), "capture": x, "signal": y,
                       "captures": captures, "misses": misses, "false_alarms": false_alarms,
                       "epoch_captures": epoch, "resets": resets, "breach": epoch >= game.k})
        history += (y,)
    return result


def reversed_count(policy, reverse_history):
    return sum(bool(policy(tuple(reversed(reverse_history[-j:]))))
               for j in range(1, len(reverse_history)))


def forcing_play(game, policy):
    """Return a full-length costly play or an admissible breach witness."""
    if game.A < game.k or game.value == 0 or game.mu >= game.k - 1:
        events = [(0, 0)] * game.N
        run = trace(game, policy, events)
        if game.value and sum(row["reset"] for row in run) < game.value:
            start = 0
            for row in run:
                t = row["t"]
                if row["reset"]:
                    start = t
                if t - start + 1 == game.k:
                    events[start:t] = [(1, 0)] * (game.k - 1)
                    events[t] = (1, 1)
                    return "breach", trace(game, policy, events[:t + 1])
            raise RuntimeError("missing silent block")
        return "costly", run

    r = game.k - 1 - game.mu
    signals = []
    for _ in range(game.value):
        start = len(signals)
        for index in range(game.k - 1):
            signals.append(int(index < r))
            if policy(tuple(signals)):
                break
        else:
            actual = allocate_alerts(signals[:start], game.phi)
            actual.extend((1, y) for y in signals[start:])
            actual.append((1, 1))
            breach = trace(game, policy, actual)
            if not breach[-1]["breach"]:
                raise RuntimeError("constructed counterfactual failed to breach")
            return "breach", breach
    actual = allocate_alerts(signals, game.phi)
    actual.extend([(0, 0)] * (game.N - len(actual)))
    run = trace(game, policy, actual)
    if len(run) != game.N or run[-1]["resets"] < game.value:
        raise RuntimeError("forcing trace does not attain the bound")
    return "costly", run


def allocate_alerts(signals, phi):
    result = []
    for y in signals:
        false_alarm = y == 1 and phi > 0
        phi -= false_alarm
        result.append((0 if false_alarm else y, y))
    return result


def belief_value(game):
    """Independent unpruned decision tree, memoized by exact belief set."""
    @cache
    def visit(t, belief):
        if t == game.N:
            return 0
        best = None
        for reset in ((False,) if t == 0 else (False, True)):
            children = [set(), set()]
            breach = False
            for epoch, a, fn, fp in belief:
                for x, y in ((0, 0), (0, 1), (1, 0), (1, 1)):
                    nxt = ((0 if reset else epoch) + x, a + x,
                           fn + x * (1 - y), fp + (1 - x) * y)
                    if nxt[1] > game.A or nxt[2] > game.mu or nxt[3] > game.phi:
                        continue
                    breach |= nxt[0] >= game.k
                    children[y].add(nxt)
            if breach:
                continue
            costs = [visit(t + 1, frozenset(child)) for child in children if child]
            if any(cost is None for cost in costs):
                continue
            cost = int(reset) + max(costs)
            best = cost if best is None else min(best, cost)
        return best

    return visit(0, frozenset({(0, 0, 0, 0)}))


def policy_tree_value(game, policy):
    """Exhaust an explicit policy on admissible events only, for short horizons."""
    def visit(history, epoch, a, fn, fp):
        if len(history) == game.N:
            return 0
        reset = bool(history) and policy(history)
        costs = []
        for x, y in ((0, 0), (0, 1), (1, 0), (1, 1)):
            u, aa, nn, pp = (0 if reset else epoch) + x, a + x, fn + x * (1 - y), fp + (1 - x) * y
            if aa > game.A or nn > game.mu or pp > game.phi:
                continue
            if u >= game.k:
                return None
            tail = visit((*history, y), u, aa, nn, pp)
            if tail is None:
                return None
            costs.append(tail)
        return int(reset) + max(costs)

    return visit((), 0, 0, 0, 0)
