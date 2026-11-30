"""Enumerate all harmonic morphisms from the rook graph K4 x K4 and from the
Shrikhande graph onto the 4-cycle C4, by backtracking over vertex maps.

A vertex map f: V(G) -> Z/4 (C4 has edges i ~ i+1) extends to a graph morphism
when no edge of G joins vertices whose images are opposite (differ by 2); edges
with f(u) = f(v) are vertical. It is harmonic (Baker-Norine, Urakawa) when for
every vertex v the numbers of neighbors w with f(w) = f(v)+1 and with
f(w) = f(v)-1 are equal; that common number is m(v).  We count nonconstant maps
(surjectivity onto C4 is also reported).  Exact; standard library only.
"""
import itertools
def cay(Om):
    V=[(a,b) for a in range(4) for b in range(4)]
    adj={v:set() for v in V}
    for v in V:
        for d in Om:
            w=((v[0]+d[0])%4,(v[1]+d[1])%4); adj[v].add(w); adj[w].add(v)
    return V,adj
GRAPHS={"rook":[(1,0),(3,0),(2,0),(0,1),(0,3),(0,2)],
        "shrikhande":[(1,0),(3,0),(0,1),(0,3),(1,1),(3,3)]}
def search(V,adj):
    order=[]; seen=set(); 
    # BFS order so constraints bite early
    q=[V[0]]
    while q:
        v=q.pop(0)
        if v in seen: continue
        seen.add(v); order.append(v); q+= sorted(adj[v]-seen)
    f={}; sols=[]
    def ok_partial(v):
        for w in adj[v]:
            if w in f and (f[w]-f[v])%4==2: return False
        # harmonic check for vertices whose whole neighborhood is assigned
        for u in [v]+list(adj[v]):
            if u in f and all(w in f for w in adj[u]):
                up=sum(1 for w in adj[u] if (f[w]-f[u])%4==1)
                dn=sum(1 for w in adj[u] if (f[w]-f[u])%4==3)
                if up!=dn: return False
        return True
    def bt(i):
        if i==len(order):
            sols.append(dict(f)); return
        v=order[i]
        for c in ([0] if i==0 else range(4)):   # translate so that f(first vertex)=0
            f[v]=c
            if ok_partial(v): bt(i+1)
            del f[v]
    bt(0); return sols
for name,Om in GRAPHS.items():
    V,adj=cay(Om); sols=search(V,adj)
    noncon=[s for s in sols if len(set(s.values()))>1]
    surj=[s for s in noncon if len(set(s.values()))==4]
    ms=set()
    for s in noncon:
        ms.add(tuple(sorted(set(sum(1 for w in adj[v] if (s[w]-s[v])%4==1) for v in V))))
    print(f"{name}: maps with f(v0)=0: {len(sols)}, nonconstant: {len(noncon)}, onto C4: {len(surj)}, multiplicity sets: {sorted(ms)}")
