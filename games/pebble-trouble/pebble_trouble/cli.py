"""Pebble Trouble at the terminal.

Version 2.3. The pebbles lie face down by default (``--show blind``), as the
sealed pebble rule of the paper requires. ``--show sigil`` shows a mark that
tells whether two values of a vertex are equal, and ``--show plain`` shows the
numbers. The tree diagram and the ``block`` command are Neon's.
"""
from __future__ import annotations

import argparse
import random
from typing import Dict, List, Optional, Sequence, Set, Tuple

from .agents import (
    Agent,
    RoadAgent,
    TreeAgent,
    benchmark_agent,
    evaluate_block,
    get_agents_for_board,
    plan_cost,
    plan_road,
    plan_tree,
    tree_blocks,
    tree_plan_cost,
    tree_plannable,
)
from .boards import BOARDS, Board, enchanted_forest_board
from .engine import DISPLAY_MODES, GameEngine, IllegalMoveError, Pebble, label_of
from .player import PlayerView

RULES = """\
The rules (Section 2 of the paper):
  * The library holds pebbles with numbers. It has no limit, and nothing in
    it is ever overwritten. The inputs start there.
  * Your memory has a few slots. One slot holds one pebble.
  * load     copy a pebble from the library into a free slot.
  * comp     work out a step whose premises are all in memory; the result takes
             a free slot. The inspector rolls a die in secret. On an error
             the result is one more than it should be (on the XOR forest the bit
             is flipped), and nobody tells you. On the classic board, the fuller
             the memory, the likelier the error.
  * insp     pay the inspector, who always tells the truth.
  * store    copy a pebble from memory into the library.
  * forget   empty a slot. Free.
  * submit   submit the stored output. This ends the game.
  * Pebbles lie face down. Only the inspector's word certifies a number.
  * A pebble is named by its vertex and the attempt that made it: D.2 is the
    second compute of D. A pebble is CERTIFIED if it is an input, or if its step
    was accepted and every pebble it was computed from is certified.
"""

HELP = """\
Commands (several on one line, separated by ';'):
  load <N>      (l)  copy the newest pebble of N from the library; 'load D.1' names one
  comp <N>      (c)  compute step N from its premises in memory
  insp <N>      (i)  ask the inspector about the pebble of N in memory
  store <N>     (s)  copy the pebble of N from memory into the library
  forget <N>    (f)  empty the slot of N (free)
  step <k>           path boards: k times, compute the next step and forget the one before
  block <N>     (b)  tree boards: compute the uncertified subtree below N into memory
  submit        (o)  submit a stored output: a certified one if there is one,
                     otherwise the newest; 'submit F.2' names one ('open' works too)
  library [N]        every pebble in the library, or every stored pebble of N
  prov <pebble>      provenance: the pebbles that a pebble was computed from, back to the inputs
  log [n]            the last n moves (10 if n is omitted)
  rules              the rules of the game
  help          (h)  this list
  quit          (q)  abandon the game
"""


# ------------------------------------------------------------------- rendering
def show_pebble(engine: GameEngine, pebble: Pebble, mode: str, with_status: bool = True) -> str:
    face = engine.format_value(pebble, mode)
    text = pebble.label + (f"={face}" if face else "")
    if with_status:
        text += f" ({engine.status(pebble.id)})"
    return text


