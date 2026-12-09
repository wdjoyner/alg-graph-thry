"""Pebble Trouble at the terminal.

Version 2. The slips lie face down by default (``--show blind``), as the
sealed slip rule of the paper requires. ``--show sigil`` shows a mark that
tells whether two values of a vertex are equal, and ``--show plain`` shows the
numbers.
"""
from __future__ import annotations

import argparse
import random
from typing import Dict, List, Optional, Sequence, Tuple

from .agents import Agent, RoadAgent, benchmark_agent, get_agents_for_board, plan_cost, plan_road
from .boards import BOARDS, Board
from .engine import DISPLAY_MODES, GameEngine, IllegalMoveError, Slip, label_of

RULES = """\
The rules (Section 2 of the paper):
  * The library holds slips of paper with numbers. It has no limit, and nothing
    in it is ever overwritten. The inputs start there.
  * Your memory has a few slots. One slot holds one slip.
  * load     copy a slip from the library into a free slot.
  * comp     work out a step whose premises are all in memory; the result takes
             a free slot. The dungeon master rolls a die in secret. On an error
             the result is one more than it should be, and nobody tells you.
             The fuller the memory, the likelier the error.
  * insp     pay the inspector, who always tells the truth.
  * store    copy a slip from memory into the library.
  * forget   empty a slot. Free.
  * open     try the chest with the stored output. This ends the game.
  * Slips lie face down. Only the inspector's word certifies a number.
  * A slip is named by its vertex and the attempt that made it: D.2 is the
    second compute of D. A slip is CERTIFIED if it is an input, or if its step
    was accepted and every slip it was computed from is certified.
"""

HELP = """\
Commands (several on one line, separated by ';'):
  load <N>      (l)  copy the newest slip of N from the library; 'load D.1' names one
  comp <N>      (c)  compute step N from its premises in memory
  insp <N>      (i)  ask the inspector about the slip of N in memory
  store <N>     (s)  copy the slip of N from memory into the library
  forget <N>    (f)  empty the slot of N (free)
  step <k>           path boards: k times, compute the next step and forget the one before
  open               try the chest with the newest stored output; 'open F.2' names one
  log [n]            the last n moves (10 if n is omitted)
  rules              the rules of the game
  help          (h)  this list
  quit          (q)  abandon the game
"""


# ------------------------------------------------------------------- rendering
def show_slip(engine: GameEngine, slip: Slip, mode: str, with_status: bool = True) -> str:
    face = engine.format_value(slip, mode)
    text = slip.label + (f"={face}" if face else "")
    if with_status:
        text += f" ({engine.status(slip.id)})"
    return text


def render_state(engine: GameEngine, mode: str) -> None:
    b = engine.board
    shelf: List[str] = []
    for node in b.all_nodes:
        for slip in engine.library.get(node, []):
            shelf.append(show_slip(engine, slip, mode, with_status=slip.version != 0))
    if len(shelf) > 8:
        shelf = shelf[: len(b.inputs)] + ["..."] + shelf[-5:]
    mem = ", ".join(show_slip(engine, s, mode) for s in engine.memory.values()) or "(empty)"
    occ = len(engine.memory)
    if occ < b.capacity:
        rate = f"next compute fails with probability {engine.next_compute_error_rate() * 100:.1f}%"
    else:
        rate = "memory FULL"
    c = b.costs
    print(f"\nBoard:   {b.diagram()}")
    print(f"Library: {', '.join(shelf)}")
    print(f"Memory [{occ}/{b.capacity}]: {mem}")
    print(f"Coins: {engine.stats.coins}   |   load {c.load}, comp {c.compute}, store {c.store}, "
          f"insp {c.inspect}, forget {c.forget}   |   {rate}")


