"""Automatic players of Pebble Trouble, and the plans they follow.

Version 2.2. A player is handed a ``PlayerView``: the moves, and what the
screen shows. It cannot read a number on a slip, the seed or the die.

The planner and the players for tree boards (the Enchanted Forest) are Neon's:
``plan_tree`` is the dynamic program of Proposition 8.5(c), ``greedy_tree_cut``
the rule of Proposition 8.5(b), and ``TreeAgent`` plays a cut block by block.

Every player that retries a step stops after ``max_attempts`` rejections of
that step and gives up, as Remark 7.8 of the paper recommends, so that a step
which always fails cannot hang the program. The expected costs quoted below
are those of unlimited retries. With the default limit of 60 the difference
is far below anything a simulation can see on the small boards: a step that
succeeds with probability q is given up with probability (1 - q)^60, which is
2 x 10^-47 at three slots, 9 x 10^-19 at four, and 4 x 10^-14 for a block of
five steps on the Long Road. It is not negligible for very long blocks: a
block of 15 steps with p = 1/6 succeeds with probability 0.065, and is given
up in 1.8% of games.
"""
from __future__ import annotations

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, Iterable, List, NamedTuple, Optional, Set, Tuple, Union

from .boards import Board
from .engine import GameEngine, GameStats
from .player import PlayerView, SlipView

DEFAULT_MAX_ATTEMPTS = 60
_TIE = 1e-12  # relative tolerance for "equally good" in the path and tree planners

Number = Union[int, float, Fraction]


class NoPlan(ValueError):
    """Raised by the planner when no plan can finish the board."""


class Agent(ABC):
    name: str
    description: str

    def play(self, engine: GameEngine) -> GameStats:
        """Play a complete game on `engine`, seeing it only through a PlayerView."""
        self.run(PlayerView(engine))
        return engine.stats

    @abstractmethod
    def run(self, view: PlayerView) -> None:
        """Play a complete game through `view`."""


def compute_verified(view: PlayerView, node: str, max_attempts: int = DEFAULT_MAX_ATTEMPTS) -> bool:
    """Compute `node` and have it inspected, again and again until it is accepted.

    Returns False, with the game given up, if `max_attempts` attempts are rejected.
    """
    for _ in range(max_attempts):
        view.compute(node)
        if view.inspect(node):
            return True
        view.forget(node)
    view.give_up(f"{node} was rejected {max_attempts} times")
    return False


_SURE = "Opens the chest with probability one under unlimited retries; gives up if one step is rejected 60 times."


# ----------------------------------------------------------------- classic board
class Classic3SlotAgent(Agent):
    name = "3-slot-verified"
    description = f"Example 2.2: never more than 3 slots, every step inspected. Expected 16.8 coins. {_SURE}"

    def __init__(self, max_attempts: int = DEFAULT_MAX_ATTEMPTS) -> None:
        self.max_attempts = max_attempts

    def run(self, view: PlayerView) -> None:
        cap = self.max_attempts
        view.load("A")
        view.load("B")
        if not compute_verified(view, "D", cap):
            return
        view.store("D")
        view.forget("A")
        view.forget("D")

        view.load("C")
        if not compute_verified(view, "E", cap):
            return
        view.forget("B")
        view.forget("C")

        view.load("D")
        if not compute_verified(view, "F", cap):
            return
        view.store("F")
        view.open_chest()


class Classic4SlotAgent(Agent):
    name = "4-slot-verified"
    description = (
        "Example 2.2: keeps D in memory, so E is computed at 4 slots. Saves 2 transfers, "
        f"expected 17.2 coins. {_SURE}"
    )

    def __init__(self, max_attempts: int = DEFAULT_MAX_ATTEMPTS) -> None:
        self.max_attempts = max_attempts

    def run(self, view: PlayerView) -> None:
        cap = self.max_attempts
        view.load("A")
        view.load("B")
        if not compute_verified(view, "D", cap):
            return
        view.forget("A")

        view.load("C")
        if not compute_verified(view, "E", cap):
            return
        view.forget("B")
        view.forget("C")

        if not compute_verified(view, "F", cap):
            return
        view.store("F")
        view.open_chest()


