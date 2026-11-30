# 1-WL with one or two individualized vertices on rook vs Shrikhande
import networkx as nx, itertools
from collections import Counter
def cay(Om):
    G=nx.Graph()
    for a in range(4):
        for b in range(4):
            for d in Om: G.add_edge((a,b),((a+d[0])%4,(b+d[1])%4))
    return G
S=cay([(1,0),(3,0),(0,1),(0,3),(1,1),(3,3)]); R=cay([(1,0),(3,0),(2,0),(0,1),(0,3),(0,2)])
def wl(G,marks):
    col={v:(marks.index(v) if v in marks else -1) for v in G}
    for _ in range(len(G)):
        new={v:(col[v],tuple(sorted(Counter(col[w] for w in G[v]).items()))) for v in G}
        if len(set(new.values()))==len(set(col.values())): col=new; break
        col=new
    return Counter(col.values())
def multiset(G,k,adj_only=False):
    out=Counter()
    for t in itertools.permutations(G,k):
        if adj_only and not G.has_edge(*t): continue
        out[tuple(sorted(wl(G,list(t)).items()))]+=1
    return out
print("1 marked vertex: same multiset?", multiset(R,1)==multiset(S,1))
print("2 marked adjacent vertices: same multiset?", multiset(R,2,True)==multiset(S,2,True))
