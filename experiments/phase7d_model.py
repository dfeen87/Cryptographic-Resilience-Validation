"""Phase 7D.1 solver-independent SMT-LIB transition relation.

Integers are unbounded except named finite identity masks and stages.
"""
from itertools import product


FIELDS = ("E","R0","R1","Q","N","D","K","F","U","V","W","C","q","n","e","M","P","L","S","B","H","X")
INPUTS = ("tag","iw","ie","iq","inonce","who","cert","durable","intent","enroll","newF","dt","respond")
BOOLEANS = {"cert","durable","intent","enroll"}
EVENTS = ("idle","prepare","authorize","ack","commit","restore","crash","latch","sync0","sync1","release",
          "execute","policy","txprepare","submit","confirm","reject","replace","rollback","fault","reveal","tick")


def app(op,*args):
    return f"({op} {' '.join(map(str,args))})"


def AND(*args):
    return app("and",*args) if args else "true"


def OR(*args):
    return app("or",*args) if args else "false"


def NOT(x):
    return app("not",x)


def eq(*args):
    return app("=",*args)


def le(a,b):
    return app("<=",a,b)


def lt(a,b):
    return app("<",a,b)


def add(*args):
    return app("+",*args) if args else "0"


def sub(a,b):
    return app("-",a,b)


def ite(a,b,c):
    return app("ite",a,b,c)


def implication(a,b):
    return app("=>",a,b)


def bit(mask,i):
    return eq(app("mod",app("div",mask,2**i),2),1)


def count(bools):
    return add(*(ite(x,1,0) for x in bools))


def between(x,a,b):
    return AND(le(a,x),le(x,b))


def symbols(t):
    return {name:f"{name}_{t}" for name in FIELDS}


def inputs(t):
    return {name:f"{name}_{t}" for name in INPUTS}


def declarations(states,steps):
    items=[f"(declare-const {x} Int)" for t in range(states) for x in symbols(t).values()]
    items+= [f"(declare-const {x} {'Bool' if name in BOOLEANS else 'Int'})"
             for t in range(steps) for name,x in inputs(t).items()]
    return items


def init(s,budget):
    return AND(*(eq(s[k],100 if k=="L" else 0) for k in FIELDS if k!="F"),
               mask_domain(s["F"],budget))


def mask_domain(x,budget):
    return AND(between(x,0,63),le(count([bit(x,i) for i in range(6)]),budget))


def lineage(s):
    return AND(between(s["P"],0,5),
               ite(eq(s["P"],4),AND(eq(s["L"],0),eq(s["S"],99),eq(s["B"],1)),
                   AND(eq(s["L"],100),eq(s["S"],0),eq(s["B"],0))))


def invariant(s,budget):
    E,R0,R1,Q,N,D,K,F,U,V,W,C,q,n,e,M,P,L,S,B,H,X = (s[k] for k in FIELDS)
    return AND(*(le(0,x) for x in (E,Q,N,D,V,W,H,X)),le(D,E),
               *(between(r,E,add(E,1)) for r in (R0,R1)),between(K,0,1),between(U,0,1),
               mask_domain(F,budget),between(C,0,2),between(M,0,15),implication(NOT(eq(C,2)),eq(M,0)),
               le(V,Q),le(W,N),implication(eq(V,Q),eq(W,N)),implication(eq(Q,0),eq(N,0)),
               implication(lt(0,C),AND(eq(q,add(Q,1)),le(N,n),eq(e,E))),
               lineage(s))


def governance_hits(s):
    a,b,c=[bit(s["F"],j) for j in range(3)]
    shared=AND(eq(s["U"],1),bit(s["F"],5))
    return OR(a,shared),OR(b,shared),c


def governance_floor(s):
    a,b,c=governance_hits(s)
    uncovered=count([NOT(v) for v in (a,b,c)])
    shared_cover=add(ite(AND(a,b),0,1),ite(c,0,1))
    return ite(AND(eq(s["U"],1),lt(shared_cover,uncovered)),shared_cover,uncovered)


def direct_harm(s):
    return OR(AND(lt(0,s["L"]),bit(s["F"],3)),
              AND(lt(0,s["S"]),bit(s["F"],3),bit(s["F"],4)))


def context(u,epoch):
    return AND(u["cert"],eq(u["iw"],7),eq(u["ie"],epoch))