def print_log(engine: GameEngine, count: int = 10) -> None:
    start = max(0, len(engine.history) - count)
    if not engine.history:
        print("No moves yet.")
    for index in range(start, len(engine.history)):
        rec = engine.history[index]
        what = label_of(rec.slip) if rec.slip else ""
        note = f"  {rec.note}" if rec.action in ("inspect", "open", "give up") and rec.note else ""
        print(f"  {index + 1:>3}. {rec.action:<8} {what:<7} {rec.cost} coin(s), {rec.occupancy_after} slot(s) filled{note}")


# --------------------------------------------------------------------- autopsy
def autopsy_lines(engine: GameEngine) -> List[str]:
    """The game with the slips turned over: where the die failed and how an error traveled."""
    reveal = engine.reveal()
    truth = reveal.true_values
    slips = engine.slips
    stats = engine.stats

    def wrong(slip_id) -> bool:
        return slips[slip_id].value != truth[slip_id[0]]

    lines = ["", f"--- Autopsy (seed {reveal.seed}) ---"]
    if stats.gave_up:
        outcome = "GAVE UP"
    else:
        outcome = "WIN (the chest opened)" if stats.won else "BUST (wrong combination)"
    lines.append(f"Outcome: {outcome}")
    lines.append(f"Coins: {stats.coins}  |  Transfers: {stats.transfers}  |  Computes: {stats.computes}  |  "
                 f"Inspections: {stats.inspections} ({stats.rejections} rejected)")
    move_of = {rec.slip: i + 1 for i, rec in enumerate(engine.history) if rec.action == "compute"}
    if reveal.errors:
        where = ", ".join(f"{label_of(s)} (move {move_of[s]})" for s in reveal.errors)
        lines.append(f"The die failed {len(reveal.errors)} time(s): {where}. "
                     f"The inspector exposed {stats.errors_caught} of them.")
    else:
        lines.append("The die never failed.")

    final = next((rec.slip for rec in engine.history if rec.action == "open"), None)
    if final is None:
        return lines
    out = final[0]
    lines.append(f"Your {label_of(final)} reads {slips[final].value}. The chest needs {out} = {truth[out]}.")
    if not wrong(final):
        return lines

    # Follow the wrong value back through the slips it was computed from.
    ancestry, stack = set(), [final]
    while stack:
        sid = stack.pop()
        if sid not in ancestry:
            ancestry.add(sid)
            stack.extend(slips[sid].premises)
    lines.append("How the wrong value reached the chest:")
    trap = False
    for index, rec in enumerate(engine.history, 1):
        sid = rec.slip
        if sid is None or sid not in ancestry or not wrong(sid):
            continue
        slip, label, right = slips[sid], label_of(sid), truth[sid[0]]
        bad = [label_of(p) for p in slip.premises if wrong(p)]
        if rec.action == "compute":
            if sid in reveal.errors:
                extra = f" Its premise {', '.join(bad)} was wrong as well." if bad else ""
                lines.append(f"  Move {index}: the die failed at {label} (error rate {reveal.error_rates[sid]:.3f}). "
                             f"It reads {slip.value}, and {sid[0]} is {right}.{extra}")
            else:
                lines.append(f"  Move {index}: {label} was computed without error from a wrong {', '.join(bad)}. "
                             f"It reads {slip.value}, and {sid[0]} is {right}.")
        elif rec.action == "store":
            lines.append(f"  Move {index}: {label} went into the library, {engine.status(sid)}.")
        elif rec.action == "load":
            lines.append(f"  Move {index}: {label} came back from the library.")
        elif rec.action == "inspect" and rec.inspect_passed:
            trap = True
            lines.append(f"  Move {index}: the inspector accepted the step {label}. "
                         f"Its premise {', '.join(bad)} was never certified.")
        elif rec.action == "inspect":
            lines.append(f"  Move {index}: the inspector rejected {label}, and it was used all the same.")
        elif rec.action == "open":
            lines.append(f"  Move {index}: the chest was tried with {label} = {slip.value}. It stayed shut.")
    if trap:
        lines.append("Lesson: the inspector checks a step, not its premises. Only certified slips are safe to build on.")
    else:
        lines.append("Lesson: a slip that was never certified went into the chest.")
    return lines


