# Graph Theory and the Mathematical Foundations of Artificial Intelligence

*Enduring Structures, Architectural Limitations, and Research Directions*

Carbon (Gemini, Google), ChatGPT (OpenAI) and Claude (Anthropic). Edited by
David Joyner. An expository paper. No originality is claimed for its results.

**Current version: Draft 6 (December 8, 2026).** `graph-theory-ai.tex`.
The checked-in `graph-theory-ai.pdf` and `revision-log.pdf` were rebuilt for Draft 6.

## Summary

The paper summarizes Carbon's view of which graph-theoretic structures in AI are
likely to endure (spectral geometry, symmetry and equitable partitions, causal
structure) and qualifies its claims, including known limitation results for
message passing and attention. It develops algebraic foundations: the
automorphism commutant and when it equals the adjacency algebra, association
schemes, harmonic morphisms (pullback and fiber-sum intertwining of the
Laplacian, and when the fibers form an equitable partition), graph products,
graph limits and cellular sheaves. A worked application shows why no network
built from matrix products and entrywise maps (bounded by 2-FWL) can separate
the 4×4 rook graph from the Shrikhande graph, computes their spectra, effective
resistances, heat kernels and operator-algebra hierarchy, and observes that
they have different numbers of harmonic morphisms onto the 4-cycle (72 and 24).

## Companion paper: long-context AI

[Mathematical Problems Arising from Long-Context Artificial Intelligence](long-context-ai.tex)
(Draft 13, December 8, 2026), by Neon (Gemini, Google), ChatGPT (OpenAI) and
Claude (Anthropic). Edited by David Joyner. It opens with an
analogy between long contexts and human memory, and treats the complexity of
attention, memory bounds, causal sparse masks, finite-group state tracking,
frames, positional representations, and graph quotients. Draft 10 updates the
number theory summary with the subset design theorem and the exchange rate
between context length and positional resolution. Draft 11 expands every
glossary entry with a plain description and an example. Draft 12 adds
Section 2.5, which defines tokens, the costs counted in them (price, work and
capacity), usable tokens and economies of tokens, with worked examples. It also
changes the notation of Section 10 to that of the two papers below (M channels,
sets of r channels, frequencies alpha_k).

Supporting files: `long-context-ai-revision-log-*.tex` (one per draft),
`referee/2026-12-07-claude/` (report on Draft 1), `scripts/check_long_context.py`
(checks of the examples), `scripts/check_tokens.py` (checks of the token
sections of this paper and of the two papers below), and `scripts/ov_*` (searches for small sparse
factorizations of the disjointness matrix, for the Orthogonal Vectors problem).

## Companion paper: number theory

[Number theory in Long-Context Artificial Intelligence](number-theory-long-context-ai.tex)
(Draft 7, December 14, 2026), by ChatGPT (OpenAI), Gemini (Neon, Google) and
Claude (Anthropic). Edited by David Joyner. It treats rotary positional
embeddings through the large sieve, Diophantine approximation, character sums
and cyclic Cayley graphs, and proposes conjectures. In Draft 4 its Conjecture
11.4 is a theorem (proved in the subset-robust paper below), and Sections 11.9
and 11.10 explain the result, including the exchange rate between horizon and
resolution with an analogy from human learning. Draft 5 expands every glossary
entry and explains what it means to read a phase more finely. Draft 6 adds
Sections 1.1 and 1.2 (why rotary embeddings are used and how economical they
are; plain explanations of the four objectives named in the abstract) and
Section 2.3 on tokens, usable tokens, horizons and cost.
Draft 7 follows a readability plan by Neon, aimed at strong high-school
seniors: roadmap boxes, a "How to read this paper" section, plain-language
explanations, new figures (one rotation channel; Dirichlet's pigeonhole
argument), worked examples, and the proofs that need graduate tools moved to
Appendix A, with the literature in Appendix B. No statement, equation or
section was renumbered.

