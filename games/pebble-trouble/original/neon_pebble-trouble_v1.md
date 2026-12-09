Here is a complete, zero-dependency Python package implementing **Pebble Trouble** for the classic 6-node board and **The Long Road** (the 20-step path).

One design note for solo play: in the tabletop version, if the computer prints `2 + 3 = 6`, you could catch the error by mental arithmetic without ever paying the Inspector. By default, the CLI displays deterministic 4-character **arcane sigils** (e.g. `#7a3f`) instead of raw integers—two identical values produce the same sigil, while a silent error produces a completely different one—so you have to rely on strategy, memory management, and the Inspector. You can pass `--plain` to show the raw numbers instead.

---

### Setup

Create a folder named `pebble_trouble` with an empty `__init__.py` and the four modules below:

```bash
mkdir pebble_trouble
touch pebble_trouble/__init__.py

```

---

### 1. `pebble_trouble/boards.py`

Defines the DAG structure, move costs, context-dependent noise function $p(s)$, and the two preset boards matching Examples 2.2 and 8.3 of the paper.

```python
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, List, Literal, Tuple

VerifierType = Literal["local", "e2e"]


@dataclass(frozen=True)
class MoveCosts:
    load: int = 1
    compute: int = 1
    store: int = 1
    inspect: int = 2
    forget: int = 0


@dataclass(frozen=True)
class Board:
    name: str
    description: str
    inputs: Dict[str, int]
    steps: Tuple[str, ...]  # in topological order
    preds: Dict[str, Tuple[str, ...]]
    ops: Dict[str, Callable[[List[int]], int]]
    output: str
    capacity: int
    costs: MoveCosts
    verifier_type: VerifierType
    noise_fn: Callable[[int], float]  # occupancy (counting new pebble) -> p(s)
    error_perturbation: Callable[[int], int] = lambda val: val + 1

    @property
    def all_nodes(self) -> Tuple[str, ...]:
        return tuple(self.inputs.keys()) + self.steps

    def true_values(self) -> Dict[str, int]:
        vals = dict(self.inputs)
        for v in self.steps:
            pred_vals = [vals[u] for u in self.preds[v]]
            vals[v] = self.ops[v](pred_vals)
        return vals


def classic_board() -> Board:
    """The 6-node board from Section 2 (Example 2.2) of the paper."""
    return Board(
        name="classic",
        description=(
            "Classic 6-node board (A, B, C -> D, E -> F). Local inspector checks "
            "one step against its premises in memory. Error rate jumps from 1/6 "
            "(<=3 slots) to 1/2 (4 slots)."
        ),
        inputs={"A": 2, "B": 3, "C": 4},
        steps=("D", "E", "F"),
        preds={
            "D": ("A", "B"),
            "E": ("B", "C"),
            "F": ("D", "E"),
        },
        ops={
            "D": lambda xs: xs[0] + xs[1],
            "E": lambda xs: xs[0] * xs[1],
            "F": lambda xs: xs[0] + xs[1],
        },
        output="F",
        capacity=4,
        costs=MoveCosts(load=1, compute=1, store=1, inspect=2, forget=0),
        verifier_type="local",
        noise_fn=lambda occ: (1 / 6) if occ <= 3 else (3 / 6),
    )


def long_road_board(length: int = 20, inspect_cost: int = 2, p: float = 1 / 6) -> Board:
    """The 20-step path from Section 2.2 and Example 8.3 of the paper."""
    steps = tuple(f"X{i}" for i in range(1, length + 1))
    preds = {f"X{i}": (f"X{i - 1}",) for i in range(1, length + 1)}
    ops = {f"X{i}": (lambda xs, i=i: (xs[0] * 3 + 7 + i) % 9973) for i in range(1, length + 1)}
    return Board(
        name="long_road",
        description=(
            f"The Long Road ({length}-step path X0 -> X{length}). End-to-end inspector "
            f"checks whether a node's value is truly correct (cost {inspect_cost}). "
            f"Transfers are free so costs match Example 8.3 (g=1, C={inspect_cost}, p={p:.3f})."
        ),
        inputs={"X0": 1},
        steps=steps,
        preds=preds,
        ops=ops,
        output=f"X{length}",
        capacity=3,
        costs=MoveCosts(load=0, compute=1, store=0, inspect=inspect_cost, forget=0),
        verifier_type="e2e",
        noise_fn=lambda _occ: p,
    )


BOARDS = {
    "classic": classic_board,
    "long_road": long_road_board,
}

```