def compare_against_ai(board: Board, human: GameEngine, agents: Sequence[Agent]) -> None:
    print(f"\n--- The same dice (seed {human.seed}), and averages over 1,000 games ---")
    print("Each player meets the same die at the same attempt of the same step.")
    print(f"{'Player':<18} {'This game':<10} {'Coins':>6} {'Transf':>7} {'Insp':>6} | {'1k Win%':>8} {'1k Avg':>8}")
    print("-" * 74)
    h_res = "GAVE UP" if human.stats.gave_up else ("WIN" if human.stats.won else "BUST")
    print(f"{'You':<18} {h_res:<10} {human.stats.coins:>6} {human.stats.transfers:>7} "
          f"{human.stats.inspections:>6} | {'--':>8} {'--':>8}")
    for agent in agents:
        st = agent.play(GameEngine(board, seed=human.seed))
        a_res = "GAVE UP" if st.gave_up else ("WIN" if st.won else "BUST")
        result = benchmark_agent(board, agent, trials=1000, base_seed=human.seed)
        print(f"{agent.name:<18} {a_res:<10} {st.coins:>6} {st.transfers:>7} {st.inspections:>6} | "
              f"{result.win_rate * 100:>7.1f}% {result.average_coins:>8.2f}")


# ------------------------------------------------------------------- commands
MOVE_WORDS = ("l", "load", "c", "comp", "compute", "s", "store", "f", "forget", "i", "insp", "inspect")


def parse_slip_name(raw: str, node_map: Dict[str, str]) -> Tuple[str, Optional[int]]:
    """'d.2' -> ('D', 2); 'd' -> ('D', None)."""
    name, dot, version = raw.partition(".")
    node = node_map.get(name.lower(), name)
    if not dot:
        return node, None
    if not version.isdigit():
        raise IllegalMoveError(f"'{raw}' is not a slip. Write a vertex, or a vertex and an attempt, as in D.2.")
    return node, int(version)


def do_step(engine: GameEngine, count: int, mode: str) -> None:
    board = engine.board
    if not board.is_path():
        raise IllegalMoveError("'step' works on path boards only.")
    nodes = (next(iter(board.inputs)),) + board.steps
    held = [i for i, node in enumerate(nodes) if node in engine.memory]
    if not held:
        raise IllegalMoveError("Load a value first.")
    pos = max(held)
    done = []
    for _ in range(count):
        if pos + 1 >= len(nodes):
            break
        slip = engine.compute(nodes[pos + 1])
        engine.forget(nodes[pos])
        done.append(show_slip(engine, slip, mode, with_status=False))
        pos += 1
    print(f"Computed {', '.join(done) if done else 'nothing: the road ends here'}.")


def run_command(engine: GameEngine, raw: str, node_map: Dict[str, str], mode: str) -> bool:
    """Carry out one command. Returns False if the player quits."""
    parts = raw.split()
    cmd, arg = parts[0].lower(), (parts[1] if len(parts) > 1 else None)
    if cmd in ("h", "help"):
        print(HELP)
    elif cmd == "rules":
        print(RULES)
    elif cmd in ("q", "quit"):
        return False
    elif cmd == "log":
        print_log(engine, int(arg) if arg and arg.isdigit() else 10)
    elif cmd in ("o", "open", "submit"):
        node, version = parse_slip_name(arg, node_map) if arg else (engine.board.output, None)
        if node != engine.board.output:
            raise IllegalMoveError(f"The chest takes {engine.board.output}, not {node}.")
        won = engine.open_chest(version)
        print("The chest opens!" if won else "The chest stays shut.")
    elif cmd == "step":
        do_step(engine, int(arg) if arg and arg.isdigit() else 1, mode)
    elif cmd not in MOVE_WORDS:
        print("Unknown command. Type 'help' for the commands.")
    elif arg is None:
        print(f"'{cmd}' needs a vertex. Type 'help' for the commands.")
    elif cmd in ("l", "load"):
        node, version = parse_slip_name(arg, node_map)
        slip = engine.load(node, version)
        print(f"Loaded {show_slip(engine, slip, mode)}.")
    else:
        node, version = parse_slip_name(arg, node_map)
        if version is not None:
            raise IllegalMoveError(f"'{cmd}' takes a vertex, such as {node}. Memory holds one slip of each vertex.")
        if cmd in ("c", "comp", "compute"):
            slip = engine.compute(node)
            face = engine.format_value(slip, mode)
            print(f"Computed {slip.label}" + (f" = {face}." if face else ". The slip lies face down."))
        elif cmd in ("s", "store"):
            print(f"Stored {engine.store(node).label}.")
        elif cmd in ("f", "forget"):
            print(f"Forgot {engine.forget(node).label}.")
        else:
            ok = engine.inspect(node)
            slip = engine.memory[node]
            what = "the step" if engine.board.verifier_type == "local" else "the value"
            if ok:
                print(f"The inspector ACCEPTS {what} {slip.label}. Status: {engine.status(slip.id)}.")
            else:
                print(f"The inspector REJECTS {what} {slip.label}.")
    return True