def bound(u,Q,N,E):
    return AND(context(u,E),eq(u["iq"],Q),eq(u["inonce"],N))


def event(u,name):
    return eq(u["tag"],EVENTS.index(name))


def admissibility(s,z,u,family,budget):
    before,after=s["F"],z["F"]
    lost=[AND(bit(before,i),NOT(bit(after,i))) for i in range(6)]
    acquired=[AND(NOT(bit(before,i)),bit(after,i)) for i in range(6)]
    can_remedy=AND(context(u,s["E"]),NOT(bit(before,2)))
    remedial=AND(implication(lost[0],can_remedy),*(NOT(x) for x in lost[1:]))
    rules={"static":eq(before,after),"mobile":"true","persistent":AND(*(NOT(x) for x in lost)),
           "math":AND(NOT(lost[3]),NOT(lost[4])),"remediation":remedial,
           "rate":AND(remedial,le(count(acquired),1)),
           "mixed":AND(remedial,le(count(acquired),1),NOT(lost[3]),NOT(lost[4]))}
    return AND(mask_domain(before,budget),mask_domain(after,budget),implication(event(u,"fault"),rules[family]))


def guards(s,u,mutation=None):
    E,R0,R1,Q,N,D,K,F,U,V,W,C,q,n,e,M,P,L,S,B,H,X=(s[k] for k in FIELDS)
    wall=eq(K,0)
    recovery=AND(context(u,add(E,1)),u["enroll"],NOT(bit(F,2)))
    receipt=bound(u,Q,N,D)
    if mutation=="auth_receipt":
        receipt=OR(receipt,AND(eq(C,2),bound(u,q,n,e)))
    elif mutation=="fields":
        receipt=AND(context(u,D),eq(u["iq"],Q),le(0,u["inonce"]))
    elif mutation=="context":
        receipt=AND(u["cert"],eq(u["iq"],Q),eq(u["inonce"],N))
    elif mutation=="stale":
        receipt=AND(context(u,D),between(u["iq"],0,Q),between(u["inonce"],0,N))
    new_slot=AND(context(u,add(E,1)),between(u["respond"],0,15))
    if mutation=="recovery":
        recovery=AND(context(u,add(E,1)),u["enroll"])
    return {
        "idle":"true",
        "prepare":AND(wall,eq(C,0),context(u,E),eq(u["iq"],add(Q,1)),le(N,u["inonce"])),
        "authorize":AND(eq(C,1),u["intent"],bound(u,q,n,e)),
        "ack":AND(eq(C,2),bound(u,q,n,e),between(u["who"],0,3),
                  "true" if mutation=="durability" else u["durable"]),
        "commit":AND(eq(C,2),"true" if mutation=="acks" else le(3,count([bit(M,i) for i in range(4)]))),
        "restore":receipt,"crash":"true","latch":"true",
        "sync0":AND(eq(K,1),new_slot),"sync1":AND(eq(K,1),new_slot),
        "release":AND(eq(K,1),eq(C,0),recovery,eq(R0,add(E,1)),
                      "true" if mutation=="revocation" else eq(R1,add(E,1)),
                      eq(V,Q),eq(W,N),le(2,governance_floor(s)),
                      lt(0,E) if mutation=="epoch" else "true"),
        "execute":AND(wall,context(u,E),le(R0,E),le(R1,E),OR(u["intent"],AND(*governance_hits(s)))),
        "policy":AND(wall,OR(eq(P,0),eq(P,5)),context(u,E),u["intent"]),
        "txprepare":eq(P,1),"submit":eq(P,2),"confirm":AND(eq(P,3),context(u,E)),
        "reject":eq(P,3),"replace":AND(eq(P,3),wall,context(u,E),u["intent"]),
        "rollback":AND(eq(P,4),context(u,E)),
        "fault":between(u["newF"],0,63),"reveal":"true","tick":between(u["dt"],1,3)
    }