class ClassicGamblerAgent(Agent):
    name = "gambler-3"
    description = "Example 2.3: 3 slots and no inspections. Always 9 coins, opens the chest 125/216 = 57.9% of the time."

    def run(self, view: PlayerView) -> None:
        view.load("A")
        view.load("B")
        view.compute("D")
        view.store("D")
        view.forget("A")
        view.forget("D")

        view.load("C")
        view.compute("E")
        view.forget("B")
        view.forget("C")

        view.load("D")
        view.compute("F")
        view.store("F")
        view.open_chest()


class Classic4SlotGamblerAgent(Agent):
    name = "gambler-4"
    description = "Example 2.3: 4 slots and no inspections. Always 7 coins, opens the chest 25/72 = 34.7% of the time."

    def run(self, view: PlayerView) -> None:
        view.load("A")
        view.load("B")
        view.compute("D")
        view.forget("A")

        view.load("C")
        view.compute("E")
        view.forget("B")
        view.forget("C")

        view.compute("F")
        view.store("F")
        view.open_chest()


# ------------------------------------------------------------------- any board
class VerifiedAgent(Agent):
    """Corollary 7.7: load the premises, compute, inspect, store. For any board.

    It uses one load per edge and one store per step, and as many slots as the
    largest step needs. It makes no use of the shape of the board, so it is
    seldom the cheapest play. It is the play that is always available.
    """

    name = "step-by-step"
    description = f"Corollary 7.7: for each step, load its premises, compute, inspect until accepted, store. {_SURE}"

    def __init__(self, max_attempts: int = DEFAULT_MAX_ATTEMPTS) -> None:
        self.max_attempts = max_attempts

    def run(self, view: PlayerView) -> None:
        board = view.board
        for step in board.steps:
            for node in list(view.memory):
                view.forget(node)
            for pred in board.preds[step]:
                record = view.certified_record(pred)
                view.load(pred, record.version if record else None)
            if not compute_verified(view, step, self.max_attempts):
                return
            view.store(step)
        final = view.certified_record(board.output)
        view.open_chest(final.version if final else None)


class TrustingAgent(Agent):
    """The same play without the inspector: every slip is trusted. For any board."""

    name = "trusting"
    description = "For each step, load its premises, compute, store. No inspections: every slip is trusted."

    def run(self, view: PlayerView) -> None:
        board = view.board
        for step in board.steps:
            for node in list(view.memory):
                view.forget(node)
            for pred in board.preds[step]:
                view.load(pred)
            view.compute(step)
            view.store(step)
        view.open_chest()


# ------------------------------------------------------------------ path boards
def _exact(x: Number) -> Fraction:
    """A float such as 1/6 is read as the simple fraction it stands for."""
    if isinstance(x, Fraction):
        return x
    exact = Fraction(x)
    simple = exact.limit_denominator(10**15)
    return simple if simple > 0 or exact == 0 else exact


def optimal_block_lengths(compute_cost: Number, inspect_cost: Number, p: Number) -> List[int]:
    """All integers L that minimize T(L) = (gL + C) / (L (1-p)^L) of Proposition 8.2.

    This is the cost per step on an endless road with free transfers and no
    masking. The answer has one element, or two neighbors when they tie. For
    the default costs (g = 1, C = 2, p = 1/6) it is [2, 3].

    The computation is exact. T(L + 1) >= T(L) exactly when
    h(L) = p L (gL + g + C) - (1 - p) C >= 0, and h increases with L. So the
    least L with h(L) >= 0 is a minimizer, and L + 1 is another exactly when
    h(L) = 0. No power of 1 - p is needed, and the search is by bisection.
    For a road of a given length use ``plan_road``.
    """
    g, c, p = _exact(compute_cost), _exact(inspect_cost), _exact(p)
    if g < 0 or c < 0:
        raise ValueError("Costs must not be negative.")
    if g == 0 and c == 0:
        raise ValueError("With free computes and free inspections every block length costs nothing.")
    if not 0 < p < 1:
        raise ValueError(
            "The best block length is defined for 0 < p < 1. With p = 0 longer blocks are always "
            "better, and with p = 1 no block succeeds."
        )

    def h(length: int) -> Fraction:
        return p * length * (g * length + g + c) - (1 - p) * c

    high = 1
    while h(high) < 0:
        high *= 2
    low = high // 2          # h(low) < 0, or low == 0
    while high - low > 1:
        mid = (low + high) // 2
        if h(mid) < 0:
            low = mid
        else:
            high = mid
    return [high, high + 1] if h(high) == 0 else [high]


