"""Check: for fundamental D = 1 mod 4, the number of primitive b^2+4a^2 = D (a,b>0)
equals 2^(t-1) if every prime factor of D is 1 mod 4, else 0 (t = number of prime factors)."""
from math import gcd, isqrt
import cypari2
pari = cypari2.Pari()
bad = 0; n = 0
for D in range(5, 20001, 4):
    if isqrt(D)**2 == D or not int(pari(f"isfundamental({D})")): continue
    ps = [int(p) for p in pari(f"factor({D})[,1]")]
    pairs = sum(1 for a in range(1, isqrt(D)//2+1) for b in [isqrt(D-4*a*a)]
                if b > 0 and b*b+4*a*a == D and gcd(a, b) == 1)
    exp = 2**(len(ps)-1) if all(p % 4 == 1 for p in ps) else 0
    n += 1; bad += (pairs != exp)
print("fundamental D checked:", n, "mismatches:", bad)
