# Check L_G phi^* = M phi^* L_H, its transpose (sum pooling), and the equitable-fiber remark,
# by brute force over vertex maps from small graphs G to small targets H.
import itertools, networkx as nx, numpy as np
def harmonic(G,H,f):
    # f: vertex map; edges uv with f(u)=f(v) are vertical; others must be edges of H.
    m={}
    for v in G:
        cnt={}
        for w in G[v]:
            if f[w]==f[v]: continue
            if not H.has_edge(f[v],f[w]): return None
            cnt[f[w]]=cnt.get(f[w],0)+1
        vals={cnt.get(y,0) for y in H[f[v]]}
        if len(vals)!=1: return None
        m[v]=vals.pop()
    return m
def lap(G,nodes): A=nx.to_numpy_array(G,nodelist=nodes); return np.diag(A.sum(1))-A, A
tests=nonharm=0; eqbad=0; gcnfail=0; pullfail=0; pushfail=0
targets=[nx.path_graph(2),nx.path_graph(3),nx.complete_graph(3),nx.cycle_graph(4)]
sources=[nx.cycle_graph(6),nx.circular_ladder_graph(3),nx.complete_bipartite_graph(3,3),nx.star_graph(3),nx.path_graph(5),nx.cubical_graph(),nx.petersen_graph()]
for G in sources:
  VG=sorted(G)
  for H in targets:
    VH=sorted(H)
    for img in itertools.product(VH,repeat=len(VG)):
      f=dict(zip(VG,img))
      if len(set(img))<2: continue
      m=harmonic(G,H,f)
      if m is None: continue
      tests+=1
      LG,AG=lap(G,VG); LH,AH=lap(H,VH)
      Phi=np.zeros((len(VG),len(VH)))
      for i,v in enumerate(VG): Phi[i,VH.index(f[v])]=1
      M=np.diag([m[v] for v in VG])
      if not np.allclose(LG@Phi, M@Phi@LH): pullfail+=1
      if not np.allclose(Phi.T@LG, LH@Phi.T@M): pushfail+=1
      # GCN-normalized operator intertwining check (only meaningful as a counterexample count)
      def gcn(A): Ah=A+np.eye(len(A)); d=Ah.sum(1); return np.diag(d**-.5)@Ah@np.diag(d**-.5)
      if not np.allclose(gcn(AG)@Phi, Phi@gcn(AH)): gcnfail+=1
      # equitable-fiber remark: fiber partition equitable iff m and vertical degree constant on fibers
      vert={v:sum(1 for w in G[v] if f[w]==f[v]) for v in VG}
      B=AG@Phi; equit=all(np.allclose(B[[VG.index(v) for v in VG if f[v]==y]],B[[VG.index(v) for v in VG if f[v]==y]][0]) for y in set(img))
      pred=all(len({(m[v],vert[v]) for v in VG if f[v]==y})==1 for y in set(img))
      if equit!=pred: eqbad+=1
print("harmonic maps tested",tests,"pullback identity failures",pullfail,"sum-pooling identity failures",pushfail,
      "GCN-normalized non-intertwining cases",gcnfail,"equitable-fiber criterion mismatches",eqbad)

# Example suggested in the report: Shrikhande -> C4 via (a,b) -> a, and rook -> K4 via (a,b) -> a

def cay(Om):
    G=nx.Graph()
    for a in range(4):
        for b in range(4):
            for d in Om: G.add_edge((a,b),((a+d[0])%4,(b+d[1])%4))
    return G
S=cay([(1,0),(3,0),(0,1),(0,3),(1,1),(3,3)]); R=cay([(1,0),(3,0),(2,0),(0,1),(0,3),(0,2)])
for name,G,H in [("Shrikhande->C4",S,nx.cycle_graph(4)),("rook->K4",R,nx.complete_graph(4))]:
    f={v:v[0] for v in G}; m=harmonic(G,H,f)
    vert={v:sum(1 for w in G[v] if f[w]==f[v]) for v in G}
    print(name,"harmonic" if m else "not harmonic", "m values",set(m.values()) if m else None,"vertical degrees",set(vert.values()))
    VG=sorted(G); VH=sorted(H); LG,_=lap(G,VG); LH,_=lap(H,VH)
    Phi=np.zeros((16,4)); [Phi.__setitem__((i,VH.index(f[v])),1) for i,v in enumerate(VG)]
    c=set(m.values()).pop()
    print("   L_G Phi == c Phi L_H:",np.allclose(LG@Phi,c*Phi@LH))

# Example 4.6: GCN-normalized operators do not intertwine for Shrikhande -> C4
G,H=S,nx.cycle_graph(4); VG=sorted(G); VH=sorted(H)
f={v:v[0] for v in G}
Phi=np.zeros((16,4)); [Phi.__setitem__((i,VH.index(f[v])),1) for i,v in enumerate(VG)]
AG=nx.to_numpy_array(G,nodelist=VG); AH=nx.to_numpy_array(H,nodelist=VH)
gG=(AG+np.eye(16))/7; gH=(AH+np.eye(4))/3
e=np.zeros(4); e[0]=1
print("Example 4.6: (hatA_S phi* e_0)(v), (phi* hatA_C4 e_0)(v) for v over 0:", (gG@Phi@e)[VG.index((0,0))], (Phi@gH@e)[VG.index((0,0))], "(expect 3/7=%.6f, 1/3=%.6f)"%(3/7,1/3))