def render_state(engine: GameEngine, mode: str) -> None:
    b = engine.board
    shelf: List[str] = []
    for node in b.all_nodes:
        for pebble in engine.library.get(node, []):
            shelf.append(show_pebble(engine, pebble, mode, with_status=pebble.version != 0))
    if len(shelf) > 10:
        shelf = shelf[: min(4, len(b.inputs))] + ["..."] + shelf[-5:] + ["('library' shows all)"]
    mem = ", ".join(show_pebble(engine, s, mode) for s in engine.memory.values()) or "(empty)"
    occ = len(engine.memory)
    if occ < b.capacity:
        rate = f"next compute fails with probability {engine.next_compute_error_rate() * 100:.1f}%"
    else:
        rate = "memory FULL"
    c = b.costs
    diag = b.diagram()
    if "\n" in diag:
        print(f"\nBoard:\n{diag}")
    else:
        print(f"\nBoard:   {diag}")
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
        what = label_of(rec.pebble) if rec.pebble else ""
        note = f"  {rec.note}" if rec.action in ("inspect", "submit", "give up") and rec.note else ""
        print(f"  {index + 1:>3}. {rec.action:<8} {what:<7} {rec.cost} coin(s), {rec.occupancy_after} slot(s) filled{note}")


# --------------------------------------------------------------------- autopsy
def autopsy_lines(engine: GameEngine) -> List[str]:
    """The game with the pebbles turned over: where the die failed and how an error traveled."""
    reveal = engine.reveal()
    truth = reveal.true_values
    pebbles = engine.pebbles
    stats = engine.stats

    def wrong(pebble_id) -> bool:
        return pebbles[pebble_id].value != truth[pebble_id[0]]

    lines = ["", f"--- Autopsy (seed {reveal.seed}) ---"]
    if stats.gave_up:
        outcome = "GAVE UP"
    else:
        outcome = "WIN (the goal was reached)" if stats.won else "BUST (wrong value submitted)"
    lines.append(f"Outcome: {outcome}")
    lines.append(f"Coins: {stats.coins}  |  Transfers: {stats.transfers}  |  Computes: {stats.computes}  |  "
                 f"Inspections: {stats.inspections} ({stats.rejections} rejected)")
    move_of = {rec.pebble: i + 1 for i, rec in enumerate(engine.history) if rec.action == "compute"}
    if reveal.errors:
        where = ", ".join(f"{label_of(s)} (move {move_of[s]})" for s in reveal.errors)
        lines.append(f"The die failed {len(reveal.errors)} time(s): {where}. "
                     f"The inspector exposed {stats.errors_caught} of them.")
    else:
        lines.append("The die never failed.")

    final = next((rec.pebble for rec in engine.history if rec.action == "submit"), None)
    if final is None:
        return lines
    out = final[0]
    lines.append(f"Your {label_of(final)} reads {pebbles[final].value}. The goal needs {out} = {truth[out]}.")
    if not wrong(final):
        return lines

    # Follow the wrong value back through the pebbles it was computed from.
    ancestry, stack = set(), [final]
    while stack:
        sid = stack.pop()
        if sid not in ancestry:
            ancestry.add(sid)
            stack.extend(pebbles[sid].premises)
    lines.append("How the wrong value reached the goal:")
    events: List[Tuple[str, int, str]] = []   # (kind, move, text)
    trap = False
    rejected_used = None
    for index, rec in enumerate(engine.history, 1):
        sid = rec.pebble
        if sid is None or sid not in ancestry or not wrong(sid):
            continue
        pebble, label, right = pebbles[sid], label_of(sid), truth[sid[0]]
        bad = [label_of(p) for p in pebble.premises if wrong(p)]
        if rec.action == "compute":
            if sid in reveal.errors:
                extra = f" Its premise {', '.join(bad)} was wrong as well." if bad else ""
                events.append(("error", index, f"the die failed at {label} (error rate {reveal.error_rates[sid]:.3f}). "
                               f"It reads {pebble.value}, and {sid[0]} is {right}.{extra}"))
            else:
                events.append(("inherit", index, f"{label} was computed without error from a wrong {', '.join(bad)}. "
                               f"It reads {pebble.value}, and {sid[0]} is {right}."))
        elif rec.action == "store":
            events.append(("store", index, f"{label} went into the library, {engine.status(sid)}."))
        elif rec.action == "load":
            events.append(("load", index, f"{label} came back from the library."))
        elif rec.action == "inspect" and rec.inspect_passed:
            trap = True
            events.append(("accept", index, f"the inspector accepted the step {label}. "
                           f"Its premise {', '.join(bad)} was never certified."))
        elif rec.action == "inspect":
            rejected_used = label
            events.append(("reject", index, f"the inspector rejected {label}, and it was used all the same."))
        elif rec.action == "submit":
            events.append(("submit", index, f"{label} = {pebble.value} was submitted. It was wrong."))
    # A long run of pebbles that only inherited the error becomes one line.
    i = 0
    while i < len(events):
        j = i
        while j < len(events) and events[j][0] == "inherit":
            j += 1
        if j - i >= 3:
            first = engine.history[events[i][1] - 1].pebble
            last = engine.history[events[j - 1][1] - 1].pebble
            lines.append(f"  Moves {events[i][1]} to {events[j - 1][1]}: {label_of(first)} to {label_of(last)} were each "
                         f"computed without error from the wrong pebble before it. {label_of(last)} reads "
                         f"{pebbles[last].value}, and {last[0]} is {truth[last[0]]}.")
            i = j
        else:
            lines.append(f"  Move {events[i][1]}: {events[i][2]}")
            i += 1
    if rejected_used:
        lines.append(f"Lesson: the inspector had rejected {rejected_used}. A rejected pebble is known to be wrong, "
                     "and so is everything computed from it.")
    elif trap:
        lines.append("Lesson: the inspector checks a step, not its premises. Only certified pebbles are safe to build on.")
    else:
        lines.append("Lesson: a pebble that was never certified was submitted.")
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
def parse_pebble_name(raw: str, node_map: Dict[str, str]) -> Tuple[str, Optional[int]]:
    """'d.2' -> ('D', 2); 'd' -> ('D', None)."""
    name, dot, version = raw.partition(".")
    node = node_map.get(name.lower(), name)
    if not dot:
        return node, None
    if not version.isdigit():
        raise IllegalMoveError(f"'{raw}' is not a pebble. Write a vertex, or a vertex and an attempt, as in D.2.")
    return node, int(version)