---

### 2. `pebble_trouble/engine.py`

Implements the Dungeon Master: enforces legal moves, rolls the hidden error die, runs the local or end-to-end inspector, and records a full move history for the post-game autopsy.

```python
from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .boards import Board


class IllegalMoveError(ValueError):
    """Raised when a player attempts an illegal pebble move."""


@dataclass
class MoveRecord:
    action: str
    node: Optional[str]
    cost: int
    occupancy_after: int
    note: str = ""
    had_error: bool = False
    inspect_passed: Optional[bool] = None


@dataclass
class GameStats:
    coins: int = 0
    loads: int = 0
    stores: int = 0
    computes: int = 0
    inspections: int = 0
    forgets: int = 0
    silent_errors: int = 0
    errors_caught: int = 0
    max_occupancy: int = 0
    won: Optional[bool] = None  # None while in progress

    @property
    def transfers(self) -> int:
        return self.loads + self.stores


class GameEngine:
    def __init__(self, board: Board, seed: Optional[int] = None) -> None:
        self.board = board
        self.seed = seed if seed is not None else random.randrange(1, 10**9)
        self.rng = random.Random(self.seed)
        self._display_salt = f"{self.seed}:{board.name}"
        self._true_values = board.true_values()

        # Public game state
        self.library: Dict[str, int] = dict(board.inputs)  # blue pebbles
        self.memory: Dict[str, int] = {}                   # red pebbles
        self.inspected_ok: set[str] = set()                # visual helper for UI
        self.stats = GameStats()
        self.history: List[MoveRecord] = []
        self.finished = False

    def format_value(self, node: str, value: int, plain: bool = False) -> str:
        if plain:
            return str(value)
        digest = hashlib.sha256(f"{self._display_salt}:{node}:{value}".encode()).hexdigest()
        return f"#{digest[:4]}"

    def next_compute_error_rate(self) -> float:
        return self.board.noise_fn(len(self.memory) + 1)

    def _check_active(self) -> None:
        if self.finished:
            raise IllegalMoveError("The game is already over.")

    def _validate_node(self, node: str) -> None:
        if node not in self._true_values:
            raise IllegalMoveError(f"Unknown node '{node}'.")

    def load(self, node: str) -> None:
        self._check_active()
        self._validate_node(node)
        if node not in self.library:
            raise IllegalMoveError(f"'{node}' is not in the library (no blue pebble).")
        if node in self.memory:
            raise IllegalMoveError(f"'{node}' is already in memory.")
        if len(self.memory) >= self.board.capacity:
            raise IllegalMoveError(
                f"Memory is full ({self.board.capacity} slots). Forget a pebble first."
            )

        self.memory[node] = self.library[node]
        cost = self.board.costs.load
        self.stats.coins += cost
        self.stats.loads += 1
        self.stats.max_occupancy = max(self.stats.max_occupancy, len(self.memory))
        self.history.append(MoveRecord("load", node, cost, len(self.memory)))

    def store(self, node: str) -> None:
        self._check_active()
        self._validate_node(node)
        if node not in self.memory:
            raise IllegalMoveError(f"'{node}' is not in memory (no red pebble).")

        self.library[node] = self.memory[node]
        cost = self.board.costs.store
        self.stats.coins += cost
        self.stats.stores += 1
        self.history.append(MoveRecord("store", node, cost, len(self.memory)))

    def forget(self, node: str) -> None:
        self._check_active()
        if node not in self.memory:
            raise IllegalMoveError(f"'{node}' is not in memory.")

        del self.memory[node]
        self.inspected_ok.discard(node)
        cost = self.board.costs.forget
        self.stats.coins += cost
        self.stats.forgets += 1
        self.history.append(MoveRecord("forget", node, cost, len(self.memory)))

    def compute(self, node: str) -> int:
        self._check_active()
        if node not in self.board.ops:
            raise IllegalMoveError(f"'{node}' is an input, not a step.")
        if node in self.memory:
            raise IllegalMoveError(f"'{node}' is already in memory. Forget it before recomputing.")
        if len(self.memory) >= self.board.capacity:
            raise IllegalMoveError(
                f"Memory is full ({self.board.capacity} slots). Forget a pebble first."
            )

        preds = self.board.preds[node]
        missing = [u for u in preds if u not in self.memory]
        if missing:
            raise IllegalMoveError(
                f"Cannot compute '{node}'; missing premises in memory: {', '.join(missing)}."
            )

        occ = len(self.memory) + 1
        p = self.board.noise_fn(occ)
        local_val = self.board.ops[node]([self.memory[u] for u in preds])
        had_error = self.rng.random() < p
        val = self.board.error_perturbation(local_val) if had_error else local_val

        self.memory[node] = val
        self.inspected_ok.discard(node)
        cost = self.board.costs.compute
        self.stats.coins += cost
        self.stats.computes += 1
        if had_error:
            self.stats.silent_errors += 1
        self.stats.max_occupancy = max(self.stats.max_occupancy, occ)
        self.history.append(
            MoveRecord(
                "compute",
                node,
                cost,
                occ,
                note=f"p={p:.3f}",
                had_error=had_error,
            )
        )
        return val

    def inspect(self, node: str) -> bool:
        self._check_active()
        if node not in self.board.ops:
            raise IllegalMoveError(f"'{node}' is an input (already trusted).")
        if node not in self.memory:
            raise IllegalMoveError(f"'{node}' must be in memory to inspect it.")

        if self.board.verifier_type == "local":
            preds = self.board.preds[node]
            missing = [u for u in preds if u not in self.memory]
            if missing:
                raise IllegalMoveError(
                    f"Local inspector needs premises of '{node}' in memory: {', '.join(missing)}."
                )
            expected = self.board.ops[node]([self.memory[u] for u in preds])
            passed = self.memory[node] == expected
        else:
            # End-to-end verifier checks true correctness without needing predecessors
            passed = self.memory[node] == self._true_values[node]

        cost = self.board.costs.inspect
        self.stats.coins += cost
        self.stats.inspections += 1
        if passed:
            self.inspected_ok.add(node)
        else:
            self.stats.errors_caught += 1

        self.history.append(
            MoveRecord(
                "inspect",
                node,
                cost,
                len(self.memory),
                note="ACCEPTED" if passed else "REJECTED",
                inspect_passed=passed,
            )
        )
        return passed

    def open_chest(self) -> bool:
        """Finish the game by testing the stored output value against the chest."""
        self._check_active()
        out = self.board.output
        if out not in self.library:
            raise IllegalMoveError(f"Store '{out}' in the library before opening the chest.")

        won = self.library[out] == self._true_values[out]
        self.finished = True
        self.stats.won = won
        self.history.append(
            MoveRecord(
                "open",
                out,
                0,
                len(self.memory),
                note="WIN" if won else "BUST (wrong output)",
            )
        )
        return won

```

