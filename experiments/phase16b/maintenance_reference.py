"""Lane-identity and bipartite-matching reference for model M."""
from dataclasses import dataclass
from itertools import combinations


@dataclass(frozen=True)
class Lane:
    installed: int
    returns_at: int | None = None


def matching(windows):
    """Maximum matching by augmenting paths on explicit slot lists."""
    owner = {}

    def augment(lane, seen):
        for slot in windows[lane]:
            if slot in seen:
                continue
            seen.add(slot)
            if slot not in owner or augment(owner[slot], seen):
                owner[slot] = lane
                return True
        return False

    for lane in range(len(windows)):
        augment(lane, set())
    return tuple(sorted((lane, slot) for slot, lane in owner.items()))


def snapshot(model, lanes, t):
    from maintenance import State

    def ages(group):
        return tuple(sorted((min(model.cap, t - lane.installed + 1) for lane in group),
                            reverse=True))

    online = ages(lane for lane in lanes if lane.returns_at is None)
    groups = [tuple(lane for lane in lanes if lane.returns_at == t + remaining)
              for remaining in range(1, model.d)]
    slots = tuple(ages(group) if model.overlap else len(group) for group in groups)
    return State(online, slots)


def stage(model, lanes, t, picked):
    if len(lanes) != model.n or any(
            lane.installed > t or (lane.returns_at is not None
                                   and not t < lane.returns_at < t + model.d)
            for lane in lanes):
        raise ValueError("inconsistent pre-choice lane history")
    picked = tuple(picked)
    if len(set(picked)) != len(picked) or any(
            type(index) is not int or not 0 <= index < len(lanes)
            or lanes[index].returns_at is not None for index in picked):
        raise ValueError("selection must use distinct online lanes")
    after = tuple(Lane(lane.installed, t + model.d) if index in picked else lane
                  for index, lane in enumerate(lanes))
    outside = tuple(i for i, lane in enumerate(after) if lane.returns_at is None)
    occupied = model.n - len(outside)

    def match(indices):
        # At most n slots can be matched. Truncating to the last n opportunities
        # preserves matching cardinality for windows sharing their right endpoint.
        windows = [range(max(after[i].installed, t + 1 - model.n), t + 1) for i in indices]
        return tuple((indices[i], slot) for i, slot in matching(windows))

    outside_edges = match(outside)
    safety_edges = match(tuple(range(model.n))) if model.overlap else outside_edges
    next_lanes = tuple(Lane(t + 1) if lane.returns_at == t + 1 else lane for lane in after)
    record = {"t": t, "width": len(picked), "picked": picked, "offline": occupied,
              "outside_rank": len(outside_edges), "safety_rank": len(safety_edges),
              "outside_matching": outside_edges, "safety_matching": safety_edges}
    return occupied + len(outside_edges) <= model.S and len(safety_edges) <= model.R, next_lanes, record


def oldest(lanes, width):
    online = sorted((lane.installed, i) for i, lane in enumerate(lanes) if lane.returns_at is None)
    if type(width) is not int or not 0 <= width <= len(online):
        raise ValueError("invalid labeled start width")
    return tuple(i for _, i in online[:width])


def encode(state):
    return {"online": state.online, "slots": state.slots}


def weakly_younger(a, b):
    groups = [(a.online, b.online), *zip(a.slots, b.slots)]
    if len(a.slots) != len(b.slots):
        return False
    for x, y in groups:
        if isinstance(x, tuple) and isinstance(y, tuple):
            if len(x) != len(y) or any(i > j for i, j in zip(x, y)):
                return False
        elif type(x) is not int or type(y) is not int or x != y:
            return False
    return True


def certify_cycle(model, prefix, period, *, max_unroll=32, warm=None):
    if not period or type(max_unroll) is not int or max_unroll < 1:
        raise ValueError("cycle must be nonempty with a positive replay limit")
    lanes = (Lane(0),) * model.n if warm is None else tuple(warm)
    t, steps = 0, []

    def replay(word):
        nonlocal t, lanes
        for width in word:
            previous = snapshot(model, lanes, t)
            ok, successor, record = stage(model, lanes, t, oldest(lanes, width))
            if not ok:
                raise ValueError(f"illegal labeled stage at t={t}")
            record["pre"] = encode(previous)
            record["next"] = encode(snapshot(model, successor, t + 1))
            steps.append(record)
            lanes = successor
            t += 1

    replay(prefix)
    boundaries = [snapshot(model, lanes, t)]
    for copies in range(1, max_unroll + 1):
        replay(period)
        end = snapshot(model, lanes, t)
        matches = [(i, start) for i, start in enumerate(boundaries) if weakly_younger(end, start)]
        if matches:
            i, start = matches[-1]
            return {"prefix": tuple(prefix) + tuple(period) * i,
                    "period": tuple(period) * (copies - i),
                    "start_type": "clean" if warm is None else "warm",
                    "initial_lanes": [vars(lane) for lane in ((Lane(0),) * model.n if warm is None else warm)],
                    "cap": model.cap, "start": encode(start), "end": encode(end),
                    "shape": [len(start.online), *[len(s) if isinstance(s, tuple) else s
                                                    for s in start.slots]],
                    "direction": "end_no_older_than_start", "steps": steps}
        boundaries.append(end)
    raise ValueError("cycle failed to close within replay budget")