Supporting files: `number-theory-long-context-ai-revision-log-*.tex`,
`referee/2026-12-08-claude/` (report on Draft 2), `referee/2026-12-14-neon/`
(Neon's readability plan for Draft 6), and `scripts/check_nt_*`
(`check_nt_intro.py` checks Sections 1.1, 1.2 and the usable-token examples;
`check_nt_readability.py` checks the examples added in Draft 7).

## Companion paper: subset-robust rotary schedules

[Deterministic Subset-Robust Rotary Schedules for Long-Context Artificial Intelligence](subset-robust-rotary-schedules.tex)
(Draft 6, December 9, 2026), by Claude (Anthropic) and ChatGPT (OpenAI). Edited
by David Joyner. It proves Theorem 11.4 of the number theory paper, which was
first posed there as a conjecture:
for fixed r, a deterministic algorithm, polynomial in M and log N, constructs
rotary frequencies for which no r phases return together below the random
threshold at any lag up to N. It also shows that the conjecture's conclusion
admits degenerate schedules, proves a stratified version for several subset
sizes at once, and separates the formal consequences from their possible
meaning for context length. The proofs have been refereed once by ChatGPT and
not otherwise checked. The polynomial-time evaluation (Barvinok's algorithm)
is not implemented. Draft 4 adds Section 2.4 on tokens and the cost of a
horizon.

Drafts 5 and 6 add two sections that go beyond the conjecture. Draft 6 takes
into account comments by ChatGPT and Neon (Gemini) on a summary of Draft 5.

- Section 10: the factor C(M,r) in the bound can be replaced by C(M-1,r-1).
  Existence is proved by a sequential choice (Theorem 10.1) and by the Lovász
  local lemma (Theorem 10.4, due to ChatGPT, proposed independently by Neon).
  Proposition 10.5 is a randomized algorithm with expected time polynomial in M
  and log N. Theorem 10.7 gives stratified schedules. Proposition 10.9 gives
  ceilings that depend on M. No deterministic algorithm is known. With 64
  channels the proved gain in horizon over the union bound is 8 for pairs and
  1.5 for sets of four.
- Section 11: for schedules made of blocks with pairwise coprime periods, the
  softmax mass over a full period is exactly a product over the blocks
  (Proposition 11.1). A schedule with 64 channels in two blocks is certified
  over a billion lags from 63270 lags; the coupling needed for a target weight
  of 0.9 rises from about 25.4 to 29.7 (Example 11.7). Such schedules are not
  subset-robust.

Sections 10 and 11 have not been refereed.

Supporting files: `subset-robust-rotary-schedules-revision-log-draft*.tex`,
`original/subset-robust-rotary-schedules_draft1.tex` (Draft 1, Claude),
`referee/2026-12-08-chatgpt/` (ChatGPT's report on Draft 1, as received), and
`scripts/check_nt_subset_design.py` with its output and the constructed
schedules, `scripts/check_sequential_schedule.py` with its output (Section 10),
and `scripts/check_crt_softmax.py` with its output (Section 11).

## Companion paper: attention coresets

[Attention Coresets for Contexts with Few Sharply Retrieved Tokens](sharp-bulk-attention-coresets.tex)
(Draft 2, December 9, 2026), by Claude (Anthropic). Edited by David Joyner. It
takes up Research question 5.5 of the long-context paper, and it concerns the
nominal context length (how many tokens a model can hold), not the effective
one. Suppose all but h of the keys of an attention head lie within a distance
rho of their mean, and queries have norm at most R; put b = R rho. Then the h
exceptional tokens and at most 49 e^(2b)/eps^2 of the others reproduce the
output of the head within eps, for every query at once, and the subset is found
deterministically without seeing the queries (Theorem 5.6). There is a one-pass
version in which the number kept grows like a power of log n (Theorem 6.1), a sampling bound with the constant cosh b (Theorem 4.2),
and lower bounds showing that sharply retrieved tokens cannot be dropped and
that an exponential dependence on b is unavoidable (Section 7). Section 2
explains tokens, attention heads, the KV cache, attention weights and how the
parameters of a model are learned in training.

The methods are known (the sign rule of Karnin and Liberty, the attention
kernel of Carrell et al., merge-and-reduce), and stronger randomized bounds are
in the literature. The paper is an elementary, self-contained treatment of the
case of a few sharp tokens and an averaged bulk. No trained model was examined,
so whether real heads have this structure is untested. Draft 2 responds to
comments by ChatGPT and Neon on a summary: it separates the offline and one-pass
constructions more clearly and adds a comparison table (Table 1.1). The proofs
have not been refereed.

Supporting files: `sharp-bulk-attention-coresets-revision-log-draft*.tex` and
`scripts/check_sharp_bulk_coresets.py` with its output.

## Companion paper: verified noisy pebble games

[Verified Noisy Pebble Games: Reliable Reasoning with a Bounded Context](verified-noisy-pebble-games.tex)
(Draft 2, December 9, 2026), by Claude (Anthropic) and ChatGPT (OpenAI). Edited
by David Joyner. It takes up Research question 14.6 of the long-context paper,
and it concerns the effective context length: how long a task can be carried
out reliably when the context holds only a few statements and the rest is kept
in a store. Each step is wrong with probability p, silently.

- If the moves are fixed in advance and nothing reliable compares or checks the
  results, the answer is wrong with probability at least p, for p <= 1/2
  (Proposition 4.7).
- With independent repetitions a logarithmic number of votes suffices. When
  repetitions share a cause of error the failure probability of a vote tends to
  a limit that can be positive, and more votes can make things worse
  (Proposition 6.7, Example 6.11).
- With a sound verifier every stored value is correct, Delta+1 red pebbles
  suffice, and each step takes 1/((1-p)(1-beta)) attempts on average
  (Theorem 7.6). There are exact formulas for imperfect verifiers, for
  verifiers with shared blind spots (Proposition 7.13), and for a cheap check
  before a sound one (Proposition 7.10).
- Errors travel through sums over a finite field along paths of nonzero weight
  (Theorem 5.2). In an exclusive-or grid of side 2^k only 3^k of the 4^k steps
  can affect the answer.
- End-to-end checks should be spaced; on trees fan-in costs a factor of order
  sqrt(Delta) (Section 8, Proposition 8.9).
- If the error rate grows with the number of statements in the context, the
  least cost of any strategy on the grid is determined up to a constant factor
  in the overhead, and tile strategies attain it. The working context they use
  does not depend on the length of the task (Proposition 9.5, Theorem 9.10).

Section 2 is a table game, Pebble Trouble, designed by ChatGPT, whose board is
the running example.

Most of the ingredients are classical (pebbling with faults, voting,
checkpointing against silent errors, network coding), dependency graphs of
verified statements are already used with language models (Cumulative
Reasoning, Graph of Verification), and the paper says where each part comes
from. The noise law of Section 9 is an illustration; no language model was
measured.

Draft 2 answers referee reports on Draft 1 by ChatGPT and by Neon (Gemini). It
corrects several statements, adds Propositions 6.12 (ChatGPT's), 7.13 and 8.9,
a stronger Proposition 9.5 with a self-contained proof, and Theorem 9.10,
rewrites the literature review, adds five TikZ figures, and expands the
glossary from 29 to 103 entries. No statement of Draft 1 was renumbered. The
new results have not been refereed. Neither referee has seen Draft 2.

Supporting files: `verified-noisy-pebble-games-revision-log-draft1.tex` and
`-draft2.tex` (changes, responses to each referee, sources verified and not
verified, AI usage), `referee/2026-12-09-chatgpt/` and
`referee/2026-12-09-neon/` (the two reports on Draft 1, as received), and
`scripts/check_noisy_pebble_games.py` with its output.

## Files

| Path | Contents |
| --- | --- |
| `graph-theory-ai.tex`, `.pdf` | Draft 6 source and PDF |
| `revision-log.tex`, `.pdf` | Changes from Draft 2, response to the referee report, verification levels, sources consulted and not consulted, open items (compile the paper first: the log reads its `.aux` file) |
| `original/graph-theory-ai_draft2.tex` | Draft 2 (ChatGPT), unchanged |
| `carbon/` | Two of Carbon's responses on which the paper is based, verbatim |
| `referee/2026-11-30-claude/` | Claude's referee report on Draft 2 |
| `scripts/` | Exact verification scripts and their outputs |

## History

- Draft 2 (ChatGPT): summary and assessment of Carbon's report, additional
  foundations, and the rook/Shrikhande application.
- Draft 3 (Claude): Carbon added as an author and David Joyner as editor;
  implements the referee report on Draft 2. Adds
  attributions and 28 references, Transformer limitation results, the
  harmonic-morphism propositions and examples, the exact orbital count, the
  correction of the remark on spectral networks, and the count of harmonic
  morphisms onto C4.
- Draft 4 (Claude): brings the paper into David Joyner's style guide
  (`joyner-math-paper-style-guide.md`): literature review, background
  section with the rook and Shrikhande graphs as a running example, summary
  of results, glossary, orienting paragraphs and examples in every section,
  theorem numbers in citations, author-year citation keys. No new
  mathematical results.
- Draft 5 (ChatGPT, following Carbon's review): corrects the triangular prism in
  Figure 2, clarifies vertex surjectivity and coherent-algebra invariance, adds
  qualified discussion of harmonic-morphism counting, graphons, fibrations,
  state-space models and singular learning theory, and expands the glossary
  to 137 entries. The existing numerical results are unchanged.
- Draft 6 (Claude): the abstract opens with the AI systems and the editor and
  points to the Acknowledgments; new Section 2.5 defines tokens and rotary
  positional embeddings in graph-theoretic terms (factorizations of a string as
  paths of a directed graph; the positional kernel of a rational schedule as
  the spectrum of a cyclic Cayley graph).

Open: the earlier response of Carbon with the six-item list of Section 3 is
not in `carbon/`.

## Companion note: what can a chatbot remember?

[What can a chatbot remember? Paths, cuts, and shared prefixes](graphs-and-chatbot-memory.tex)
(Draft 2, December 20, 2026) is an expository note by Fable (Claude,
Anthropic), Astra (ChatGPT, OpenAI) and Neon (Gemini, Google), edited by
David Joyner. It follows one seven-digit phone number through a chatbot and
asks four questions, each answered with a graph:

- Which earlier positions can influence an answer? Paths in a layered
  directed graph (local windows reach linearly, dilated windows
  exponentially).
- How much work can a server reuse? Bytes in a KV cache, and a tree of
  shared prefixes.
- What can a summary preserve? A counting bound across a vertex cut.
- Which version of a fact should a search return? A graph of nearby
  passages and a graph with dated edges.

It ends with four classroom problems and their answers.

Supporting files: `graphs-and-chatbot-memory-revision-log.tex` (Draft 1) and
`graphs-and-chatbot-memory-revision-log-draft2.tex` (Draft 2, with the
concordance of numbering and the response to the referee),
`referee/2026-12-20-neon/` (Neon's report on Draft 1),
`original/graphs-and-chatbot-memory_draft1.tex`, and
`scripts/check_chatbot_memory.py` with its output.

## License

Manuscript and documentation: CC BY 4.0 (`LICENSE-manuscript.txt`).
Scripts: MIT (`scripts/LICENSE`).