---

### 3. `pebble_trouble/agents.py`

Implements the AI opponents—including the 3-slot and 4-slot verified strategies from Example 2.2, the $L^*$-spaced checkpointing agent from Proposition 8.2, a cautious agent, and a gambler.

```python
from __future__ import annotations

import math
from abc import ABC, abstractmethod
from typing import Dict, List, Tuple

from .boards import Board
from .engine import GameEngine, GameStats


class Agent(ABC):
    name: str
    description: str

    @abstractmethod
    def play(self, engine: GameEngine) -> GameStats:
        """Play a complete game on `engine` and return its final stats."""


class Classic3SlotAgent(Agent):
    name = "3-slot-optimal"
    description = "Example 2.2 3-slot verified play (expected 16.8 coins, 100% reliable)."

    def play(self, engine: GameEngine) -> GameStats:
        def compute_verified(node: str) -> None:
            while True:
                engine.compute(node)
                if engine.inspect(node):
                    return
                engine.forget(node)

        engine.load("A")
        engine.load("B")
        compute_verified("D")
        engine.store("D")
        engine.forget("A")
        engine.forget("D")

        engine.load("C")
        compute_verified("E")
        engine.forget("B")
        engine.forget("C")

        engine.load("D")
        compute_verified("F")
        engine.store("F")
        engine.open_chest()
        return engine.stats


class Classic4SlotAgent(Agent):
    name = "4-slot-greedy"
    description = "Example 2.2 4-slot verified play (saves 2 transfers, expected 17.2 coins)."

    def play(self, engine: GameEngine) -> GameStats:
        def compute_verified(node: str) -> None:
            while True:
                engine.compute(node)
                if engine.inspect(node):
                    return
                engine.forget(node)

        engine.load("A")
        engine.load("B")
        compute_verified("D")
        engine.forget("A")

        engine.load("C")
        compute_verified("E")
        engine.forget("B")
        engine.forget("C")

        compute_verified("F")
        engine.store("F")
        engine.open_chest()
        return engine.stats


class ClassicGamblerAgent(Agent):
    name = "gambler"
    description = "3-slot play with NO inspections (always 9 coins, wins ~57.9% of the time)."

    def play(self, engine: GameEngine) -> GameStats:
        engine.load("A")
        engine.load("B")
        engine.compute("D")
        engine.store("D")
        engine.forget("A")
        engine.forget("D")

        engine.load("C")
        engine.compute("E")
        engine.forget("B")
        engine.forget("C")

        engine.load("D")
        engine.compute("F")
        engine.store("F")
        engine.open_chest()
        return engine.stats


def optimal_road_block_length(board: Board) -> int:
    """Compute the optimal integer checkpoint spacing L* from Proposition 8.2."""
    p = board.noise_fn(2)
    g = board.costs.compute
    c = board.costs.inspect
    lam = -math.log(1.0 - p)
    l_star = (c / (2.0 * g)) * (math.sqrt(1.0 + (4.0 * g) / (lam * c)) - 1.0)
    candidates = {max(1, math.floor(l_star)), max(1, math.ceil(l_star))}
    return min(candidates, key=lambda L: (g * L + c) / (L * ((1.0 - p) ** L)))


class RoadBlockAgent(Agent):
    def __init__(self, block_len: int | None = None, name: str | None = None) -> None:
        self._fixed_block_len = block_len
        self.name = name or (f"road-L{block_len}" if block_len else "road-optimal")
        self.description = (
            f"End-to-end check every {block_len} steps."
            if block_len
            else "Computes L* via Proposition 8.2 and checkpoints each block."
        )

    def play(self, engine: GameEngine) -> GameStats:
        board = engine.board
        n = len(board.steps)
        block_len = self._fixed_block_len or optimal_road_block_length(board)

        pos = 0
        last_certified = "X0"
        while pos < n:
            if last_certified not in engine.memory:
                engine.load(last_certified)

            target = min(pos + block_len, n)
            for k in range(pos + 1, target + 1):
                engine.compute(f"X{k}")
                engine.forget(f"X{k - 1}")

            end_node = f"X{target}"
            if engine.inspect(end_node):
                engine.store(end_node)
                pos = target
                last_certified = end_node
            else:
                engine.forget(end_node)

        engine.open_chest()
        return engine.stats


def get_agents_for_board(board_name: str) -> List[Agent]:
    if board_name == "classic":
        return [Classic3SlotAgent(), Classic4SlotAgent(), ClassicGamblerAgent()]
    if board_name == "long_road":
        return [
            RoadBlockAgent(block_len=None, name="optimal-L*"),
            RoadBlockAgent(block_len=1, name="cautious-L1"),
            RoadBlockAgent(block_len=5, name="bold-L5"),
        ]
    raise ValueError(f"No default agents configured for board '{board_name}'.")


def benchmark_agent(board: Board, agent: Agent, trials: int = 1000, base_seed: int = 0) -> Tuple[float, float]:
    """Return (win_rate, average_coins) over `trials` games."""
    wins = 0
    total_coins = 0
    for i in range(trials):
        eng = GameEngine(board, seed=base_seed + i)
        stats = agent.play(eng)
        wins += int(bool(stats.won))
        total_coins += stats.coins
    return wins / trials, total_coins / trials

```