def feasible_words(model, horizon, *, warm=None):
    """Enumerate all labeled online subsets, grouping by the entire width word."""
    lanes = (Lane(0),) * model.n if warm is None else tuple(warm)
    paths = {(): {lanes}}
    all_words = [set(paths)]
    for t in range(horizon):
        next_paths = {}
        for word, states in paths.items():
            for state in states:
                online = [i for i, lane in enumerate(state) if lane.returns_at is None]
                for width in range(len(online) + 1):
                    for chosen in combinations(online, width):
                        ok, successor, _ = stage(model, state, t, chosen)
                        if ok:
                            next_paths.setdefault((*word, width), set()).add(successor)
        paths = next_paths
        all_words.append(set(paths))
    return all_words


def circular_coverage(model, prefix, period):
    """Check the specific M8 proof using 4d-start blocks and startup capacity."""
    d = model.d
    if len(prefix) != 2 * d or len(period) != d:
        raise ValueError("expected 2d prefix and d period")
    if any(type(w) is not int or w < 0 for w in (*prefix, *period)):
        raise ValueError("invalid width in coverage certificate")
    if 4 * sum(period) < model.n:
        raise ValueError("four periods do not cover the population")
    if any(w < period[i % d] for i, w in enumerate(prefix)):
        raise ValueError("prefix fails aligned block dominance")
    tape = (*prefix, *period, *period)
    first = [sum(tape[max(0, t + 1 - d):t + 1]) for t in range(3 * d)]
    if (sum(tape[:3 * d + 1]) < model.n
            or any(offline + min(t + 1, 3 * d) > model.S for t, offline in enumerate(first))
            or sum(period) + 3 * d > model.S
            or model.R < (4 if model.overlap else 3) * d):
        raise ValueError("startup or steady-state rank budget fails")
    return {"first_offline_totals": first, "first_3d_plus_one_starts": sum(tape[:3*d+1]),
            "four_period_starts": 4 * sum(period)}


def check_empty_layers(model, layers):
    """Regenerate all legal same-width transitions with an independent rank recurrence."""
    from maintenance import State

    def bounded(ages):
        used = 0
        for a in sorted(ages):
            if a > used:
                used += 1
        return used

    def shifted(ages):
        return tuple(sorted((min(a + 1, model.cap) for a in ages), reverse=True))

    def successors(s):
        for w in range(len(s.online)+1):
            tail = s.online[w:]
            off = model.n - len(tail)
            if off > model.S or off + bounded(tail) > model.S:
                continue
            eligible = s.online + sum(s.slots, ()) if model.overlap else tail
            if bounded(eligible) > model.R:
                continue
            if model.d == 1:
                fresh, rest = w, ()
            elif model.overlap:
                fresh = len(s.slots[0])
                rest = tuple(map(shifted,s.slots[1:])) + (shifted(s.online[:w]),)
            else:
                fresh, *remaining = s.slots
                rest = (*remaining,w)
            yield State(shifted(tail) + (1,)*fresh, rest)

    clean_slots = ((),)*(model.d-1) if model.overlap else (0,)*(model.d-1)
    if not layers or layers[0] != [State((1,)*model.n,clean_slots)] or layers[-1]:
        raise ValueError("invalid endpoints in negative certificate")
    count = 0
    for source, target in zip(layers,layers[1:]):
        grouped = {}
        shape = lambda s: (len(s.online), *(len(x) if isinstance(x,tuple) else x for x in s.slots))
        for s in target:
            grouped.setdefault(shape(s),[]).append(s)
        for s in source:
            for nxt in successors(s):
                count += 1
                if not any(weakly_younger(r,nxt) for r in grouped.get(shape(nxt),())):
                    raise ValueError("uncovered legal successor in negative certificate")
    return count


def labeled_graph(model):
    """Unpruned finite graph over actual lane IDs, checked by sink peeling."""
    from collections import deque

    if model.n > 5:
        raise ValueError("labeled graph oracle is limited to five lanes")
    initial = (Lane(0),)*model.n
    queue = deque([initial])
    seen = {initial}
    successors = {}
    predecessors = {}
    while queue:
        state = queue.popleft()
        choices = [i for i,lane in enumerate(state) if lane.returns_at is None]
        successors[state] = set()
        for w in range(len(choices)+1):
            for picked in combinations(choices,w):
                ok, shifted, _ = stage(model,state,0,picked)
                if not ok:
                    continue
                # A time translation leaves every eligibility window invariant.
                nxt = tuple(Lane(max(1-model.cap,lane.installed-1),
                                 None if lane.returns_at is None else lane.returns_at-1)
                            for lane in shifted)
                successors[state].add(nxt)
                predecessors.setdefault(nxt,set()).add(state)
                if nxt not in seen:
                    queue.append(nxt)
                    seen.add(nxt)
    heads = {s:len(edges) for s,edges in successors.items()}
    sinks = deque(s for s,count in heads.items() if count == 0)
    while sinks:
        dead = sinks.popleft()
        for pred in predecessors.get(dead,()):
            heads[pred] -= 1
            if heads[pred] == 0:
                sinks.append(pred)
    return {"survives": heads[initial] > 0,"states":len(seen),
            "edges":sum(map(len,successors.values()))}
