"""Independent finite settlement state machine and temporal accounting."""
from collections import deque
from dataclasses import dataclass, replace
from math import inf
from typing import Iterable


@dataclass(frozen=True)
class Settlement:
    stage: str = "legacy"
    predecessor: int = 100
    successor: int = 0
    fees: int = 0


# Same modeling scope as the specification but formulated as a lineage journal.
SUCCESSORS = {
    "legacy": {"policy": "authorized"},
    "authorized": {"txprepare": "prepared"},
    "prepared": {"submit": "pending"},
    "pending": {"confirm": "settled", "reject": "expired", "replace": "prepared"},
    "settled": {"rollback": "legacy"},
    "expired": {"policy": "authorized"},
}
STAGES = tuple(SUCCESSORS)
NAMES = tuple(sorted({event for links in SUCCESSORS.values() for event in links}|{"idle","crash","release","tick","fault","reveal"}))


def apply(state, event, mutation=None):
    """Projection assumes authorization can be supplied for each guarded lifecycle event."""
    if event in {"idle","crash","release","tick","fault","reveal"}:
        return state
    destination=SUCCESSORS[state.stage].get(event)
    if destination is None:
        return None
    if event=="confirm":
        return Settlement(destination,state.predecessor if mutation=="duplicate" else 0,state.predecessor-1,1)
    if event=="rollback":
        return Settlement(destination,state.successor+state.fees,0,0)
    if event=="submit" and mutation=="premature":
        return Settlement(destination,0,state.predecessor-1,1)
    return replace(state,stage=destination)


def enumerate_reference():
    seen={Settlement()}
    pending=deque(seen)
    edges=[]
    while pending:
        current=pending.popleft()
        for name in NAMES:
            post=apply(current,name)
            if post is None:
                continue
            assert sum((post.predecessor,post.successor,post.fees))==100
            assert not (post.predecessor and post.successor)
            edges.append((current,name,post))
            if post not in seen:
                seen.add(post)
                pending.append(post)
    return sorted(edges,key=lambda item:(item[0].stage,item[1],item[2].stage))


def replay_lineage(events,mutation=None):
    states=[Settlement()]
    for event in events:
        next_state=apply(states[-1],event,mutation)
        if next_state is None:
            raise ValueError(f"Reference projection rejects {event}")
        states.append(next_state)
    return states


def horizon_report(confirmation_time, horizon, amount):
    if confirmation_time<0 or horizon<0 or amount<0:
        raise ValueError("Expected nonnegative time and integer satoshis")
    return {"post_event_unresolved":0 if confirmation_time<=horizon else amount,
            "pre_event_unresolved":0 if confirmation_time<horizon else amount,
            "satoshi_time":amount*min(confirmation_time,horizon)}


def trajectory_objectives(stages: Iterable[tuple], target):
    """Each row is (cut or None for infinity, dwell, exposed satoshis)."""
    floor=inf
    duration=exposure=0
    for idx,(cut,dwell,value) in enumerate(stages):
        if min(dwell,value)<0:
            raise ValueError("Negative dwell or exposure")
        numeric=inf if cut is None else cut
        if idx:
            floor=min(floor,numeric)
        duration+=dwell if numeric<target else 0
        exposure+=dwell*value
    return None if floor==inf else floor,duration,exposure


def optimize_objectives(trajectories, target):
    values=[trajectory_objectives(trace,target) for trace in trajectories]
    if not values:
        raise ValueError("Admissible family is empty")
    return {"J1":min((k for k,_,_ in values if k is not None),default=None),
            "J2":max(d for _,d,_ in values),"J3":max(x for _,_,x in values)}