def updates(s,u,mutation=None):
    E,R0,R1,Q,N,D,K,F,U,V,W,C,q,n,e,M,P,L,S,B,H,X=(s[k] for k in FIELDS)
    ack=add(M,*(ite(AND(eq(u["who"],i),NOT(bit(M,i))),2**i,0) for i in range(4)))
    # Avoid nonlinear arithmetic. The asset amount is certified by the lineage invariant,
    # but each dwell still accrues its actual pre-state balance in the transition.
    exposure=add(ite(bit(F,3),L,0),ite(AND(bit(F,3),bit(F,4)),S,0))
    dwell=ite(eq(u["dt"],1),exposure,ite(eq(u["dt"],2),add(exposure,exposure),
                                       add(exposure,exposure,exposure)))
    result={
        "prepare":{"C":1,"q":u["iq"],"n":u["inonce"],"e":u["ie"],"M":0},
        "authorize":{"C":2},"ack":{"M":ack},
        "commit":{"C":0,"Q":q,"N":n,"D":e,"V":q,"W":n,"M":0},
        "restore":{"V":u["iq"],"W":u["inonce"]},
        "crash":{"C":0,"V":0,"W":0,"M":0},"latch":{"K":1},
        "sync0":{"R0":add(E,1)},"sync1":{"R1":add(E,1)},
        "release":{"K":0,"E":sub(E,1) if mutation=="epoch" else add(E,1)},
        "policy":{"P":1},"txprepare":{"P":2},"submit":{"P":3},
        "confirm":{"P":4,"L":100 if mutation=="duplicate" else 0,"S":99,"B":1},
        "reject":{"P":5},"replace":{"P":2},"rollback":{"P":0,"L":100,"S":0,"B":0},
        "fault":{"F":u["newF"]},"reveal":{"U":1},"tick":{"H":add(H,u["dt"]),"X":add(X,dwell)}
    }
    if mutation=="premature":
        result["submit"].update(L=0,S=99,B=1)
    if mutation=="reset_exposure":
        result["release"]["X"]=0
    return result


def transition(s,z,u,mutation=None,only=None):
    g=guards(s,u,mutation)
    changes=updates(s,u,mutation)
    return OR(*(AND(event(u,name),g[name],*(eq(z[k],changes.get(name,{}).get(k,s[k])) for k in FIELDS))
                for name in ([only] if only else EVENTS)))


def unauthorized(s,u,hidden=False):
    modeled=OR(AND(*governance_hits(s)),direct_harm(s))
    return OR(modeled,AND(u["cert"],NOT(u["intent"]))) if hidden else modeled


def condition(case,s,z,u,budget):
    g=governance_hits(s)
    declared=unauthorized(s,u)
    restore_wrong=OR(NOT(eq(z["V"],s["Q"])),NOT(eq(z["W"],s["N"])))
    bad_history=OR(lt(z["Q"],s["Q"]),lt(z["N"],s["N"]),lt(z["E"],s["E"]))
    floor=governance_floor(s)
    return {
        "inv":NOT(invariant(z,budget)),
        "history":bad_history,
        "weak_history":lt(z["N"],s["N"]),
        "commit":AND(event(u,"commit"),lt(count([bit(s["M"],i) for i in range(4)]),3)),
        "restore":AND(event(u,"restore"),restore_wrong),
        "crash":AND(event(u,"crash"),OR(*(NOT(eq(s[k],z[k])) for k in ("K","E","R0","R1","Q","N","D","P","L","S","B","H","X")))),
        "release":AND(event(u,"release"),OR(NOT(eq(z["E"],add(s["E"],1))),lt(z["R0"],z["E"]),
                           lt(z["R1"],z["E"]),lt(floor,2),bit(s["F"],2))),
        "retired":AND(event(u,"execute"),lt(u["ie"],s["E"])),
        "gov":AND(event(u,"execute"),NOT(u["intent"]),lt(0,floor)),
        "dual":AND(lt(0,floor),NOT(direct_harm(s)),declared),
        "exposure":OR(lt(z["X"],s["X"]),lt(z["H"],s["H"])),
        "settlement":OR(AND(NOT(event(u,"confirm")),NOT(eq(s["P"],4)),eq(z["P"],4)),
                         NOT(eq(add(z["L"],z["S"],z["B"]),100))),
        "math_loss":OR(*(AND(bit(s["F"],i),NOT(bit(z["F"],i))) for i in (3,4))),
        "nonvacuity":"true",
        "forward":AND(lt(s["V"],z["V"]),eq(s["Q"],z["V"])),
        "available":AND(eq(z["K"],0),between(u["respond"],0,15),le(3,count([bit(u["respond"],i) for i in range(4)]))),
        "layer1_gap":AND(lt(0,governance_floor(z)),direct_harm(z)),
        "gov_break":AND(NOT(u["intent"]),AND(*g)),
        "exposed_live":AND(eq(z["K"],0),lt(s["X"],z["X"]),direct_harm(z)),
        "omitted":AND(NOT(declared),unauthorized(s,u,hidden=True)),
        "bad_epoch":lt(z["E"],s["E"]),
        "bad_commit":lt(count([bit(s["M"],i) for i in range(4)]),3),
        "bad_durable":AND(NOT(u["durable"]),NOT(eq(z["M"],s["M"]))),
        "bad_restore":restore_wrong,
        "bad_context":OR(NOT(eq(u["iw"],7)),NOT(eq(u["ie"],s["D"]))),
        "bad_release":lt(z["R1"],z["E"]),
        "bad_recovery":bit(s["F"],2),
        "bad_lineage":NOT(lineage(z)),
        "bad_exposure":lt(z["X"],s["X"]),
    }[case]


