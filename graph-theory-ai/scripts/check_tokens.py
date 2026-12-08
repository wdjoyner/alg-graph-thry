#!/usr/bin/env python3
"""Checks for the sections "Tokens and their cost" of the three papers

    long-context-ai.tex                  (Section 2.5)
    number-theory-long-context-ai.tex    (Section 2.3)
    subset-robust-rotary-schedules.tex   (Section 2.4)

Every number quoted in those sections is recomputed here.  The script uses
only the Python standard library.  Run:  python3 check_tokens.py
"""
from fractions import Fraction
from math import comb, log, log2

checks = 0


def check(condition, message):
    global checks
    assert condition, message
    checks += 1
    print("ok  ", message)


# ---------------------------------------------------------------------------
# 1. The toy token system on the alphabet {a, b, n}
# ---------------------------------------------------------------------------
VOCAB = ["a", "b", "n", "an", "ana"]


def factorizations(x, vocab=VOCAB):
    """All ways to write x as a concatenation of token strings."""
    if x == "":
        return [[]]
    out = []
    for v in vocab:
        if x.startswith(v):
            out += [[v] + rest for rest in factorizations(x[len(v):], vocab)]
    return out


def greedy(x, vocab=VOCAB):
    """Longest-match tokenizer, reading from the left."""
    out = []
    while x:
        v = max((v for v in vocab if x.startswith(v)), key=len)
        out.append(v)
        x = x[len(v):]
    return out


def factor_graph(x, vocab=VOCAB):
    """Edges (i, j, token) of the factorization graph of x."""
    return [(i, i + len(v), v) for i in range(len(x)) for v in vocab
            if x.startswith(v, i)]


def shortest(x, vocab=VOCAB):
    """Least number of tokens, by one pass over the acyclic graph."""
    L = len(x)
    dist = [0] + [None] * L
    for j in range(1, L + 1):
        best = [dist[i] + 1 for (i, jj, v) in factor_graph(x, vocab)
                if jj == j and dist[i] is not None]
        dist[j] = min(best) if best else None
    return dist[L]


def paths(x, vocab=VOCAB):
    """Number of directed paths from 0 to len(x) in the factorization graph."""
    L = len(x)
    count = [1] + [0] * L
    for j in range(1, L + 1):
        count[j] = sum(count[i] for (i, jj, v) in factor_graph(x, vocab) if jj == j)
    return count[L]


F = factorizations("banana")
check(len(F) == 7, "banana has 7 factorizations")
check(paths("banana") == 7, "the factorization graph of banana has 7 paths from 0 to 6")
check(len(factor_graph("banana")) == 10, "the factorization graph of banana has 10 edges")
check(min(len(f) for f in F) == 3 and shortest("banana") == 3,
      "the shortest factorization of banana has 3 tokens")
check(["b", "an", "ana"] in F and sum(len(f) == 3 for f in F) == 1,
      "the unique shortest factorization is b.an.ana")
check(max(len(f) for f in F) == 6, "the longest factorization of banana has 6 tokens")
check(greedy("banana") == ["b", "ana", "n", "a"], "greedy tokenizer: banana -> b.ana.n.a (4 tokens)")
check(greedy("ban") == ["b", "an"] and greedy("ana") == ["ana"],
      "greedy tokenizer: ban -> b.an and ana -> ana")
check(len(greedy("ban")) + len(greedy("ana")) == 3 < len(greedy("banana")),
      "greedy token length is not subadditive: 2 + 1 < 4")
# positions and lags depend on the tokenizer (number-theory paper)
check(len(list("banana")) - 1 == 5 and len(greedy("banana")) - 1 == 3,
      "lag from first to last token of banana: 5 with letters, 3 with the greedy tokenizer")

# ---------------------------------------------------------------------------
# 2. One request: price and work
# ---------------------------------------------------------------------------
P_IN = Fraction(3, 10**6)     # illustrative rate, dollars per input token
P_OUT = Fraction(15, 10**6)   # illustrative rate, dollars per output token


def price(n_in, n_out, p_in=P_IN, p_out=P_OUT):
    return p_in * n_in + p_out * n_out


def pairs(n):
    """Query-key pairs of dense causal attention on n tokens, one head and layer."""
    return n * (n + 1) // 2