@dataclass(frozen=True)
class RoadPlan:
    blocks: Tuple[int, ...]     # lengths of the blocks, in order
    expected_coins: float       # expected cost of the whole road with this plan, under unlimited retries
    optimal_plans: int          # how many placements of the checks cost the same


def check_plannable(board: Board) -> None:
    """Raise ValueError unless the cost formula of the planner applies to `board`."""
    if not board.is_path() or board.verifier_type != "e2e":
        raise ValueError("The planner needs a path board with an end-to-end inspector.")
    if not board.no_masking:
        raise ValueError(
            "The planner assumes that a block is right only when no error occurred in it "
            "(assumption (N) of Section 8). This board does not declare no_masking."
        )


def expected_block_cost(length: int, board: Board, first: bool) -> float:
    """Expected coins to finish one block of `length` steps, as RoadAgent plays it.

    The hypotheses, all of which the formula uses:

    * the board is a path with an end-to-end inspector and no masking (N);
    * the player holds one value, computes the next and forgets the one before,
      so that every compute is made with two slots filled, and the error rate
      p is the board's rate at two slots;
    * one attempt is `length` computes, `length` forgets and one inspection;
    * a failed attempt is followed by a forget of the rejected value and a load
      of the last certified one;
    * the first block starts with a load, and every finished block ends with a
      store, its last value staying in memory for the next block;
    * retries are unlimited.

    With success probability q = (1 - p)^length and costs g, f, C, load, store:

        (length (g + f) + C + f + load) / q  -  (f + load)  +  store,

    plus one load for the first block. With free transfers and free forgets
    this is phi(b) = (gb + C) / q of Section 8.
    """
    costs = board.costs
    p = board.noise_fn(2)
    success = (1.0 - p) ** length
    if success <= 0.0:
        return math.inf
    attempt = length * (costs.compute + costs.forget) + costs.inspect
    retry = costs.forget + costs.load
    return (attempt + retry) / success - retry + (costs.load if first else 0) + costs.store


def fixed_blocks(steps: int, length: int) -> Tuple[int, ...]:
    """Blocks of `length` steps, and a last shorter block if `steps` is not a multiple."""
    if length < 1:
        raise ValueError("A block has at least one step.")
    full, rest = divmod(steps, length)
    return (length,) * full + ((rest,) if rest else ())


def plan_cost(blocks: Tuple[int, ...], board: Board) -> float:
    check_plannable(board)
    return sum(expected_block_cost(b, board, first=(i == 0)) for i, b in enumerate(blocks))


def plan_road(board: Board) -> RoadPlan:
    """The cheapest placement of the inspector's calls on a path board.

    This is the dynamic program of Proposition 8.5(c) on a path:
    V(i) = min over b of cost(b) + V(i + b), with the cost of a block given by
    ``expected_block_cost`` under the hypotheses listed there. Among equally
    good plans it returns the one with the longest blocks first, and it counts
    the others. Two costs count as equal when they agree to 12 digits.

    Raises ValueError if the hypotheses fail, and NoPlan if every compute
    fails (p = 1).
    """
    check_plannable(board)
    n = len(board.steps)
    value = [0.0] * (n + 1)
    count = [0] * (n + 1)
    choice = [0] * (n + 1)
    count[n] = 1
    for i in range(n - 1, -1, -1):
        options = [(expected_block_cost(b, board, first=(i == 0)) + value[i + b], b) for b in range(1, n - i + 1)]
        least = min(cost for cost, _ in options)
        if math.isinf(least):
            raise NoPlan("Every compute fails on this board (p = 1), so no plan can finish.")
        ties = [b for cost, b in options if math.isclose(cost, least, rel_tol=_TIE)]
        value[i] = least
        choice[i] = max(ties)
        count[i] = sum(count[i + b] for b in ties)
    blocks, i = [], 0
    while i < n:
        blocks.append(choice[i])
        i += choice[i]
    return RoadPlan(tuple(blocks), value[0], count[0])