class CommandError(ValueError):
    """A line that is not a command. Nothing happens and nothing is charged."""


def positive_number(cmd: str, arg: Optional[str], default: int) -> int:
    if arg is None:
        return default
    if not arg.isdigit() or int(arg) < 1:
        raise CommandError(f"'{cmd}' takes a positive number, as in '{cmd} 3', not '{arg}'.")
    return int(arg)


def do_step(engine: GameEngine, count: int, mode: str) -> None:
    board = engine.board
    if not board.is_path():
        raise IllegalMoveError("'step' works on path boards only.")
    nodes = (next(iter(board.inputs)),) + board.steps
    held = [i for i, node in enumerate(nodes) if node in engine.memory]
    if not held:
        raise IllegalMoveError("Load a value first.")
    pos = max(held)
    if pos + 1 >= len(nodes):
        raise IllegalMoveError("The road ends here.")
    done = []
    try:
        for _ in range(count):
            if pos + 1 >= len(nodes):
                break
            pebble = engine.compute(nodes[pos + 1])
            engine.forget(nodes[pos])
            done.append(show_pebble(engine, pebble, mode, with_status=False))
            pos += 1
    finally:
        if done:
            print(f"Computed {', '.join(done)}.")


def do_block(engine: GameEngine, node: str, mode: str) -> None:
    """Tree boards: evaluate the uncertified subtree ending at `node` into memory."""
    board = engine.board
    if not board.is_tree() or board.verifier_type != "e2e":
        raise IllegalMoveError("'block' works on tree boards whose inspector checks values, such as the forest.")
    engine._validate_node(node)
    if node not in board.ops:
        raise IllegalMoveError(f"'{node}' is an input, not a step.")
    if engine.memory:
        raise IllegalMoveError("Empty memory first (use 'forget') before running 'block'.")

    children = board.step_children()
    block_nodes: Set[str] = set()
    stack = [node]
    while stack:
        curr = stack.pop()
        block_nodes.add(curr)
        for child in children[curr]:
            if engine.certified_record(child) is None:
                stack.append(child)

    start_idx = len(engine.history)
    evaluate_block(PlayerView(engine, mode), node, block_nodes)
    computed = [
        show_pebble(engine, engine.pebbles[rec.pebble], mode, with_status=False)
        for rec in engine.history[start_idx:]
        if rec.action == "compute" and rec.pebble is not None
    ]
    top = engine.memory[node]
    print(
        f"Computed block of {len(computed)} step(s): {', '.join(computed)}. "
        f"{show_pebble(engine, top, mode)} is in memory."
    )


