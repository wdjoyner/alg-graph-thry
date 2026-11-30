# Independent checks of the computational claims in graph-theory-ai.tex (Draft 2)
import itertools, networkx as nx, sympy as sp
from networkx.algorithms.isomorphism import GraphMatcher
Z4=range(4)
def cay(Om):
    G=nx.Graph(); V=[(a,b) for a in Z4 for b in Z4]; G.add_nodes_from(V)
    for x in V:
        for d in Om: G.add_edge(x,((x[0]+d[0])%4,(x[1]+d[1])%4))
    return G
OmR=[(1,0),(3,0),(2,0),(0,1),(0,3),(0,2)]
OmS=[(1,0),(3,0),(0,1),(0,3),(1,1),(3,3)]
R,S=cay(OmR),cay(OmS)
for name,G in [("rook",R),("shrikhande",S)]:
    n=G.number_of_nodes(); degs={d for _,d in G.degree()}
    lam={len(set(G[u])&set(G[v])) for u,v in G.edges()}
    mu={len(set(G[u])&set(G[v])) for u,v in itertools.combinations(G,2) if not G.has_edge(u,v)}
    print(name,"n",n,"k",degs,"lambda",lam,"mu",mu,"edges",G.number_of_edges(),"triangles",sum(nx.triangles(G).values())//3)
    cl=[c for c in nx.find_cliques(G)]; print("  max clique",max(map(len,cl)),"#K4",sum(1 for c in cl if len(c)==4))
    print("  nbhd of 0 iso to", "C6" if nx.is_isomorphic(G.subgraph(G[(0,0)]),nx.cycle_graph(6)) else "2K3" if nx.is_isomorphic(G.subgraph(G[(0,0)]),nx.disjoint_union(nx.complete_graph(3),nx.complete_graph(3))) else "other")
    A=sp.Matrix(nx.to_numpy_array(G,nodelist=sorted(G)).astype(int))
    I=sp.eye(n); J=sp.ones(n)
    print("  A^2==4I+2J",A*A==4*I+2*J, " charpoly factors",sp.factor(A.charpoly().as_expr()))
    L=6*I-A; Lp=sp.Rational(3,16)*I+sp.Rational(1,32)*A-sp.Rational(3,128)*J
    print("  L L+ = I-J/16",L*Lp==I-J/16, " Lp*1=0", Lp*sp.ones(n,1)==sp.zeros(n,1), " pinv match", Lp==L.pinv() if False else "skipped")
    V=sorted(G); idx={v:i for i,v in enumerate(V)}
    Reff={}
    for u,v in itertools.combinations(V,2):
        e=sp.zeros(n,1); e[idx[u]]=1; e[idx[v]]=-1
        r=(e.T*Lp*e)[0]; Reff.setdefault((G.has_edge(u,v),r),0); Reff[(G.has_edge(u,v),r)]+=1
    print("  Reff",Reff," Foster sum", sum(c*r for (adj,r),c in Reff.items() if adj))
    # heat kernel projections
    P0=J/16; Pp=(I-P0+(A-6*P0)/2)/2; Pm=(I-P0-(A-6*P0)/2)/2
    print("  projections idempotent",Pp*Pp==Pp,Pm*Pm==Pm," A Pp=2Pp",A*Pp==2*Pp," A Pm=-2Pm",A*Pm==-2*Pm, " sum=I",P0+Pp+Pm==I)
    # automorphism group and orbitals
    auts=list(GraphMatcher(G,G).isomorphisms_iter()); print("  |Aut|",len(auts))
    orb=set()
    for u in V:
        for v in V:
            orb.add(frozenset((a[u],a[v]) for a in auts))
    print("  number of orbitals (rank)",len(orb), " orbital sizes",sorted(len(o) for o in orb))
# Shrikhande difference table
from collections import Counter
c=Counter(((s[0]-t[0])%4,(s[1]-t[1])%4) for s in OmS for t in OmS if s!=t)
print("diff table"); [print(a,[c[(a,b)] for b in Z4]) for a in Z4]
# common neighbors of 0 and (2,0),(2,2),(0,2),(1,2): adjacent?
for d in [(2,0),(0,2),(2,2),(1,2),(2,1),(1,3),(3,1),(3,2),(2,3)]:
    cn=sorted(set(S[(0,0)])&set(S[d])); print(" S common nbrs of 0,",d,cn,"adjacent" if S.has_edge(*cn) else "nonadjacent")
# K4 homomorphism counts
def homK4(G): return sum(1 for q in itertools.permutations(G,4) if all(G.has_edge(a,b) for a,b in itertools.combinations(q,2)))
print("hom(K4,R)",homK4(R),"hom(K4,S)",homK4(S))
# prism vs K33
P=nx.circular_ladder_graph(3); K=nx.complete_bipartite_graph(3,3)
print("prism tri",sum(nx.triangles(P).values())//3,"K33 tri",sum(nx.triangles(K).values())//3)
# 1-WL stable colourings agree
print("WL hash equal prism/K33", nx.weisfeiler_lehman_graph_hash(P)==nx.weisfeiler_lehman_graph_hash(K))
print("WL hash equal R/S", nx.weisfeiler_lehman_graph_hash(R)==nx.weisfeiler_lehman_graph_hash(S))