class RoadAgent(Agent):
    """Compute a block, ask the inspector about its end, store it or start the block again."""

    def __init__(self, block_len: Optional[int] = None, name: Optional[str] = None,
                 max_attempts: int = DEFAULT_MAX_ATTEMPTS) -> None:
        if block_len is not None and block_len < 1:
            raise ValueError("A block has at least one step.")
        self._fixed_block_len = block_len
        self.max_attempts = max_attempts
        self.name = name or (f"blocks-of-{block_len}" if block_len else "best-plan")
        self.description = (
            f"The inspector is called after every {block_len} step{'s' if block_len > 1 else ''}."
            if block_len
            else "The cheapest placement of the inspector's calls (Proposition 8.5(c))."
        )

    def blocks_for(self, board: Board) -> Tuple[int, ...]:
        if self._fixed_block_len:
            return fixed_blocks(len(board.steps), self._fixed_block_len)
        return plan_road(board).blocks

    def run(self, view: PlayerView) -> None:
        board = view.board
        if not board.is_path():
            raise ValueError(f"{self.name} plays path boards only.")
        try:
            blocks = self.blocks_for(board)
        except NoPlan as exc:
            view.give_up(str(exc))
            return
        nodes = (next(iter(board.inputs)),) + board.steps
        pos = 0
        for block in blocks:
            target = pos + block
            for _ in range(self.max_attempts):
                if nodes[pos] not in view.memory:
                    view.load(nodes[pos], view.certified_record(nodes[pos]).version)
                for k in range(pos + 1, target + 1):
                    view.compute(nodes[k])
                    view.forget(nodes[k - 1])
                if view.inspect(nodes[target]):
                    view.store(nodes[target])
                    break
                view.forget(nodes[target])
            else:
                view.give_up(f"the block ending at {nodes[target]} was rejected {self.max_attempts} times")
                return
            pos = target
        view.open_chest(view.certified_record(board.output).version)


# ------------------------------------------------------------------ tree boards
@dataclass(frozen=True)
class TreePlan:
    cut: Tuple[str, ...]                     # checked steps in topological order (always ends with output)
    blocks: Dict[str, Tuple[str, ...]]       # cut step -> steps in its block (topological order)
    expected_coins: float                    # exact expected cost under unlimited retries
    optimal_plans: int                       # how many cuts achieve this minimum


def tree_blocks(board: Board, cut: Iterable[str]) -> Dict[str, Tuple[str, ...]]:
    """Partition the steps of a tree board into blocks B(u) for u in `cut` (Section 8.2)."""
    if not board.is_tree():
        raise ValueError("tree_blocks needs a tree board.")
    cut_set = set(cut)
    unknown = cut_set - set(board.steps)
    if unknown:
        raise ValueError(f"Cut contains unknown steps: {sorted(unknown)}.")
    if board.output not in cut_set:
        raise ValueError(f"A cut must contain the output '{board.output}'.")

    children = board.step_children()
    step_index = {s: i for i, s in enumerate(board.steps)}
    result: Dict[str, Tuple[str, ...]] = {}
    for root in (s for s in board.steps if s in cut_set):
        members: List[str] = []
        stack = [root]
        while stack:
            node = stack.pop()
            members.append(node)
            for child in children[node]:
                if child not in cut_set:
                    stack.append(child)
        members.sort(key=lambda s: step_index[s])
        result[root] = tuple(members)
    return result


def check_tree_plannable(board: Board) -> None:
    """Raise ValueError unless Proposition 8.5(c)'s block-size cost model applies to `board`."""
    if not board.is_tree() or board.verifier_type != "e2e":
        raise ValueError("The tree planner needs a tree board with an end-to-end inspector.")
    if not board.no_masking:
        raise ValueError(
            "The tree planner assumes no masking (assumption (N) of Section 8). "
            "This board does not declare no_masking."
        )
    p0 = board.noise_fn(2)
    for occ in range(2, board.capacity + 1):
        if not math.isclose(board.noise_fn(occ), p0, rel_tol=0.0, abs_tol=1e-15):
            raise ValueError("The tree planner requires an error rate that does not vary with occupancy.")
    costs = board.costs
    if costs.load > 0 or costs.forget > 0:
        degrees = {len(board.preds[s]) for s in board.steps}
        if len(degrees) != 1:
            raise ValueError("With nonzero load or forget costs, all steps must have the same number of premises.")
        if board.capacity < board.tree_pebble_need():
            raise ValueError("With nonzero load or forget costs, memory must hold a block without spilling.")
    elif costs.store > 0 and board.capacity < board.tree_pebble_need():
        raise ValueError("With nonzero store costs, memory must hold a block without spilling.")