def print_library(engine: GameEngine, node: Optional[str], mode: str) -> None:
    nodes = [node] if node else list(engine.board.all_nodes)
    shown = False
    for n in nodes:
        pebbles = engine.library.get(n, [])
        if pebbles:
            shown = True
            print(f"  {n}: " + ", ".join(show_pebble(engine, pebble, mode) for pebble in pebbles))
    if not shown:
        print(f"  The library has no pebble of {node}." if node else "  The library is empty.")


def print_provenance(engine: GameEngine, pebble: Pebble, mode: str) -> None:
    """The pebbles that `pebble` was computed from, back to the inputs. Each pebble is expanded once."""
    seen = set()
    stack = [(pebble.id, 0)]
    while stack:
        sid, depth = stack.pop()
        here = engine.pebbles[sid]
        again = sid in seen and here.premises
        print("  " + "    " * depth + ("from " if depth else "") + show_pebble(engine, here, mode)
              + (" (see above)" if again else ""))
        if not again:
            seen.add(sid)
            stack.extend((p, depth + 1) for p in reversed(here.premises))


ARITY = {  # command -> (least, most) number of words after it
    "h": (0, 0), "help": (0, 0), "rules": (0, 0), "q": (0, 0), "quit": (0, 0),
    "log": (0, 1), "step": (0, 1), "library": (0, 1), "lib": (0, 1),
    "o": (0, 1), "open": (0, 1), "submit": (0, 1),
    "b": (1, 1), "block": (1, 1),
    "prov": (1, 1), "provenance": (1, 1),
    "l": (1, 1), "load": (1, 1), "c": (1, 1), "comp": (1, 1), "compute": (1, 1),
    "s": (1, 1), "store": (1, 1), "f": (1, 1), "forget": (1, 1), "i": (1, 1), "insp": (1, 1), "inspect": (1, 1),
}