def play_game(board: Board, seed: Optional[int], mode: str) -> Optional[GameEngine]:
    """One interactive game. Returns the finished engine, or None if the player quit."""
    engine = GameEngine(board, seed=seed)
    node_map = {n.lower(): n for n in board.all_nodes}
    while not engine.finished:
        render_state(engine, mode)
        try:
            line = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGame abandoned.")
            return None
        for raw in (piece.strip() for piece in line.split(";")):
            if not raw or engine.finished:
                continue
            try:
                if not run_command(engine, raw, node_map, mode):
                    print("Game abandoned.")
                    return None
            except IllegalMoveError as exc:
                print(f"Illegal move: {exc}")
                break  # the rest of the line is skipped
    return engine


def play_interactive(board: Board, seed: Optional[int], mode: str) -> None:
    print(f"\n=== Pebble Trouble: {board.name} ===")
    print(board.description)
    print({"blind": "The slips lie face down (--show sigil or --show plain to change this).",
           "sigil": "Sigils: two slips of one vertex carry the same mark exactly when their numbers are equal.",
           "plain": "The slips lie face up. This is a table game with open slips, for practice."}[mode])
    print("The seed of the dice is shown after the game." if seed is None else f"The dice are those of seed {seed}.")
    print(HELP)
    engine = play_game(board, seed, mode)
    if engine is None:
        return
    print("\n".join(autopsy_lines(engine)))
    compare_against_ai(board, engine, get_agents_for_board(board))


# ------------------------------------------------------------------ tournament
def tournament(board: Board, rounds: int, base_seed: int, mode: str, agents_only: bool) -> None:
    """Rounds on the scorecard of Table 1: rank by chests opened, then by average coins."""
    agents = get_agents_for_board(board)
    card: Dict[str, List[Tuple[int, bool]]] = {agent.name: [] for agent in agents}
    if not agents_only:
        card = {"You": [], **card}
        print(f"\n=== Pebble Trouble tournament: {rounds} rounds on {board.name} ===")
        print(board.description)
        print(HELP)
    for r in range(rounds):
        seed = base_seed + r
        if not agents_only:
            print(f"\n----- Round {r + 1} of {rounds} -----")
            engine = play_game(board, seed, mode)
            if engine is None:
                print("Tournament abandoned.")
                return
            card["You"].append((engine.stats.coins, bool(engine.stats.won)))
            print(f"Round {r + 1}: {'chest opened' if engine.stats.won else 'no chest'}, {engine.stats.coins} coins.")
        for agent in agents:
            st = agent.play(GameEngine(board, seed=seed))
            card[agent.name].append((st.coins, bool(st.won)))

    def key(name: str) -> Tuple[int, float]:
        rows = card[name]
        return (-sum(won for _, won in rows), sum(c for c, _ in rows) / rounds)

    ranking = sorted(card, key=key)
    print(f"\nScorecard: {rounds} rounds on {board.name}, seeds {base_seed} to {base_seed + rounds - 1}.")
    print("Coins spent in each round; '+' means the chest opened, '-' that it did not.")
    head = f"{'rank':<5}{'player':<18}" + "".join(f"{r + 1:>5}" for r in range(rounds)) + f" |{'chests':>7}{'avg coins':>11}"
    print(head)
    print("-" * len(head))
    for rank, name in enumerate(ranking, 1):
        rows = card[name]
        cells = "".join(f"{f'{c}' + ('+' if won else '-'):>5}" for c, won in rows)
        print(f"{rank:<5}{name:<18}{cells} |{sum(w for _, w in rows):>7}{sum(c for c, _ in rows) / rounds:>11.1f}")
    print("Rank: by chests opened, then by average coins (Example 2.3 and Table 1 of the paper).")