---

### 4. `pebble_trouble/cli.py`

Interactive terminal interface for playing against the AI on the exact same random seed, with a post-game autopsy and Monte Carlo benchmark.

```python
from __future__ import annotations

import argparse
from typing import Dict

from .agents import Agent, benchmark_agent, get_agents_for_board
from .boards import BOARDS, Board
from .engine import GameEngine, IllegalMoveError


def render_state(engine: GameEngine, plain: bool) -> None:
    b = engine.board
    mem_str = ", ".join(
        f"{k}={engine.format_value(k, v, plain)}"
        + (" [ok]" if k in engine.inspected_ok else "")
        for k, v in engine.memory.items()
    ) or "(empty)"

    if b.name == "classic":
        lib_str = ", ".join(
            f"{k}={engine.format_value(k, v, plain)}" for k, v in engine.library.items()
        )
        print("\nBoard:  A, B -> D   |   B, C -> E   |   D, E -> F (chest)")
        print(f"Library (blue): {lib_str}")
    else:
        stored_nodes = list(engine.library.keys())
        tail = stored_nodes[-5:]
        prefix = "... " if len(stored_nodes) > 5 else ""
        lib_str = prefix + ", ".join(
            f"{k}={engine.format_value(k, engine.library[k], plain)}" for k in tail
        )
        print(f"\nBoard:  X0 -> X1 -> ... -> {b.output} (chest)")
        print(f"Library (blue, recent): {lib_str}")

    occ = len(engine.memory)
    next_p = engine.next_compute_error_rate() if occ < b.capacity else float("nan")
    p_info = f"{next_p * 100:.1f}%" if occ < b.capacity else "FULL"
    print(f"Memory  (red) : [{occ}/{b.capacity}] {mem_str}")
    print(
        f"Coins: {engine.stats.coins}  |  "
        f"Costs: load={b.costs.load}, comp={b.costs.compute}, "
        f"store={b.costs.store}, insp={b.costs.inspect}  |  "
        f"Next compute error rate: {p_info}"
    )


def print_help() -> None:
    print(
        "\nCommands:\n"
        "  load <N>   (l)  Copy node N from library into memory\n"
        "  comp <N>   (c)  Compute step N (requires premises in memory)\n"
        "  insp <N>   (i)  Ask the inspector about node N\n"
        "  store <N>  (s)  Copy node N from memory into library\n"
        "  forget <N> (f)  Clear node N from memory (free)\n"
        "  open       (o)  Try opening the chest with the stored output\n"
        "  help       (h)  Show this command list\n"
        "  quit       (q)  Abandon game\n"
    )


def print_autopsy(engine: GameEngine, plain: bool) -> None:
    print("\n--- Post-Game Autopsy ---")
    outcome = "WIN (Chest opened!)" if engine.stats.won else "BUST (Wrong combination!)"
    print(f"Outcome: {outcome}")
    print(
        f"Coins: {engine.stats.coins}  |  Transfers: {engine.stats.transfers}  |  "
        f"Computes: {engine.stats.computes}  |  Inspections: {engine.stats.inspections}"
    )
    print(
        f"Silent errors rolled: {engine.stats.silent_errors}  |  "
        f"Caught by inspector: {engine.stats.errors_caught}"
    )
    out = engine.board.output
    stored = engine.library.get(out)
    truth = engine._true_values[out]
    print(f"Your stored {out}: {stored}   |   True {out}: {truth}")

    error_moves = [
        (idx + 1, rec)
        for idx, rec in enumerate(engine.history)
        if rec.had_error
    ]
    if error_moves:
        print("Moves where the hidden die caused a silent error:")
        for move_num, rec in error_moves:
            print(f"  Move #{move_num}: compute {rec.node} ({rec.note}, occ={rec.occupancy_after})")


def compare_against_ai(board: Board, human: GameEngine, agents: list[Agent]) -> None:
    print(f"\n--- Same-Seed Comparison (seed={human.seed}) & 1,000-Game Averages ---")
    print(f"{'Player':<18} {'Same-Seed':<10} {'Coins':>6} {'Transf':>7} {'Insp':>6} | {'1k Win%':>8} {'1k Avg':>8}")
    print("-" * 74)
    h_res = "WIN" if human.stats.won else "BUST"
    print(
        f"{'You':<18} {h_res:<10} {human.stats.coins:>6} "
        f"{human.stats.transfers:>7} {human.stats.inspections:>6} | {'--':>8} {'--':>8}"
    )

    for agent in agents:
        ai_eng = GameEngine(board, seed=human.seed)
        st = agent.play(ai_eng)
        a_res = "WIN" if st.won else "BUST"
        win_rate, avg_coins = benchmark_agent(board, agent, trials=1000, base_seed=human.seed)
        print(
            f"{agent.name:<18} {a_res:<10} {st.coins:>6} "
            f"{st.transfers:>7} {st.inspections:>6} | {win_rate * 100:>7.1f}% {avg_coins:>8.2f}"
        )


def resolve_node(raw: str, node_map: Dict[str, str]) -> str:
    return node_map.get(raw.lower(), raw)


def play_interactive(board: Board, seed: int | None, plain: bool) -> None:
    engine = GameEngine(board, seed=seed)
    agents = get_agents_for_board(board.name)
    node_map = {n.lower(): n for n in board.all_nodes}

    print(f"\n=== Pebble Trouble: {board.name} (seed={engine.seed}) ===")
    print(board.description)
    if not plain:
        print("Arcane sigil mode ON (pass --plain to display raw numbers).")
    print_help()

    while not engine.finished:
        render_state(engine, plain)
        try:
            raw = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGame abandoned.")
            return
        if not raw:
            continue

        parts = raw.split()
        cmd = parts[0].lower()
        arg = resolve_node(parts[1], node_map) if len(parts) > 1 else None

        try:
            if cmd in ("h", "help"):
                print_help()
            elif cmd in ("q", "quit"):
                print("Game abandoned.")
                return
            elif cmd in ("o", "open", "submit"):
                engine.open_chest()
            elif cmd in ("l", "load") and arg:
                engine.load(arg)
            elif cmd in ("c", "comp", "compute") and arg:
                val = engine.compute(arg)
                print(f"Computed {arg} = {engine.format_value(arg, val, plain)}")
            elif cmd in ("s", "store") and arg:
                engine.store(arg)
            elif cmd in ("f", "forget") and arg:
                engine.forget(arg)
            elif cmd in ("i", "insp", "inspect") and arg:
                ok = engine.inspect(arg)
                print(f"Inspector says: {'ACCEPTED' if ok else 'REJECTED!'}")
            else:
                print("Unknown command or missing node. Type 'help' for commands.")
        except IllegalMoveError as exc:
            print(f"Illegal move: {exc}")

    print_autopsy(engine, plain)
    compare_against_ai(board, engine, agents)


def main() -> None:
    parser = argparse.ArgumentParser(description="Play Pebble Trouble against AI agents.")
    parser.add_argument(
        "--board",
        choices=list(BOARDS.keys()),
        default="classic",
        help="Board to play (default: classic).",
    )
    parser.add_argument("--seed", type=int, default=None, help="Random seed for reproducible rolls.")
    parser.add_argument("--plain", action="store_true", help="Show raw integers instead of arcane sigils.")
    parser.add_argument(
        "--benchmark",
        type=int,
        default=0,
        help="Skip interactive play and benchmark AI agents for N trials.",
    )
    args = parser.parse_args()
    board = BOARDS[args.board]()

    if args.benchmark > 0:
        agents = get_agents_for_board(board.name)
        print(f"Benchmarking {board.name} over {args.benchmark} trials:")
        for agent in agents:
            win_rate, avg_coins = benchmark_agent(board, agent, trials=args.benchmark)
            print(f"  {agent.name:<18} win={win_rate * 100:5.1f}%  avg_coins={avg_coins:6.2f}  ({agent.description})")
    else:
        play_interactive(board, seed=args.seed, plain=args.plain)


if __name__ == "__main__":
    main()

```

---

### Running It

From the parent directory containing `pebble_trouble/`:

```bash
# Play the classic 6-node board against the 3-slot, 4-slot, and gambler agents
python3 -m pebble_trouble.cli --board classic

# Play The Long Road (20-step path) against the L*-optimal, L=1, and L=5 agents
python3 -m pebble_trouble.cli --board long_road

# Verify the paper's expected coin counts via Monte Carlo (16.8 vs 17.2; 57.6 vs 72.0)
python3 -m pebble_trouble.cli --board classic --benchmark 10000
python3 -m pebble_trouble.cli --board long_road --benchmark 10000

```

Once you've tried a few rounds, natural next additions are **The Enchanted Forest** (binary tree with the $O(n^2)$ DP opponent from Proposition 8.5) and **The Cursed Castle** (adding a `hire` command for a second wizard with a different die). Would you like to add either of those boards next, or add a small `pytest` suite to verify the engine rules?