def run_command(engine: GameEngine, raw: str, node_map: Dict[str, str], mode: str) -> bool:
    """Carry out one command. Returns False if the player quits.

    A line that is not a command raises CommandError before anything happens.
    """
    parts = raw.split()
    cmd, args = parts[0].lower(), parts[1:]
    if cmd not in ARITY:
        raise CommandError(f"'{parts[0]}' is not a command. Type 'help' for the commands.")
    least, most = ARITY[cmd]
    if len(args) < least:
        raise CommandError(f"'{cmd}' needs a vertex or a pebble, as in '{cmd} D'.")
    if len(args) > most:
        raise CommandError(f"'{raw}' has too many words. '{cmd}' takes "
                           + ("nothing after it." if most == 0 else "one word after it."))
    arg = args[0] if args else None
    if cmd in ("h", "help"):
        print(HELP)
    elif cmd == "rules":
        print(RULES)
    elif cmd in ("q", "quit"):
        return False
    elif cmd == "log":
        print_log(engine, positive_number(cmd, arg, 10))
    elif cmd in ("library", "lib"):
        node = parse_pebble_name(arg, node_map)[0] if arg else None
        if node is not None:
            engine._validate_node(node)
        print_library(engine, node, mode)
    elif cmd in ("prov", "provenance"):
        node, version = parse_pebble_name(arg, node_map)
        engine._validate_node(node)
        if version is None:
            held = engine.memory.get(node) or (engine.library.get(node) or [None])[-1]
            if held is None:
                raise IllegalMoveError(f"There is no pebble of '{node}' in memory or in the library.")
            pebble = held
        elif (node, version) in engine.pebbles:
            pebble = engine.pebbles[(node, version)]
        else:
            raise IllegalMoveError(f"No pebble {label_of((node, version))} has been made.")
        print_provenance(engine, pebble, mode)
    elif cmd in ("o", "open", "submit"):
        node, version = parse_pebble_name(arg, node_map) if arg else (engine.board.output, None)
        if node != engine.board.output:
            raise IllegalMoveError(f"The goal is {engine.board.output}, not {node}.")
        pebble = engine.submit_candidate(version)
        print(f"Submitted {pebble.label} ({engine.status(pebble.id)}).")
        won = engine.submit(pebble.version)
        print("The goal is reached!" if won else "The goal is not reached.")
    elif cmd == "step":
        do_step(engine, positive_number(cmd, arg, 1), mode)
    elif cmd in ("b", "block"):
        node, version = parse_pebble_name(arg, node_map)
        if version is not None:
            raise IllegalMoveError(f"'block' takes a step vertex, such as {node}.")
        do_block(engine, node, mode)
    elif cmd in ("l", "load"):
        node, version = parse_pebble_name(arg, node_map)
        pebble = engine.load(node, version)
        print(f"Loaded {show_pebble(engine, pebble, mode)}.")
    else:
        node, version = parse_pebble_name(arg, node_map)
        if version is not None:
            raise IllegalMoveError(f"'{cmd}' takes a vertex, such as {node}. Memory holds one pebble of each vertex.")
        if cmd in ("c", "comp", "compute"):
            pebble = engine.compute(node)
            face = engine.format_value(pebble, mode)
            print(f"Computed {pebble.label}" + (f" = {face}." if face else ". The pebble lies face down."))
        elif cmd in ("s", "store"):
            print(f"Stored {engine.store(node).label}.")
        elif cmd in ("f", "forget"):
            print(f"Forgot {engine.forget(node).label}.")
        else:
            ok = engine.inspect(node)
            pebble = engine.memory[node]
            what = "the step" if engine.board.verifier_type == "local" else "the value"
            if ok:
                print(f"The inspector ACCEPTS {what} {pebble.label}. Status: {engine.status(pebble.id)}.")
            else:
                print(f"The inspector REJECTS {what} {pebble.label}.")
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
            except CommandError as exc:
                print(f"Not understood: {exc}")
                break  # the rest of the line is skipped
            except IllegalMoveError as exc:
                print(f"Illegal move: {exc}")
                break  # the rest of the line is skipped
    return engine


def play_interactive(board: Board, seed: Optional[int], mode: str) -> None:
    print(f"\n=== Pebble Trouble: {board.name} ===")
    print(board.description)
    print({"blind": "The pebbles lie face down (--show sigil or --show plain to change this).",
           "sigil": "Sigils: two pebbles of one vertex carry the same mark exactly when their numbers are equal.",
           "plain": "The pebbles lie face up. This is a table game with open pebbles, for practice."}[mode])
    print("The seed of the dice is shown after the game." if seed is None else f"The dice are those of seed {seed}.")
    print(HELP)
    engine = play_game(board, seed, mode)
    if engine is None:
        return
    print("\n".join(autopsy_lines(engine)))
    compare_against_ai(board, engine, get_agents_for_board(board))