check(price(10**5, 10**3) == Fraction(315, 1000), "one request, 100000 in and 1000 out: $0.315")
check(abs(pairs(101000) - 5.1e9) < 0.01e9, "work of that request: about 5.1e9 pairs")
check(price(2 * 10**5, 10**3) - price(10**5, 10**3) == Fraction(3, 10),
      "doubling the input adds $0.30 to the price")
check(abs(pairs(201000) / pairs(101000) - 3.96) < 0.01, "and multiplies the work by about 3.96")
# sum of prefill and decoding pairs equals pairs(n_in + n_out)
n_in, n_out = 37, 11
check(pairs(n_in) + sum(n_in + j for j in range(1, n_out + 1)) == pairs(n_in + n_out),
      "prefill pairs plus decoding pairs equal n(n+1)/2 with n = n_in + n_out")

# ---------------------------------------------------------------------------
# 3. A conversation of k turns
# ---------------------------------------------------------------------------


def conversation_input(us, gs):
    """Total input tokens when every request resends the whole history."""
    total, history = 0, 0
    for u, g in zip(us, gs):
        total += history + u
        history += u + g
    return total


def conversation_formula(us, gs):
    k = len(us)
    return (sum((k - i) * us[i] for i in range(k))            # (k - i + 1) u_i, i from 1
            + sum((k - i - 1) * gs[i] for i in range(k)))     # (k - i) g_i, i from 1


us, gs = [5, 17, 3, 40, 8], [9, 2, 31, 6, 12]
check(conversation_input(us, gs) == conversation_formula(us, gs),
      "conversation formula agrees with direct simulation (unequal turns)")
for k, expected_in, expected_cost in [(20, 97000, Fraction(411, 1000)),
                                      (40, 394000, Fraction(1422, 1000))]:
    u, g = 100, 400
    total_in = conversation_input([u] * k, [g] * k)
    check(total_in == k * u + (u + g) * k * (k - 1) // 2 == expected_in,
          f"k = {k}: {expected_in} input tokens")
    cost = P_IN * total_in + P_OUT * k * g
    check(cost == expected_cost, f"k = {k}: cost ${float(expected_cost):.3f}")