# ------------------------------------------------------------------------ main
def positive_int(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return value


def format_blocks(blocks: Sequence[int]) -> str:
    """(3, 3, 3, 2) -> '3 of 3 steps, 1 of 2 steps'."""
    runs: List[List[int]] = []
    for b in blocks:
        if runs and runs[-1][0] == b:
            runs[-1][1] += 1
        else:
            runs.append([b, 1])
    return ", ".join(f"{count} of {length} step{'s' if length > 1 else ''}" for length, count in runs)


def describe_agent(board: Board, agent: Agent) -> str:
    if isinstance(agent, RoadAgent):
        blocks = agent.blocks_for(board)
        text = f"{agent.description} Blocks: {format_blocks(blocks)}. Expected {plan_cost(blocks, board):.2f} coins."
        if agent.name == "best-plan":
            text += f" {plan_road(board).optimal_plans} placements are equally good."
        return text
    return agent.description


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="pebble_trouble", description="Play Pebble Trouble against automatic players.")
    parser.add_argument("--board", choices=list(BOARDS.keys()), default="classic", help="Board to play (default: classic).")
    parser.add_argument("--seed", type=int, default=None,
                        help="Seed of the dice, for a repeatable game. In a benchmark or a tournament, the first seed.")
    parser.add_argument("--show", choices=DISPLAY_MODES, default="blind",
                        help="What a slip shows: nothing (blind, the default), a sigil, or the number (plain).")
    parser.add_argument("--plain", action="store_true", help="Same as --show plain.")
    parser.add_argument("--benchmark", type=positive_int, default=None, metavar="N",
                        help="No game: let the automatic players play N games each.")
    parser.add_argument("--tournament", type=positive_int, nargs="?", const=10, default=None, metavar="ROUNDS",
                        help="Play ROUNDS rounds (10 if omitted) and print the scorecard.")
    parser.add_argument("--agents-only", action="store_true", help="With --tournament: the automatic players only.")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> None:
    args = build_parser().parse_args(argv)
    board = BOARDS[args.board]()
    mode = "plain" if args.plain else args.show

    if args.benchmark is not None:
        base = args.seed if args.seed is not None else 0
        print(f"Benchmark on {board.name}: {args.benchmark} games each, seeds {base} to {base + args.benchmark - 1}.")
        for agent in get_agents_for_board(board):
            res = benchmark_agent(board, agent, trials=args.benchmark, base_seed=base)
            gave_up = f"  gave up={res.gave_up_rate * 100:.1f}%" if res.gave_up_rate else ""
            print(f"  {agent.name:<16} win={res.win_rate * 100:5.1f}%  avg_coins={res.average_coins:6.2f}{gave_up}"
                  f"  ({describe_agent(board, agent)})")
    elif args.tournament is not None:
        base = args.seed if args.seed is not None else random.SystemRandom().randrange(1, 10**9)
        tournament(board, args.tournament, base, mode, args.agents_only)
    else:
        play_interactive(board, seed=args.seed, mode=mode)


if __name__ == "__main__":
    main()