# ------------------------------------------------------------------ tournament
def tournament(board: Board, rounds: int, base_seed: int, mode: str, agents_only: bool) -> None:
    """Rounds on the scorecard of Table 1: rank by goals reached, then by average coins."""
    agents = get_agents_for_board(board)
    card: Dict[str, List[Tuple[int, bool]]] = {agent.name: [] for agent in agents}
    if not agents_only:
        card = {"You": [], **card}
        print(f"\n=== Pebble Trouble tournament: {rounds} round{'s' if rounds > 1 else ''} on {board.name} ===")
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
            print(f"Round {r + 1}: {'goal reached' if engine.stats.won else 'goal missed'}, {engine.stats.coins} coins.")
        for agent in agents:
            st = agent.play(GameEngine(board, seed=seed))
            card[agent.name].append((st.coins, bool(st.won)))

    def key(name: str) -> Tuple[int, float]:
        rows = card[name]
        return (-sum(won for _, won in rows), sum(c for c, _ in rows) / rounds)

    ranking = sorted(card, key=key)
    which = f"seed {base_seed}" if rounds == 1 else f"seeds {base_seed} to {base_seed + rounds - 1}"
    print(f"\nScorecard: {rounds} round{'s' if rounds > 1 else ''} on {board.name}, {which}.")
    print("Coins spent in each round; '+' means the goal was reached, '-' that it was not.")
    head = f"{'rank':<5}{'player':<18}" + "".join(f"{r + 1:>5}" for r in range(rounds)) + f" |{'goals':>7}{'avg coins':>11}"
    print(head)
    print("-" * len(head))
    for rank, name in enumerate(ranking, 1):
        rows = card[name]
        cells = "".join(f"{f'{c}' + ('+' if won else '-'):>5}" for c, won in rows)
        print(f"{rank:<5}{name:<18}{cells} |{sum(w for _, w in rows):>7}{sum(c for c, _ in rows) / rounds:>11.1f}")
    print("Rank: by goals reached, then by average coins (Example 2.3 and Table 1 of the paper).")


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
    if isinstance(agent, TreeAgent):
        cut = agent.cut_for(board)
        blocks = tree_blocks(board, cut)
        sizes = tuple(sorted((len(m) for m in blocks.values()), reverse=True))
        cut_preview = ", ".join(cut) if len(cut) <= 8 else f"{len(cut)} steps"
        text = f"{agent.description} Cut: {cut_preview}. Blocks: {format_blocks(sizes)}."
        if tree_plannable(board):
            text += f" Expected {tree_plan_cost(cut, board):.2f} coins."
            if agent.name == "best-cut":
                others = plan_tree(board).optimal_plans - 1
                text += (" No other cut is as good." if others == 0 else
                         f" {others} other cut{'s are' if others > 1 else ' is'} equally good.")
        return text
    return agent.description


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="pebble_trouble", description="Play Pebble Trouble against automatic players.")
    parser.add_argument("--board", choices=list(BOARDS.keys()), default="classic", help="Board to play (default: classic).")
    parser.add_argument("--height", type=positive_int, default=None,
                        help="Tree height for --board forest or forest_xor (default: 3).")
    parser.add_argument("--seed", type=int, default=None,
                        help="Seed of the dice, for a repeatable game. In a benchmark or a tournament, the first seed.")
    parser.add_argument("--show", choices=DISPLAY_MODES, default="blind",
                        help="What a pebble shows: nothing (blind, the default), a sigil, or the number (plain).")
    parser.add_argument("--plain", action="store_true", help="Same as --show plain.")
    parser.add_argument("--benchmark", type=positive_int, default=None, metavar="N",
                        help="No game: let the automatic players play N games each.")
    parser.add_argument("--tournament", type=positive_int, nargs="?", const=10, default=None, metavar="ROUNDS",
                        help="Play ROUNDS rounds (10 if omitted) and print the scorecard.")
    parser.add_argument("--agents-only", action="store_true", help="With --tournament: the automatic players only.")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.height is not None:
        if args.board not in ("forest", "forest_xor"):
            parser.error("--height applies only to --board forest or --board forest_xor.")
        board = enchanted_forest_board(height=args.height, xor=(args.board == "forest_xor"))
    else:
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