check(abs(1.422 / 0.411 - 3.46) < 0.005, "doubling the conversation multiplies the cost by 3.46")
check(40 * 500 == 20000, "the 40-turn conversation contains 20000 tokens of text")
# cached prefix billed at one tenth of the input rate
k, u, g, gamma = 40, 100, 400, Fraction(1, 10)
cached = P_IN * (k * u + gamma * (u + g) * k * (k - 1) // 2) + P_OUT * k * g
check(cached == Fraction(369, 1000), "with a cached prefix at one tenth of the rate: $0.369")

# ---------------------------------------------------------------------------
# 4. Economies
# ---------------------------------------------------------------------------


def H2(p):
    return 0.0 if p in (0, 1) else -p * log2(p) - (1 - p) * log2(1 - p)


V_SIZE = 2**16
N_BITS = 16000
check(N_BITS / log2(V_SIZE) == 1000, "16000 random bits need 1000 tokens when |V| = 65536")
check(abs(N_BITS * (1 - H2(0.05)) / log2(V_SIZE) - 713.6) < 0.1,
      "with five percent error the bound is about 714 tokens")
check(P_IN * (N_BITS - 1000) == Fraction(45, 1000), "saving 15000 input tokens saves 4.5 cents a request")
check(abs(log2(10**5) - 16.6) < 0.05, "a token of a vocabulary of 100000 names at most 16.6 bits")
check(abs(4 / log2(10**5) - 0.24) < 0.01,
      "four bits per token is about a quarter of 16.6 bits")
# the agent of the effective-context example at n = 1000
check(Fraction(1, 2) * (1 - Fraction(100, 1000)) == Fraction(45, 100),
      "100 bits of memory, history of 1000 bits: expected loss 0.45")
check(Fraction(1, 2) * (1 - Fraction(100, 200)) == Fraction(1, 4),
      "the same agent at n = 200: expected loss 1/4")

# ---------------------------------------------------------------------------
# 5. Horizons in tokens, text, price and work (number-theory and subset papers)
# ---------------------------------------------------------------------------
print()
print("horizon N   characters   words      price of one read   pairs per head and layer")
rows = {}
for N in (128000, 10**6, 10**9):
    chars, words = 4 * N, 3 * N // 4
    rows[N] = (chars, words, P_IN * N, pairs(N))
    print(f"{N:>10}   {chars:.2e}    {words:.2e}   ${float(P_IN * N):>10.2f}        {pairs(N):.2e}")
check(rows[128000][:2] == (512000, 96000), "128000 tokens: about 512000 characters, 96000 words")
check(rows[128000][2] == Fraction(384, 1000), "128000 tokens: $0.38 for one read")
check(rows[10**6][2] == 3 and rows[10**9][2] == 3000, "one million tokens: $3; one billion: $3000")
check(abs(rows[128000][3] - 8.2e9) < 0.05e9, "128000 tokens: 8.2e9 pairs")
check(abs(rows[10**6][3] - 5.0e11) < 0.01e11, "one million tokens: 5.0e11 pairs")
check(abs(rows[10**9][3] - 5.0e17) < 0.01e17, "one billion tokens: 5.0e17 pairs")
check(round(40000 / 0.75) == 53333, "a lemma 40000 words back is about 53000 tokens back")
check(abs(1000 ** 0.25 - 5.62) < 0.01, "a thousandfold horizon needs 5.6 times the resolution on four channels")
check(abs(1000 ** 0.5 - 31.6) < 0.1 and abs(1000 ** (1 / 8) - 2.37) < 0.01,
      "and 32 times on two channels, 2.4 times on eight")


def delta(r, N, M=64):
    return (N * comb(M, r)) ** (-1 / r) / 32


check(abs(delta(4, 10**6) - 3.5e-5) < 0.05e-5 and abs(delta(4, 10**9) - 6.2e-6) < 0.05e-6,
      "certified resolution of four channels: 3.5e-5 at a million lags, 6.2e-6 at a billion")
check(abs(delta(4, 10**6) / delta(4, 10**9) - 5.62) < 0.01, "their ratio is 5.6")
check(abs(1 / delta(4, 10**6) - 29000) < 500 and abs(1 / delta(4, 10**9) - 160000) < 3000,
      "in tick marks: about 29000 and about 160000")
check(abs(log(9 * (10**6 - 1)) - 16.01) < 0.005 and abs(log(9 * (10**9 - 1)) - 22.92) < 0.005,
      "logit gaps for probability 0.9: 16.01 at a million tokens, 22.92 at a billion")

# ---------------------------------------------------------------------------
# 6. Remaining numbers of long-context-ai.tex, Section 2.5 and glossary
# ---------------------------------------------------------------------------
dist = [0] + [None] * 6
for j in range(1, 7):
    dist[j] = min(dist[i] + 1 for i in range(j) if "banana"[i:j] in VOCAB)
check(dist == [0, 1, 2, 2, 2, 3, 3], "distances in the factorization graph of banana: 0,1,2,2,2,3,3")
check(max(len(v) for v in VOCAB) * len("banana") == 18, "at most 3 * 6 = 18 substrings are examined")
cache_bytes = 80 * 8 * 128 * 2 * 2
check(abs(cache_bytes - 3.3e5) < 0.05e5 and abs(8 * cache_bytes - 2.6e6) < 0.05e6,
      "KV cache: 3.3e5 bytes, or 2.6e6 bits, for each token")
check(abs(8 * cache_bytes / log2(10**5) - 1.6e5) < 0.05e5,
      "the cache is about 1.6e5 times larger than the 16.6 bits a token names")
text = "aaabdaaabac"
pair_counts = {}
for i in range(len(text) - 1):
    pair_counts[text[i:i + 2]] = pair_counts.get(text[i:i + 2], 0) + 1
check(max(pair_counts, key=pair_counts.get) == "aa", "in aaabdaaabac the most frequent adjacent pair is aa")
check(sorted({len(f) for f in F}) == [3, 4, 5, 6], "banana can be cut into 3, 4, 5 or 6 tokens")
check(abs(log2(10**5) - 17) < 0.5 and log2(65536) == 16 and log2(2) == 1,
      "glossary: about 17 bits, 16 bits, and 1 bit for each token")
check(round(0.75 * 10**5) == 75000 and round(0.75 * 10**6) == 750000,
      "100000 tokens are about 75000 words; a million tokens about 750000 words")

print()
print(f"All {checks} checks passed.")
