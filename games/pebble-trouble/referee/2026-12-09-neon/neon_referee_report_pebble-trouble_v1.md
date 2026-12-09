The four modules are clean, well-typed, and faithfully reproduce the numerical benchmarks of Examples 2.2 and 8.3 ($16.8$ vs. $17.2$ coins on the classic board; $57.6$ vs. $72.0$ coins on the 20-step road). Looking closely at the code with a referee's eye, however, turns up several real bugs, a few modeling leaks relative to the paper, and some playability friction.

---

## 1. Concrete Bugs & Edge Cases

* **Misleading error messages for unknown nodes (`engine.py`):** `load()` and `store()` call `self._validate_node(node)`, but `compute()`, `inspect()`, and `forget()` do not. If a player mistypes a node name (e.g., `comp Z` or `insp Z`), `compute()` raises `"'Z' is an input, not a step."` and `inspect()` raises `"'Z' is an input (already trusted)."`


* **`optimal_road_block_length()` division-by-zero crashes (`agents.py`):** Computing `lam = -math.log(1.0 - p)` and `(4.0 * g) / (lam * c)` raises `ZeroDivisionError` if `p == 0`, `g == 0`, or `c == 0`, and `ValueError` if `p >= 1`. It also ignores `board.costs.load` and `board.costs.store`, which only happens to be exact on the default `long_road_board` because transfers are set to $0$.


* **Infinite loops when $p = 1$ (`agents.py`):** `Classic3SlotAgent`, `Classic4SlotAgent`, and `RoadBlockAgent` loop unconditionally (`while True:` / `while pos < n:`) until an inspection passes. If you later add *The Cursed Castle* (where a cursed node has $p = 1$), these agents will hang forever. Adding a per-step attempt cap $B$ matches Remark 7.5 of the paper.


* **Inflated `errors_caught` count (`engine.py`):** `inspect()` increments `self.stats.errors_caught` every time an inspection returns `False`. Inspecting the same faulty pebble twice increments it twice (allowing `errors_caught > silent_errors`), and on `long_road` it mixes failed end-to-end block checks with individual compute errors in the autopsy.


* **Stale or dropped `[ok]` flags (`engine.py`):** `self.inspected_ok` is only tracked on red pebbles in memory. Storing an inspected node, forgetting it, and reloading it drops the `[ok]` marker even though the stored value was checked. Conversely, if a local inspection accepts `F`, and the player then forgets `D` and loads a different `D`, `F` remains marked `[ok]` even though its premises in memory changed.


* **Out-of-range perturbation leak (`boards.py`):** `long_road_board` computes values modulo `9973`, but inherits the default `error_perturbation = lambda val: val + 1`. If a true value is `9972`, an error produces `9973`, which immediately reveals the error in `--plain` mode. Perturbing as `(val + 1) % 9973` avoids this.


* **Minor validation and dead-code nits:** `field` is imported unused in `engine.py`; `Dict` is imported unused in `agents.py`; `plain` is accepted but unused in `print_autopsy()` in `cli.py`; `benchmark_agent()` divides by `trials` without guarding `trials <= 0`; and `--benchmark -1` silently launches interactive mode instead of raising an argument error.



---

## 2. Modeling & Paper-Fidelity Issues

* **"Same-seed" comparisons desynchronize the dice (`engine.py`, `cli.py`):** Because every `compute()` draws from one sequential `self.rng` stream, the moment a human and an AI compute nodes in a different order—or one retries a step while the other doesn't—their subsequent die rolls no longer correspond to the same steps. Keying rolls to `(seed, node, attempt_index)` (via a deterministic hash or per-node RNG) would make same-seed races truly apples-to-apples.


* **Terminal scrollback enables free voting (`cli.py`, `engine.py`):** Because `format_value()` deterministically hashes `(salt, node, value)` and prints the sigil to the terminal, a human player can cheat the memory and cost model on `classic_board`: computing `D` twice (`1 + 1 = 2` coins) and visually comparing the two sigils in terminal history is cheaper than computing once and inspecting (`1 + 2 = 3` coins), and uses zero blue-pebble store moves. In the paper's model, comparing two attempts requires storing them and paying the harness/voting cost.


