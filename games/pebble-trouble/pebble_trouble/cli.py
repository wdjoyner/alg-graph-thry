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