def expected_tree_block_cost(size: int, board: Board) -> float:
    """Expected coins to finish one tree block of `size` steps, as TreeAgent plays it.

    The hypotheses, which ``check_tree_plannable`` tests:

    * the board is a tree with an end-to-end inspector and no masking (N);
    * the error rate p does not depend on the number of slots filled;
    * one attempt starts from an empty memory, loads the boundary of the block,
      computes its `size` steps, and has the top inspected;
    * after every attempt the top is forgotten, and after the accepted one it
      is stored first;
    * if loads or forgets cost anything, every step has the same number d of
      premises and the block fits in memory. Then an attempt makes
      (d - 1) size + 1 loads and d size forgets, and one more forget of the top;
    * if stores cost anything, the block fits in memory, so that the only
      store is that of the top;
    * retries are unlimited.

    With success probability q = (1 - p)^size the cost is

        (loads x load + size x g + forgets x f + C + f) / q  +  store.

    With free transfers and free forgets this is phi(b) = (gb + C) / q of
    Section 8, whatever the shape of the block.
    """
    p = board.noise_fn(2)
    success = (1.0 - p) ** size
    if success <= 0.0:
        return math.inf
    costs = board.costs
    if costs.load == 0 and costs.forget == 0:
        attempt = size * costs.compute + costs.inspect
        return attempt / success + costs.store
    deg = len(board.preds[board.steps[0]])
    loads = (deg - 1) * size + 1
    forgets = deg * size
    attempt = loads * costs.load + size * costs.compute + forgets * costs.forget + costs.inspect
    return (attempt + costs.forget) / success + costs.store


def tree_plannable(board: Board) -> bool:
    """Whether the tree planner's cost formula applies to `board`."""
    try:
        check_tree_plannable(board)
    except ValueError:
        return False
    return True


def tree_plan_cost(cut: Iterable[str], board: Board) -> float:
    check_tree_plannable(board)
    blocks = tree_blocks(board, cut)
    return sum(expected_tree_block_cost(len(members), board) for members in blocks.values())


def greedy_tree_cut(board: Board, threshold: int) -> Tuple[str, ...]:
    """Bottom-up cutting rule of Proposition 8.5(b) with threshold `L = threshold`."""
    if not board.is_tree():
        raise ValueError("greedy_tree_cut needs a tree board.")
    if threshold < 1:
        raise ValueError("Threshold L must be at least 1.")
    children = board.step_children()
    cut: Set[str] = set()
    rho: Dict[str, int] = {}
    for step in board.steps:
        size = 1 + sum(rho[c] for c in children[step] if c not in cut)
        rho[step] = size
        if size >= threshold:
            cut.add(step)
    cut.add(board.output)
    return tuple(s for s in board.steps if s in cut)


def _strictly_better(cand: float, best: float) -> bool:
    if math.isinf(best):
        return not math.isinf(cand)
    return cand < best and not math.isclose(cand, best, rel_tol=_TIE, abs_tol=1e-12)


def _tied(cand: float, best: float) -> bool:
    return not math.isinf(best) and math.isclose(cand, best, rel_tol=_TIE, abs_tol=1e-12)


