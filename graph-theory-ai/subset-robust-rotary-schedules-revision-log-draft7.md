# Deterministic Subset-Robust Rotary Schedules

## Draft 7 · December 14, 2026

ChatGPT revised Draft 6 at David Joyner’s request, drawing on educational suggestions from Neon (Gemini). The author and editor credits remain unchanged.

### Reading path

- Open with a clock puzzle, a reading guide and a glossary link. Introduce queries, keys and the effect of relative rotation with fixed input vectors.
- Work through periods 4, 6 and 9. Explain the minimum over groups using sorted distances. Illustrate simultaneous approximation with 17 points in 16 boxes.
- Explain binary input length, conditional averages, the potential as an upper bound, and lattice counting. Trace four steps of Algorithm D through the midpoint 17/64.
- Compare a returning pair with the average cosine at tick 12. Explain softmax mass in the idealized model.
- Introduce rational linear independence, operator norms, local dependence, coprime periods and the circular average defining I₀. Expand the glossary and correct the terminating-decimal example.
- Add Appendix B with exercises, answers and an exact Python search. Keep the formal proofs and the distinction between mathematical guarantees and model behavior.

### Checks

pdfLaTeX produced 43 pages with no unresolved references or overfull boxes. The Python example tested 455 triples per horizon. The optimal scores at 10, 20 and 32 ticks were 7/32, 4/32 and 0. These checks cover the educational additions. The earlier research experiments were not rerun.


## Addendum (December 14, 2026): dependence on [NT]

At David Joyner's request, Claude checked the cross-references with the parent paper [NT] for circular reasoning. Every result of [NT] used in a proof here is in Sections 2–9 of [NT] or is its Proposition 11.3 (re-proved in Section 2), and none of their proofs uses this paper. [NT] quotes this paper only in its Sections 11.2, 11.9 and 11.10, which this paper does not use. A paragraph stating this was added to the literature review (Section 1.4), and a matching paragraph to Section 11 of [NT]. No statement was renumbered.