* **Conflating *locally accepted* with *certified* (`engine.py`, `cli.py`):** Labeling any passed inspection `[ok]` blurs the central lesson of Example 2.1 and Remark 7.6. Tracking a separate `certified: set[str]` (true for inputs, copies of certified values, and locally accepted values whose premises were all certified) lets the engine distinguish `[accepted]` from `[certified]` and highlight provenance violations in the autopsy.


* **Asymptotic vs. finite-$n$ tie-breaking on `long_road` (`agents.py`):** For the default parameters ($g=1, C=2, p=1/6$), $T(2)$ and $T(3)$ are both exactly $2.88$. Taking `min({floor(l_star), ceil(l_star)})` over an unordered `set` leaves the choice between $L=2$ and $L=3$ up to floating-point rounding. On $n=20$ both happen to cost $57.6$, but on $n=21$ a block size of $3$ beats $2$ ($60.48$ vs. $61.20$). Sorting candidates or running a short 1D DP for the exact path length $n$ fixes this.


* **No imperfect verifiers ($\alpha, \beta$) yet (`boards.py`, `engine.py`):** Both boards assume a flawless inspector ($\alpha = \beta = 0$). Adding `alpha: float = 0.0` and `beta: float = 0.0` to `Board` takes only a few lines in `engine.inspect()` and opens up Section 7 (imperfect verification and two-tier checking) for play and benchmarking.



---

## 3. UX & Maintainability

* **`long_road` is tedious to play manually (`cli.py`):** Advancing 20 steps with `L=2` requires roughly 60 typed commands (`comp`, `forget`, `comp`, `forget`, `insp`, `store`, repeated ten times). Adding a `step <k>` (or `advance <k>`) macro for path boards—or allowing semicolon-separated commands like `c X1; f X0; c X2; f X1; i X2`—would make practicing checkpoint intervals far more pleasant.


* **Hardcoded board rendering and agents (`cli.py`, `agents.py`):** `render_state()` branches on `if b.name == "classic": ... else: ...`, assuming every other board is a path `X0 -> ... -> Xn`, and `Classic3SlotAgent`/`Classic4SlotAgent` hardcode node names `"A"`–`"F"`. Driving the board summary from `board.preds` and adding a generic topological `MinimalVerifiedAgent` (Corollary 7.4) will make adding *The Enchanted Forest* and *The Cursed Castle* much cleaner.


* **Encapsulation leak (`cli.py`, `engine.py`):** `print_autopsy()` reaches directly into `engine._true_values[out]`. Exposing a public `engine.reveal_truth()` method (guarded by `if not self.finished`) keeps the hidden-information boundary clean.


* **No `history` command during play (`cli.py`):** On longer boards it is easy to forget which checkpoint was last inspected or how many retries happened; a `log` command displaying recent moves would help.



---

## 4. Priority Patch List

1. Call `self._validate_node(node)` at the top of `compute()`, `inspect()`, and `forget()` in `engine.py`, and remove the unused imports/parameters across all files.


2. Guard edge cases (`p == 0`, `p >= 1`, `g == 0`, `c == 0`, `trials <= 0`) and add a `max_attempts` cap in `agents.py`.


3. Fix `inspected_ok` / add explicit provenance (`certified` set) and a public `reveal_truth()` method in `engine.py`.


4. Add semicolon command chaining (or a `step <k>` shortcut) and generic `board.preds` rendering in `cli.py`.


5. Add a `tests/test_engine.py` suite covering illegal moves, Example 2.1's provenance trap ($F=18$ accepted locally when $D=6$), and Monte Carlo regression checks against Examples 2.2 and 8.3.



Would you like me to apply these fixes and generate the patched modules (plus `tests/test_engine.py`), or focus on adding *The Enchanted Forest* and *The Cursed Castle* first?