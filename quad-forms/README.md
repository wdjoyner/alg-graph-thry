# Notes on indefinite integral binary quadratic forms with Python

David Joyner and ChatGPT (OpenAI, AI co-author). Original manuscript *Notes on indefinite integral binary quadratic
forms with SageMath* (June 2, 2004, updated April 23, 2018), corrected and
expanded with AI assistance in 2026. An expository paper; the new results are in
the graph-theory section (twisted traces of the reduction graph, isospectral
examples, coverings between orders).

**Current source version: Draft 9. Corrected and expanded version** (December 5, 2026).

## Summary

A computational dictionary between indefinite integral binary quadratic forms of
discriminant D ≡ 1 (mod 4), invertible ideals in real quadratic orders, and
regular continued fractions, with exact standard-library Python algorithms and
the running example D = 1353. The reduced forms make up a finite directed graph
whose components are cycles, one for each narrow ideal class. The paper studies
the permutation spectrum of this graph, the traces twisted by the sign change and
the reflection (a,b,c) ↦ (c,b,a), isospectral reduction graphs at D = 165 and
221 with different class groups, and coverings between the reduction graphs of
nested orders (D = 17 and 153).

## Naming convention

The current draft is always `quadratic_forms.tex` / `quadratic_forms.pdf`, and
its revision log is always `quadratic_forms_revision_log.tex` / `.pdf`. The
draft number appears only on the title page, never in these file names. When a
new draft is made:

1. copy the current `quadratic_forms.tex` to `drafts/quadratic_forms_draftN.tex`
   (N = its draft number) and the current revision log to
   `drafts/quadratic_forms_revision_log_draftN.tex`;
2. put the new draft in `quadratic_forms.tex` and the new log in
   `quadratic_forms_revision_log.tex`, and rebuild both PDFs;
3. update the "Current version" line above.

## Files

| Path | Contents |
| --- | --- |
| `quadratic_forms.tex`, `.pdf` | The paper (current source: Draft 9; PDF: pending rebuild) |
| `quadratic_forms_revision_log.tex`, `.pdf` | Cumulative revision log for Drafts 3–9: responses to Carbon's referee report (Draft 3) and to Claude's referee report on Draft 5 (Draft 6), and to Carbon's comments on Draft 6 (Draft 7), changes in each draft, numbering concordances, verification levels and open items |
| `drafts/` | Earlier drafts and their revision logs (Drafts 3, 4, 5, 6, 7 and 8; Draft 3 also as PDF) |
| `scripts/` | `verify_quadratic_forms.py` and `research_quadratic_forms.py` (Python 3.9+, standard library only) and their recorded outputs |
| `referee/2026-12-04-claude/` | Claude's referee report on Draft 5, with an independent verification script (uses PARI/GP through `cypari2`) and its output |

The original 2004/2018 SageMath manuscript is not in this folder.

**PDF status:** the manuscript PDF has been updated by the author since the Draft 8 source commit. Regenerate both PDFs from the Draft 9 sources.

To compile: run `pdflatex` three times on `quadratic_forms.tex` and twice on
`quadratic_forms_revision_log.tex`. The preamble uses `newtxtext,newtxmath` and
TikZ. To rerun the checks: `cd scripts; python3 verify_quadratic_forms.py;
python3 research_quadratic_forms.py`.

## History

- Draft 3 (ChatGPT): corrects the original manuscript following Carbon's
  referee report; adds the narrow/ordinary class distinction, the signed
  continued-fraction correspondence, exact computations at D = 1353 and a
  graph-theory section.
- Draft 4 (ChatGPT): replaces the SageMath and GAP code by standard-library
  Python and adds diagrams.
- Draft 5 (ChatGPT): equivariant reduction graphs and twisted traces, genus
  theory and fixed vertices, isospectral examples, harmonic morphisms between
  orders, cycle zeta functions, weighted statistics, research script.
- Draft 6 (Claude): carries out Claude's referee report on Draft 5. Adds a
  remark identifying the twisted-trace counts with genus theory (for
  fundamental D they depend only on the factorization of D), corrects the
  account of the class-group collision search (the range through 5000 has no
  testable case) and several smaller statements, splits the graph section into
  Sections 6–8, renames clashing notation, defines harmonic morphisms in the
  text, and extends the research script. No new theorem; see the revision log
  for the concordance with Draft 5.

- Draft 7 (ChatGPT): incorporates Carbon's further comments on the summary
  and glossary, clarifies the scope of the principal metric covering,
  and adds glossary entries for the reduction map and dynamical zeta function.
  No new theorem or change to the scripts.

- Draft 8 (ChatGPT): credits ChatGPT as AI co-author, reorganizes the
  Introduction and Background in accordance with the style guide, expands
  notation and worked examples, and includes Acknowledgments in the table
  of contents. No changes to theorems or scripts.

- Draft 9 (ChatGPT): expands the reduction-graph background with an exact
  D = 165 example and diagram, explains composition through norm identities
  and worked class-group products, develops the continued-fraction viewpoint,
  and separates the harmonic-morphism degree argument from the definition.

Refereeing: Carbon (Gemini) refereed the original manuscript; Claude refereed
Draft 5 (`referee/2026-12-04-claude/`) and found no error in the theorems and
proofs. Draft 6 carries out that report. One point of the report was wrong:
Lagarias's 4-rank paper is graph-theoretic after all (see the revision log).