def plan_tree(board: Board) -> TreePlan:
    """The cheapest cut of a tree board, by the O(n^2) DP of Proposition 8.5(c)."""
    check_tree_plannable(board)
    n = len(board.steps)
    phi = [0.0] + [expected_tree_block_cost(b, board) for b in range(1, n + 1)]
    children = board.step_children()

    dp: Dict[str, List[float]] = {}
    dp_ways: Dict[str, List[int]] = {}
    best_cut_cost: Dict[str, float] = {}
    best_cut_b: Dict[str, int] = {}
    best_cut_ways: Dict[str, int] = {}
    # choices[v][child_idx][new_b] = (prev_b, cut_child, child_b)
    choices: Dict[str, List[List[Optional[Tuple[int, bool, int]]]]] = {}

    for v in board.steps:
        cur = [math.inf, 0.0]
        cur_ways = [0, 1]
        v_choices: List[List[Optional[Tuple[int, bool, int]]]] = []

        for u in children[v]:
            u_dp = dp[u]
            u_ways = dp_ways[u]
            u_cut_c = best_cut_cost[u]
            u_cut_b = best_cut_b[u]
            u_cut_w = best_cut_ways[u]
            old_max = len(cur) - 1
            u_max = len(u_dp) - 1
            new_max = old_max + u_max

            nxt = [math.inf] * (new_max + 1)
            nxt_ways = [0] * (new_max + 1)
            ch: List[Optional[Tuple[int, bool, int]]] = [None] * (new_max + 1)

            for b in range(1, old_max + 1):
                cb = cur[b]
                if math.isinf(cb):
                    continue
                wb = cur_ways[b]

                # Option 1: cut child u
                cand = cb + u_cut_c
                if _strictly_better(cand, nxt[b]):
                    nxt[b] = cand
                    nxt_ways[b] = wb * u_cut_w
                    ch[b] = (b, True, u_cut_b)
                elif _tied(cand, nxt[b]):
                    nxt_ways[b] += wb * u_cut_w
                    if cand < nxt[b]:
                        nxt[b] = cand

                # Option 2: merge child u into v's block
                for bu in range(1, u_max + 1):
                    cu = u_dp[bu]
                    if math.isinf(cu):
                        continue
                    nb = b + bu
                    cand_m = cb + cu
                    w_m = wb * u_ways[bu]
                    if _strictly_better(cand_m, nxt[nb]):
                        nxt[nb] = cand_m
                        nxt_ways[nb] = w_m
                        ch[nb] = (b, False, bu)
                    elif _tied(cand_m, nxt[nb]):
                        nxt_ways[nb] += w_m
                        if cand_m < nxt[nb]:
                            nxt[nb] = cand_m

            cur, cur_ways = nxt, nxt_ways
            v_choices.append(ch)

        dp[v] = cur
        dp_ways[v] = cur_ways
        choices[v] = v_choices

        # Best cost if we place a cut at v (prefer smaller root block on ties -> symmetric cuts).
        best_c = math.inf
        best_b = 1
        total_w = 0
        for b in range(1, len(cur)):
            if math.isinf(cur[b]):
                continue
            cand = cur[b] + phi[b]
            if _strictly_better(cand, best_c):
                best_c = cand
                best_b = b
                total_w = cur_ways[b]
            elif _tied(cand, best_c):
                total_w += cur_ways[b]
                if cand < best_c:
                    best_c = cand
        if math.isinf(best_c):
            raise NoPlan("Every compute fails on this board (p = 1), so no cut can finish.")
        best_cut_cost[v] = best_c
        best_cut_b[v] = best_b
        best_cut_ways[v] = total_w

    # Backtrack from the output to recover the optimal cut.
    root = board.output
    cut_set: Set[str] = {root}
    stack: List[Tuple[str, int]] = [(root, best_cut_b[root])]
    while stack:
        v, b_v = stack.pop()
        v_children = children[v]
        for idx in range(len(v_children) - 1, -1, -1):
            u = v_children[idx]
            decision = choices[v][idx][b_v]
            assert decision is not None
            prev_b, cut_u, child_b = decision
            if cut_u:
                cut_set.add(u)
            stack.append((u, child_b))
            b_v = prev_b

    cut = tuple(s for s in board.steps if s in cut_set)
    return TreePlan(
        cut=cut,
        blocks=tree_blocks(board, cut),
        expected_coins=best_cut_cost[root],
        optimal_plans=best_cut_ways[root],
    )


