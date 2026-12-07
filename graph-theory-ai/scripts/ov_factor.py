"""Search over F_2 for R_k = U V, where R_k[x,y]=1 iff x&y==0,
rows of U have <=a ones and columns of V have <=b ones.
Usage: ov_factor.py k a b seconds. SAT model with at most m labels,
m = min(a,b)*2^k suffices (a label absent from U or from V is useless)."""
import sys, itertools, threading
from pysat.solvers import Cadical153, Glucose4
from pysat.card import CardEnc, EncType
k,a,b,T=map(int,sys.argv[1:5]); N=2**k; m=min(a,b)*N
if len(sys.argv)>5: m=int(sys.argv[5])
cnt=itertools.count(1); new=lambda: next(cnt)
U=[[new() for _ in range(m)] for _ in range(N)]
V=[[new() for _ in range(m)] for _ in range(N)]
cl=[]; top=2*N*m
def atmost(l,r):
    global top
    c=CardEnc.atmost(l,r,top_id=top,encoding=EncType.seqcounter); top=max(top,c.nv); cl.extend(c.clauses)
for r in U: atmost(r,a)
for r in V: atmost(r,b)
for x in range(N):
    for y in range(N):
        prev=None
        for i in range(m):
            top+=1; p=top; u,v=U[x][i],V[y][i]
            cl+= [[-p,u],[-p,v],[p,-u,-v]]
            if prev is None: prev=p
            else:
                top+=1; s=top
                cl+=[[-s,prev,p],[-s,-prev,-p],[s,-prev,p],[s,prev,-p]]; prev=s
        cl.append([prev] if x&y==0 else [-prev])
# symmetry breaking: row 0 of U uses the first labels; new labels appear in order
for i in range(a,m): cl.append([-U[0][i]])
for x in range(1,N):
    for i in range(a*x+a,m): cl.append([-U[x][i]])
s=Glucose4(bootstrap_with=cl); t=threading.Timer(T,s.interrupt); t.start()
r=s.solve_limited(expect_interrupt=True); t.cancel()
print(f"k={k} a={a} b={b} labels<={m}:",{True:'EXISTS',False:'IMPOSSIBLE over F_2',None:'undecided'}[r],f"| base (ab)^(1/2k) = {(a*b)**(1/(2*k)):.4f}")
if r:
    M=set(v for v in s.get_model() if v>0)
    Um=[[i for i in range(m) if U[x][i] in M] for x in range(N)]; Vm=[[i for i in range(m) if V[y][i] in M] for y in range(N)]
    assert all((len(set(Um[x])&set(Vm[y]))%2==1)==(x&y==0) for x in range(N) for y in range(N)); print(Um,Vm)
