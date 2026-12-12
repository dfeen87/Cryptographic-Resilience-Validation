"""Independent DEF-007 oracle for the fixed three-stage laboratory profile."""


def replay(metrics, sats, dwell, threshold, *, shared, budget):
    if (type(sats) is not int or sats < 0 or type(threshold) is not int or threshold <= 0
            or type(dwell) is not tuple or len(dwell) != 3
            or any(type(h) is not int or h < 0 for h in dwell) or not sum(dwell)
            or type(shared) is not bool or type(budget) is not int or budget not in (0, 1)):
        raise ValueError("outside the static three-stage oracle domain")
    # The predecessor needs a. The successor needs a, or a AND b in the
    # separate control. No additional routes, reductions or stage-wide targets.
    traces = [()] + ([("root-a",), ("root-b",)] if budget == 1 else [])
    required = [{"root-a"}, {"root-a"}, {"root-a"} if shared else {"root-a", "root-b"}]

    def score(failed):
        cuts = [len(target.difference(failed)) for target in required]
        hours = sum(h for h, k in zip(dwell, cuts) if k < threshold)
        return min(cuts[1:]), hours, sats * hours

    scores = {t: score(t) for t in traces}
    for i, key in enumerate(("J1", "J2", "J3")):
        row = metrics[key]
        if row["kind"] != "exact" or len(row["witness"]) != 3:
            raise ValueError("unknown or truncated objective")
        states = [tuple(state) for state in row["witness"]]
        if len(set(states)) != 1 or states[0] not in scores:
            raise ValueError("inadmissible static witness")
        optimum = (min if i == 0 else max)(s[i] for s in scores.values())
        if type(row["value"]) is not int or row["value"] != optimum or scores[states[0]][i] != optimum:
            raise ValueError("wrong score or witness")
    return tuple(metrics[k]["value"] for k in ("J1", "J2", "J3"))
