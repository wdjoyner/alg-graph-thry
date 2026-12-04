"""Exact arithmetic checks for the corrected notes; Python 3 standard library."""
from math import gcd, isqrt
from itertools import product
from fractions import Fraction

def matrix_action(f, matrix):
    """Pullback f(ux+vy, wx+zy) for an integral unimodular matrix."""
    a, b, c = f
    (u, v), (w, z) = matrix
    if abs(u*z-v*w) != 1:
        raise ValueError("matrix must have determinant +1 or -1")
    return (a*u*u+b*u*w+c*w*w,
            2*a*u*v+b*(u*z+v*w)+2*c*w*z,
            a*v*v+b*v*z+c*z*z)

def disc(f):
    a,b,c=f
    return b*b-4*a*c

def reduced(f):
    a,b,c=f; D=disc(f); s=isqrt(D)
    return 0<b<=s and abs(a)*2>s-b and abs(a)*2<=s+b

def normalize(f):
    a,b,c=f; D=disc(f); A=abs(a); s=isqrt(D)
    top=A if A>s else s
    B=top-(top-b)%(2*A)
    assert (B*B-D)%(4*a)==0
    return a,B,(B*B-D)//(4*a)

def rho(f):
    a,b,c=f
    return normalize((c,-b,a))

def reduce_form(f):
    f=normalize(f)
    seen=set()
    while not reduced(f):
        assert f not in seen, f
        seen.add(f); f=rho(f)
    return f

def forms(D):
    s=isqrt(D)
    for a in range(1,s+1):
        for b in range(1,s+1):
            if (b*b-D)%(4*a): continue
            c=(b*b-D)//(4*a)
            for f in [(a,b,c),(-a,b,-c)]:
                if gcd(*f)==1 and reduced(f): yield f

def cycles(D):
    todo=set(forms(D)); out=[]
    while todo:
        f=min(todo); g=f; orbit=[]
        while g not in orbit:
            orbit.append(g); todo.remove(g); g=rho(g)
        assert g==f
        out.append(orbit)
    return out

def compose(f,g):
    a,b,c=f; d,e,h=g; D=disc(f)
    assert D==disc(g) and gcd(*f)==gcd(*g)==1
    m=gcd(a,d,(b+e)//2); A=a*d//(m*m)
    for B in range(2*abs(A)):
        if ((m*(B-b))%(2*a)==0 and (m*(B-e))%(2*d)==0
            and m*((b+e)*B-b*e-D)%(4*a*d)==0):
            assert (B*B-D)%(4*A)==0
            H=A,B,(B*B-D)//(4*A)
            assert gcd(*H)==1
            return H
    raise AssertionError((f,g))

def cf_step(D,P,Q):
    q=(isqrt(D)+P)//Q
    R=q*Q-P
    assert (D-R*R)%Q==0
    return q,R,(D-R*R)//Q

def cf_cycle(D,P,Q):
    initial=(P,Q); out=[]
    while True:
        q,R,S=cf_step(D,P,Q); out.append((P,Q,q))
        P,Q=R,S
        if (P,Q)==initial:return out
        assert (P,Q) not in [(p,r) for p,r,_ in out]

def class_data(D):
    """Return narrow cycles, their multiplication table, and ordinary class orbits."""
    if D <= 0 or D % 4 != 1 or isqrt(D)**2 == D:
        raise ValueError("require a positive nonsquare discriminant, 1 mod 4")
    C = cycles(D)
    ids = {f: i for i, cy in enumerate(C) for f in cy}
    table = [[ids[reduce_form(compose(x[0], y[0]))] for y in C] for x in C]
    ordinary = []
    remaining = set(range(len(C)))
    while remaining:
        i = min(remaining)
        a, b, c = C[i][0]
        j = ids[(-a, b, -c)]
        orbit = tuple(sorted({i, j}))
        ordinary.append(orbit)
        remaining.difference_update(orbit)
        assert all(ids[(-a, b, -c)] == j for a, b, c in C[i])
        assert all(ids[(-a, b, -c)] == i for a, b, c in C[j])
    return C, table, ordinary

if __name__=='__main__':
    D=1353
    C, table, ordinary = class_data(D)
    assert ordinary == [(0, 1), (2, 3)]
    print("Ordinary class orbits:", ordinary)
    T = ((1, 1), (0, 1))
    assert matrix_action((1,35,-32), T) == (1,37,4)
    assert disc(matrix_action((1,35,-32), T)) == D
    assert matrix_action((1,0,23), ((2,9),(1,5))) == (27,266,656)
    assert matrix_action((1,0,23), ((2,1),(9,5))) == (1867,2074,576)
    assert cf_step(D,0,1) == (36,36,57)
    assert cf_step(D,36,57) == (1,21,16)
    assert cf_step(D,21,16) == (3,27,39)
    print("Matrix actions and square-root continued fraction verified.")
    for i,cy in enumerate(C): print(i,len(cy),cy)
    print('CF:',cf_cycle(D,35,2))
    print('products',compose((1,35,-32),(-32,29,4)),compose((4,35,-8),(-32,29,4)))
    ids={f:i for i,cy in enumerate(C) for f in cy}
    print('class table',table)
    assert sorted(map(len,C))==[12,12,20,20] and len(ids)==64
    assert table==[[1,0,3,2],[0,1,2,3],[3,2,1,0],[2,3,0,1]]
    assert ids[(1,35,-32)]==1 and ids[(-1,35,32)]==0
    assert all(ids[reduce_form(compose(f,g))]==table[ids[f]][ids[g]]
               for f,g in product(ids,repeat=2))
    states=cf_cycle(D,35,2)
    assert len(states)==12 and [q for _,_,q in states]==[35,1,8,4,2,17,1,17,2,4,8,1]
    fs=[]; u,v=Fraction(1),Fraction(0)
    for i,(P,Q,q) in enumerate(states):
        sign=(-1)**i
        fs.append((sign*Q//2,P,sign*(P*P-D)//(2*Q)))
        u,v=(u*P+v*D)/Q,(u+v*P)/Q
    assert all(rho(fs[(i+1)%12])==fs[i] for i in range(12))
    assert (u,v)==(42982433,1168536) and u*u-D*v*v==1
    print('Period, signed transitions, and exact unit verified:',u,v)
    f=(-33,33,2); h=(2,35,-16)
    sharp=lambda f,g:reduce_form(compose(f,g))
    assert sharp(sharp(f,f),h)==h and sharp(f,sharp(f,h))==f
    assert compose((1,5,-5),(1,5,-5))==(1,1,-11)
    assert len(cf_cycle(5,1,2))==1 and len(cycles(5)[0])==2
    assert reduce_form((1,37,4))==(1,35,-32)
    print('Nonassociativity, odd-period example and nonfundamental example verified.')
    for D in range(5,202,4):
        if isqrt(D)**2==D:continue
        cs=cycles(D); ids={f:i for i,cy in enumerate(cs) for f in cy}
        for f,g in product(ids,repeat=2):
            H=reduce_form(compose(f,g))
            assert ids[H]==ids[reduce_form(compose(cs[ids[f]][0],cs[ids[g]][0]))]
    print('All small-discriminant representative-independence checks passed.')
