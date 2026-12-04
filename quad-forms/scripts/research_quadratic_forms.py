"""Exact research checks for the paper (Drafts 5 and 6). Python 3.9+, standard library only."""
from collections import Counter, defaultdict
from math import gcd, isqrt
from fractions import Fraction
from decimal import Decimal, localcontext
from verify_quadratic_forms import cycles, forms, rho, reduced, class_data


def admissible(D):
    return D > 0 and D % 4 == 1 and isqrt(D)**2 != D


def tau(f):
    a, b, c = f
    return -a, b, -c


def reflection(f):
    a, b, c = f
    return c, b, a


def divisor_forms(D):
    """Enumerate reduced primitive forms by factoring (D-b*b)/4."""
    if not admissible(D):
        raise ValueError('positive nonsquare D congruent to 1 mod 4 required')
    for b in range(1, isqrt(D)+1, 2):
        N = (D-b*b)//4
        for d in range(1, isqrt(N)+1):
            if N % d:
                continue
            for a in sorted({d, N//d}):
                f = a, b, -N//a
                if gcd(*f) == 1 and reduced(f):
                    yield f
                    yield tau(f)


def invariants(D):
    C = cycles(D)
    V = {f for cy in C for f in cy}
    ids = {f:i for i, cy in enumerate(C) for f in cy}
    assert set(divisor_forms(D)) == V
    assert all(len(cy) % 2 == 0 for cy in C)
    assert all(tau(rho(f)) == rho(tau(f)) and
               reflection(rho(reflection(rho(f)))) == f and
               tau(reflection(f)) == reflection(tau(f)) for f in V)
    a = sum(reflection(rho(f)) == f for f in V)
    b = sum(tau(reflection(f)) == f for f in V)
    amb = sum(ids[reflection(cy[0])] == i for i, cy in enumerate(C))
    roots = sum(ids[tau(reflection(cy[0]))] == i for i, cy in enumerate(C))
    assert a == 2*amb and b == 2*roots
    sums = [(x,y) for x in range(1,isqrt(D)//2+1)
            for y in range(1,isqrt(D)+1,2)
            if y*y+4*x*x == D and gcd(x,y)==1]
    assert len(sums) == roots
    neg = all(ids[tau(cy[0])] == i for i,cy in enumerate(C))
    assert neg or all(ids[tau(cy[0])] != i for i,cy in enumerate(C))
    return tuple(sorted(map(len,C))), a, b, neg


def group_profile(D):
    """Counts of elements of each order, determining a finite abelian group."""
    C, table, _ = class_data(D)
    identity = next(i for i,row in enumerate(table) if row == list(range(len(C))))
    U = next(i for i,cy in enumerate(C) if tau(C[identity][0]) in cy)
    orders = Counter()
    for i in range(len(C)):
        x,n = i,1
        while x != identity:
            x = table[x][i]
            n += 1
            assert n <= len(C)
        orders[n] += 1
    assert all(table[i][j] == table[j][i] for i in range(len(C)) for j in range(len(C)))
    assert all(table[table[i][j]][k] == table[i][table[j][k]]
               for i in range(len(C)) for j in range(len(C)) for k in range(len(C)))
    _,a,b,neg = invariants(D)
    assert a == 2*orders[1]+2*orders[2]
    assert b == 2*sum(table[i][i] == U for i in range(len(C)))
    assert neg == (U == identity)
    return tuple(sorted(orders.items()))


def cycle_unit(D, cy):
    """Exact product of the positive complete quotients on a signed cycle."""
    u, v = Fraction(1), Fraction(0)
    for a,b,c in cy:
        Q = 2*abs(a)
        u,v = (u*b+v*D)/Q,(u+v*b)/Q
    assert u*u-D*v*v == 1
    return u,v


def weighted_statistics(D, cy, precision=40):
    """Approximate moments and entropy (Decimal; not interval-certified)."""
    with localcontext() as ctx:
        ctx.prec = precision
        s = Decimal(D).sqrt()
        w = [((s+b)/(2*abs(a))).ln() for a,b,c in cy]
        L = sum(w)
        probs = [x/L for x in w]
        return L, sum(x*x for x in w), -sum(p*p.ln() for p in probs)


def prime_factors(n):
    """Distinct prime factors and squarefreeness, by trial division."""
    ps, squarefree, p = [], True, 2
    while p*p <= n:
        if n % p == 0:
            ps.append(p)
            n //= p
            if n % p == 0:
                squarefree = False
                while n % p == 0:
                    n //= p
        p += 1
    if n > 1:
        ps.append(n)
    return ps, squarefree


def order_and_2rank_can_fail(h):
    """True when two nonisomorphic abelian groups of order h have the same 2-rank:
    exactly when the odd part of h is not squarefree or the 2-part of h is at least 16."""
    two = 1
    while h % 2 == 0:
        h //= 2
        two *= 2
    _, squarefree = prime_factors(h) if h > 1 else ([], True)
    return two >= 16 or not squarefree


def genus_check(D):
    """For fundamental D = 1 mod 4 with t prime factors: n_2 = 2^(t-1), and
    n_U = 2^(t-1) if every prime factor is 1 mod 4, otherwise 0 (Remark on genus theory).
    Returns False for nonfundamental D (nothing to check)."""
    ps, squarefree = prime_factors(D)
    if not squarefree:
        return False
    _, a, b, _ = invariants(D)
    t = len(ps)
    assert a == 2*2**(t-1), (D, a)
    assert b == (2*2**(t-1) if all(p % 4 == 1 for p in ps) else 0), (D, b)
    return True


def principal_cycle(D):
    b = isqrt(D)
    b -= 1-b%2
    f = 1,b,(b*b-D)//4
    return next(cy for cy in cycles(D) if f in cy)


def main(limit=5000):
    for D in (5,165,221,1353):
        print(D, invariants(D), group_profile(D))
    for D in (17,153):
        cy = principal_cycle(D)
        print('Principal cycle and unit:', D, len(cy), *cycle_unit(D,cy))
    assert len(principal_cycle(17)) == 6 and len(principal_cycle(153)) == 8
    assert cycle_unit(17,principal_cycle(17)) == (33,8)
    assert cycle_unit(153,principal_cycle(153)) == (2177,176)
    assert (33*33+17*8*8,2*33*8) == (2177,3*176)
    for D in (5,17,153,165,221,1353):
        expected = cycle_unit(D,principal_cycle(D))
        for cy in cycles(D):
            assert cycle_unit(D,cy) == expected
    print('All signed cycles in the six examples have the same exact unit within each D.')
    for cy in cycles(1353):
        L, M2, H = weighted_statistics(1353,cy)
        L2, M22, H2 = weighted_statistics(1353,cy,60)
        assert abs(H-H2) < Decimal('1e-35')
        print('Weighted statistics (approx.):',cy[0],len(cy),
              f'{L:.10f}',f'{M2:.10f}',f'{H:.10f}')
    assert invariants(165)[0] == invariants(221)[0]
    assert group_profile(165) != group_profile(221)
    groups = defaultdict(list)
    n = 0
    for D in range(5,limit+1,4):
        if not admissible(D):
            continue
        key = invariants(D)
        groups[key].append(D)
        n += 1
    print('Exact enumeration and trace checks:', n, 'discriminants through',limit)
    nfund = sum(genus_check(D) for D in range(5, limit+1, 4) if admissible(D))
    print('Genus-theory formulas for n_2 and n_U checked for', nfund, 'fundamental discriminants')
    hplus = Counter(len(key[0]) for key, ds in groups.items() for D in ds)
    print('Narrow class numbers h+ >= 8 (h+: count):',
          sorted((h, c) for h, c in hplus.items() if h >= 8))
    repeated = sorted((len(key[0]), ds) for key, ds in groups.items()
                      if len(ds) > 1 and len(key[0]) >= 8)
    print('Buckets with h+ >= 8 and more than one discriminant:', len(repeated))
    for h, ds in repeated:
        print('  h+ =', h, ds)
    assert [h for h in range(1, 19) if order_and_2rank_can_fail(h)] == [9, 16, 18]
    print('Testable buckets (order and 2-rank do not determine the group; first such orders 9, 16, 18):',
          sum(1 for h, ds in repeated if order_and_2rank_can_fail(h)))
    collisions = 0
    for key, ds in groups.items():
        if len(ds)<2 or len(key[0])<8:
            continue
        profiles = defaultdict(list)
        for D in ds:
            profiles[group_profile(D)].append(D)
        if len(profiles)>1:
            print('Enriched character collision:', key, dict(profiles))
            collisions += 1
    print('Enriched character collision buckets (class number >= 8):',collisions)


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--limit', type=int, default=5000)
    main(p.parse_args().limit)