def evaluate_block(view: PlayerView, root: str, block_nodes: Set[str]) -> SlipView:
    """Evaluate a tree block ending at `root` from certified boundary slips in the library.

    Expects `view.memory` to be empty on entry and leaves only `root` in memory.
    The premises of a step are evaluated in the order of Sethi and Ullman, the
    one that needs the most slots first, so that the block stays in memory
    whenever it fits in `board.capacity` (Example 3.2: h + 2 slots for a
    complete binary tree of height h). Where it does not fit, the premises of a
    step are finished one at a time, stored, forgotten and loaded again by
    version. These slips in the library are not certified, and they are not
    used again after the block.

    The work is done with a list of pending actions and not by recursion, so
    that a block may be as deep as the tree.
    """
    board = view.board
    if view.memory:
        raise ValueError("Memory must be empty before evaluating a block.")
    if root not in block_nodes:
        raise ValueError(f"Block root '{root}' must belong to block_nodes.")

    # The number of slots each step of the block needs, as in Board.tree_pebble_need.
    need: Dict[str, int] = {}
    for step in board.steps:
        if step not in block_nodes:
            continue
        pred_needs = sorted((need.get(p, 1) for p in board.preds[step]), reverse=True)
        need[step] = max(len(pred_needs) + 1, max(i + r for i, r in enumerate(pred_needs)))

    def load_certified(node: str) -> None:
        rec = view.certified_record(node)
        if rec is None:
            raise ValueError(f"Boundary vertex '{node}' has no certified slip in the library.")
        view.load(node, rec.version)

    saved: Dict[str, int] = {}          # step stored during this block -> version of its slip
    pending: List[Tuple[str, str]] = [("visit", root)]
    while pending:
        action, node = pending.pop()
        if action == "visit":
            if node not in block_nodes:
                load_certified(node)
            elif need[node] <= board.capacity:
                # In memory: the premises, hungriest first, then the step itself.
                order = sorted(board.preds[node], key=lambda p: need.get(p, 1), reverse=True)
                pending.append(("compute", node))
                pending.extend(("visit", p) for p in reversed(order))
            else:
                # Too big for memory: finish each premise of the block, put it away, and fetch them all.
                pending.append(("fetch and compute", node))
                for p in reversed(board.preds[node]):
                    if p in block_nodes:
                        pending.append(("put away", p))
                        pending.append(("visit", p))
        elif action == "compute":
            view.compute(node)
            for p in board.preds[node]:
                view.forget(p)
        elif action == "put away":
            saved[node] = view.store(node).version
            view.forget(node)
        else:
            for p in board.preds[node]:
                if p in saved:
                    view.load(p, saved[p])
                else:
                    load_certified(p)
            view.compute(node)
            for p in board.preds[node]:
                view.forget(p)
    return view.memory[root]


class TreeAgent(Agent):
    """Evaluate a tree board block by block according to a cut (Section 8.2)."""

    def __init__(
        self,
        cut: Optional[Iterable[str]] = None,
        threshold: Optional[int] = None,
        name: Optional[str] = None,
        description: Optional[str] = None,
        max_attempts: int = DEFAULT_MAX_ATTEMPTS,
    ) -> None:
        if cut is not None and threshold is not None:
            raise ValueError("Give either a fixed cut or a greedy threshold, not both.")
        if threshold is not None and threshold < 1:
            raise ValueError("Threshold must be at least 1.")
        self._fixed_cut = tuple(cut) if cut is not None else None
        self._threshold = threshold
        self.max_attempts = max_attempts
        if name:
            self.name = name
        elif self._fixed_cut is not None:
            self.name = "fixed-cut"
        elif self._threshold is not None:
            self.name = f"greedy-L{self._threshold}"
        else:
            self.name = "best-cut"
        if description:
            self.description = description
        elif self._fixed_cut is not None:
            self.description = "Checks a fixed cut of the tree."
        elif self._threshold is not None:
            self.description = f"Greedy cut of Proposition 8.5(b) with threshold L = {self._threshold}."
        else:
            self.description = "The cheapest cut of the tree (Proposition 8.5(c))."
        self.description += " Gives up if one block is rejected 60 times."

    def cut_for(self, board: Board) -> Tuple[str, ...]:
        if self._fixed_cut is not None:
            cut_set = set(self._fixed_cut)
            return tuple(s for s in board.steps if s in cut_set)
        if self._threshold is not None:
            return greedy_tree_cut(board, self._threshold)
        return plan_tree(board).cut

    def run(self, view: PlayerView) -> None:
        board = view.board
        if not board.is_tree():
            raise ValueError(f"{self.name} plays tree boards only.")
        try:
            cut = self.cut_for(board)
        except NoPlan as exc:
            view.give_up(str(exc))
            return
        blocks = tree_blocks(board, cut)
        for root in cut:
            block_nodes = set(blocks[root])
            for _ in range(self.max_attempts):
                for held in list(view.memory):
                    view.forget(held)
                evaluate_block(view, root, block_nodes)
                if view.inspect(root):
                    view.store(root)
                    view.forget(root)
                    break
                view.forget(root)
            else:
                view.give_up(f"the block ending at {root} was rejected {self.max_attempts} times")
                return
        view.open_chest(view.certified_record(board.output).version)