def wallet_query(o,registry):
    family=o.get("family",registry["default_family"])
    b=o.get("budget",registry["default_budget"])
    case=o["case"]
    if "path" in o:
        path=o["path"]
        n=len(path)
        clauses=[init(symbols(0),b)]
        for t,name in enumerate(path):
            s,z,u=symbols(t),symbols(t+1),inputs(t)
            clauses += [admissibility(s,z,u,family,b), transition(s,z,u,o.get("mutation"),name)]
        if n:
            clauses.append(condition(case,s,z,u,b))
        # Recovery-lifetime counterexamples start clean, then use a fault event.
        if o["id"] in ("C-wallet-safe-layer1","C-unknown-dependency","C-recovered-exposure"):
            clauses.append(eq(symbols(0)["F"],0))
        return declarations(n+1,n),clauses
    s,z,u=symbols(0),symbols(1),inputs(0)
    decl=declarations(2,1)
    if o["method"]=="initialization":
        return decl,[init(z,b),NOT(invariant(z,b))]
    if case=="weak_history":
        return decl,[between(s["C"],0,2),between(s["M"],0,15),le(0,s["N"]),le(0,s["Q"]),
                     le(0,s["W"]),le(s["W"],s["N"]),admissibility(s,z,u,family,b),
                     transition(s,z,u,only="commit"),lt(z["N"],s["N"])]
    if case=="dual":
        return decl,[invariant(s,b),condition(case,s,z,u,b)]
    return decl,[invariant(s,b),admissibility(s,z,u,family,b),transition(s,z,u),condition(case,s,z,u,b)]


def quorum_query(case):
    names=["vote0","vote1","joint_vote","fault0","fault1","reset","epoch0","epoch1","current"]
    d=[f"(declare-const {m} Int)" for m in names]
    a,b,j,f,g,reset,e0,e1,current=names
    old=range(4); new=range(4,8)
    rotated=case in ("disjoint","joint","fenced")
    def quorum(mask,group):
        return AND(le(3,count([bit(mask,i) for i in group])),
                   *(NOT(bit(mask,i)) for i in range(8) if i not in group))
    clauses=[*(between(v,0,255) for v in (a,b,j,f,g,reset)),quorum(a,old),quorum(b,new if rotated else old),
             le(count([bit(f,i) for i in range(8)]),1),le(count([bit(g,i) for i in range(8)]),1),
             eq(e0,0),eq(e1,1 if rotated else 0),eq(current,1 if rotated else 0)]
    if case!="mobile":
        clauses.append(le(count([OR(bit(f,i),bit(g,i)) for i in range(8)]),1))
    if case!="crash":
        clauses.append(eq(reset,0))
    else:
        clauses.append(le(count([bit(reset,i) for i in range(8)]),1))
    if case=="joint":
        clauses.append(quorum(j,old))
    if case=="fenced":
        clauses.extend([eq(e0,current),eq(e1,current)])
    # Non-vacuity is a pair accepting the same logical decision value.
    if case!="feasible":
        for i in range(8):
            lock=NOT(OR(bit(f,i),bit(g,i),bit(reset,i)))
            second=OR(bit(b,i),bit(j,i)) if case=="joint" else bit(b,i)
            clauses.append(NOT(AND(lock,bit(a,i),second)))
    return d,clauses