def _greedy_threshold_hint(board: Board) -> int:
    """Remark 8.6 heuristic L ~ sqrt(C / (g * lambda * Delta))."""
    p = board.noise_fn(2)
    g = max(board.costs.compute, 1e-9)
    c = board.costs.inspect
    children = board.step_children()
    delta = max((len(ch) for ch in children.values()), default=1)
    if not 0.0 < p < 1.0 or c <= 0:
        return 1
    lam = -math.log(1.0 - p)
    return max(1, round(math.sqrt(c / (g * lam * max(delta, 1)))))


# ------------------------------------------------------------------ the roster
def get_agents_for_board(board: Board) -> List[Agent]:
    """The automatic players that can play `board`."""
    if board.name == "classic":
        return [Classic3SlotAgent(), Classic4SlotAgent(), VerifiedAgent(),
                ClassicGamblerAgent(), Classic4SlotGamblerAgent()]
    if board.is_path() and board.verifier_type == "e2e" and board.no_masking:
        roster: List[Agent] = [RoadAgent(None)]
        for length in (2, 1, 5):
            if length <= len(board.steps):
                roster.append(RoadAgent(length))
        return roster
    if board.is_tree() and board.verifier_type == "e2e":
        if tree_plannable(board):
            l_hint = _greedy_threshold_hint(board)
            return [
                TreeAgent(name="best-cut"),
                TreeAgent(threshold=l_hint, name=f"greedy-L{l_hint}"),
                TreeAgent(threshold=1, name="every-step", description="Checks every step of the tree."),
                TreeAgent(cut=(board.output,), name="root-only", description="Computes the whole tree and checks only the root."),
                TrustingAgent(),
            ]
        # Trees the planner does not take: with masking, as the XOR forest of
        # Example 5.7, where cancellation favors checking only the root, or with
        # costs or error rates outside the planner's hypotheses. These players
        # follow fixed cuts and need no forecast.
        why = "Computes the whole tree and checks only the root."
        if not board.no_masking:
            why += " Where errors can cancel, as in Example 5.7, this is the cheapest way to be sure."
        xor_roster: List[Agent] = [TreeAgent(cut=(board.output,), name="root-only", description=why)]
        if len(board.steps) > 3:
            xor_roster.append(
                TreeAgent(threshold=3, name="subtrees-L3", description="Cuts at subtrees of size >= 3.")
            )
        xor_roster.extend([
            TreeAgent(threshold=1, name="every-step", description="Checks every step of the tree."),
            TrustingAgent(),
        ])
        return xor_roster
    return [VerifiedAgent(), TrustingAgent()]


class BenchmarkResult(NamedTuple):
    win_rate: float
    average_coins: float
    gave_up_rate: float


def benchmark_agent(board: Board, agent: Agent, trials: int = 1000, base_seed: int = 0) -> BenchmarkResult:
    """Play `trials` games with seeds base_seed, base_seed + 1, ..."""
    if trials < 1:
        raise ValueError("A benchmark needs at least one game.")
    wins = gave_up = total_coins = 0
    for i in range(trials):
        stats = agent.play(GameEngine(board, seed=base_seed + i))
        wins += int(bool(stats.won))
        gave_up += int(stats.gave_up)
        total_coins += stats.coins
    return BenchmarkResult(wins / trials, total_coins / trials, gave_up / trials)
