"""Plant wrong claims in Episodes 2, 3 and 4's cues and make sure the checker catches each one.

    python test_cue_claims.py               # every planted error must be caught
    python test_cue_claims.py --episode 4   # one episode only
    python test_cue_claims.py --build       # also run check_outline.py on a copy with one planted error

Each case changes one claim in a copy of epN/cues.json (or one value in a copy
of math_objects.json) and plays the episode through cue_tools.simulate, the
same code check_outline.py runs.  The unchanged cues must give no errors; every
changed one must give at least one.  --build copies the series folder, plants
one wrong claim per episode and checks that check_outline.py exits with status 1.
"""
import copy
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from cue_tools import simulate, visual_name

HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


# (beat, visual name, phase or None, key, wrong value)
CUE_CASES = [
    ("s01.b01", "fly_to_minimog", "fly", "rows", [[6, 3, 0, 9], [5, 2, 7, 10], [4, 1, 11, 8]]),
    ("s02.b01", "clock_mod:3", "add", "shows", [2, 2, 0]),
    ("s02.b02", "recap_montage:kitten_wrap", "sums", "row_plus_column", [0, 0, 1]),
    ("s02.b02", "recap_montage:kitten_wrap", "grid", "cell_points", [6, 4, 8]),
    ("s03.b01", "assemble_codeword:slots", "slots", "slots", ["a", "b", "a+b", "a+2b"]),
    ("s03.b02", "assemble_codeword:a1_b1", "fill", "word", [1, 1, 2, 1]),
    ("s03.b02", "assemble_codeword:a1_b1", "fill", "last_before_wrap", 2),
    ("s03.b03", "assemble_codeword:all", None, "size", 8),
    ("s03.b04", "highlight:two_coordinates", "filter", "words", [[1, 1, 2, 0], [1, 1, 0, 2]]),
    ("s03.b04", "reveal_count:pairs_6", None, "distinct", [9, 9, 9, 9, 9, 8]),
    ("s04.b01", "highlight:column_one", None, "reading", 2),
    ("s04.b02", "highlight:column_two", None, "reading", 0),
    ("s04.b02", "write_along:odd_man_out", None, "to", 6),
    ("s04.b03", "highlight:column_wild", "full", "reading", 1),
    ("s04.b05", "highlight:column_counts", "shuffle", "orders", [[0, 1, 2, 3], [2, 2, 3, 1]]),
    ("s04.b05", "highlight:column_counts", "why", "hexads", 1),
    ("s04.b05", "highlight:column_counts", "why", "hands", 215),
    ("s05.b01", "highlight:hand_in_grid", "cards", "counts", [2, 1, 1, 2]),
    ("s05.b01", "highlight:hand_in_grid", "read", "readings", [1, 1, 2, 0]),
    ("s05.b01", "highlight:hand_in_grid", "cards", "hexad", True),
    ("s05.b02", "assemble_codeword:forced", None, "word", [1, 1, 0, 2]),
    ("s05.b02", "highlight:mismatch", None, "at", [2]),
    ("s05.b02", "highlight:mismatch", None, "word_rows", [1]),
    ("s05.b03", "highlight:hand_in_grid", "cards", "counts", [3, 3, 0, 1]),
    ("s05.b03", "highlight:hand_in_grid", "read", "passes", False),
    ("s05.b04", "highlight:hand_in_grid", "cards", "counts", [3, 1, 0, 2]),
    ("s05.b04", "highlight:column_counts", None, "forbidden", False),
    ("s05.b04", "highlight:column_counts", None, "words", []),
    ("s06.b01", "highlight:fix_column", None, "out", 7),
    ("s06.b01", "highlight:fix_column", None, "in", 10),
    ("s06.b01", "card_exchange:11_9", None, "hexad", False),
    ("s06.b01", "card_exchange:11_9", None, "readings", [1, 1, 2, 2]),
    ("s06.b02", "card_exchange:repairs", "all", "swaps", 35),
    ("s06.b02", "card_exchange:repairs", "all", "repairs", [[0, 1], [2, 10], [4, 3], [6, 8], [7, 5], [10, 9]]),
    ("s06.b02", "card_exchange:repairs", "up", "totals", [31, 38, 33]),
    ("s06.b02", "card_exchange:repairs", "down", "repairs", [[4, 3], [7, 5]]),
    ("s06.b03", "highlight:7_5", None, "readings", [None, 1, 2, 2]),
    ("s06.b03", "assemble_codeword:fits", None, "word", [2, 1, 0, 1]),
    ("s06.b03", "reveal_count:three_of_fourteen", None, "legal_moves", 13),
]

# Episode 2: Sophie's board (cue_tools.Board)
CUE_CASES_2 = [
    ("s02.b01", "highlight:lines", None, "line_size", 4),
    ("s02.b02", "summon_completion:fano_1_4", "complete", "completes", [3]),
    ("s02.b03", "summon_completion:fano_4_5", "complete", "completes", [7]),
    ("s03.b01", "reveal_count:s_2_3_7", None, "v", 8),
    ("s03.b03", "reveal_count:792_over_6", "blocks", "blocks", 131),
    ("s04.b01", "clock_mod:11", "add_one", "shows", [10, 1, 1]),
    ("s04.b02", "highlight:seed", None, "points", [0, 1, 3, 4, 5, 8]),
    ("s04.b03", "point_ring:translate", None, "result", [1, 2, 4, 5, 6, 9]),
    ("s04.b03", "point_ring:invert", None, "result", [0, 2, 6, 7, 8, 10]),
    ("s04.b04", "reveal_count:orbit_132", None, "total", 131),
    ("s04.b05", "reveal_count:fives_792", None, "each_once", False),
    ("s04.b05", "summon_completion:ring_five", "complete", "completes", [6]),
    ("s05.b02", "highlight:repeats", None, "copies", 2),
    ("s05.b04", "highlight:modular_diagonal", None, "points", [4, 6, 8]),
    ("s05.b04", "clock_mod:3", None, "shows", [2, 1, 1]),
    ("s05.b05", "highlight:cross", None, "j", 1),                    # the slanted cross, other diagonal
    ("s05.b05", "highlight:square", None, "points", [3, 7, 8, 9]),
    ("s06.b03", "highlight:family_cross", None, "slanted", 8),
    ("s06.b03", "highlight:family_cross", None, "count", 18),
    ("s06.b05", "reveal_count:12_12_54_54", "sum", "total", 133),
    ("s07.b02", "highlight:ep1_hands", None, "family", 2),
]

OBJECT_CASES_2 = [
    ("fano", "completions.1,4", 3),
    ("seed:Q", "points.5", 8),
    ("ring:projective", "translate_seed.0", 0),
    ("orbit:Q", "layers.3", 6),
    ("count:design", "five_subsets", 793),
]

# Episode 4: Euler's graph (cue_tools.Graph)
CUE_CASES_4 = [
    ("s01.b01", "graph_grow:dot", "cards", "total", 31),
    ("s01.b02", "graph_grow:edge", "swap", "total", 27),
    ("s01.b02", "graph_grow:edge", "join", "shared", 4),
    ("s01.b03", "graph_grow:example", "outs", "outs", [0, 2, 4, 6, 7, 10]),
    ("s01.b03", "graph_grow:example", "ins", "ins", [1, 3, 5, 8, 9, 11]),
    ("s01.b03", "graph_grow:example", "edges", "rows_running", [6, 12, 18, 24, 30, 35]),
    ("s01.b03", "reveal_count:6_times_6", None, "product", 30),
    ("s01.b03", "reveal_count:6_times_6", "degree", "every_hand", False),
    ("s01.b04", "graph_grow:all", None, "vertices", 792),
    ("s01.b04", "graph_grow:all", None, "block", [42, 22]),
    ("s01.b04", "reveal_count:edges", None, "edges", 33264),
    ("s02.b01", "color_classes", "hexads", "gold", 131),
    ("s02.b02", "summon_completion:five_cards", "complete", "completes", [6, 7]),
    ("s02.b02", "summon_completion:five_cards", "complete", "hexads_through", 2),
    ("s02.b03", "highlight:independent", "check", "joined", 1),
    ("s02.b03", "highlight:independent", "check", "pairs", 8645),
    ("s04.b01", "summon_completion:drop_one", None, "completes", {"0": 3}),
    ("s04.b01", "summon_completion:drop_one", None, "gold_neighbors", 5),
    ("s04.b02", "highlight:one_per_row_and_column", "clash", "shared", [1, 4, 6, 7, 10]),
    ("s04.b02", "highlight:one_per_row_and_column", "clash", "second_is_hexad", True),
    ("s04.b03", "color_classes", "discs", "blue", 791),
    ("s04.b03", "write_along:quotient_arrows", "arrows", "arrows", {"gold_gold": 0, "gold_blue": 36, "blue_gold": 5, "blue_blue": 31}),
    ("s04.b03", "write_along:quotient_arrows", "matrix", "matrix", [[0, 36], [30, 6]]),
    ("s04.b03", "write_along:quotient_arrows", "sums", "row_sums", [36, 35]),
    ("s05.b01", "morph_layout:by_total", None, "tallest", 55),
    ("s05.b01", "morph_layout:by_total", None, "lowest", 21),
    ("s05.b02", "orient_edges", "arrows", "down", 14),
    ("s05.b02", "orient_edges", "arrows", "up", 22),
    ("s05.b03", "prune", None, "legal", 894),
    ("s05.b03", "prune", None, "lost_arrows", [[11, 1], [11, 3]]),
    ("s05.b04", "highlight:downhill_path", None, "totals", [30, 28, 24, 20]),
    ("s05.b05", "highlight:bottom_up", None, "losing", 12),
    ("s06.b01", "highlight:bottom_up", "sweep", "losing_so_far", 133),
    ("s06.b01", "highlight:bottom_up", "sweep", "winning", 752),
    ("s06.b01", "color_classes", "rings", "rings_match_red", False),
    ("s06.b02", "highlight:kernel", "arrows", "arrows_inside", 1),
    ("s06.b03", "highlight:repair_path", None, "in_kernel", [False, True, True, True]),
    ("s06.b04", "line_up:1to6_and_complement", "hexads", "hexads", [True, False]),
    ("s07.b01", "recap_montage:worked_game", None, "total", 29),
    ("s07.b02", "highlight:hexads_glow", None, "hexad", False),
    ("s08.b01", "probability_bar", "redeal", "deals", 905),
    ("s08.b01", "probability_bar", "split", "gold", 132),
    ("s08.b01", "probability_bar", "fraction", "fraction", "773/905"),
    ("s08.b01", "probability_bar", "fraction", "percent", 86.5),
    ("s08.b02", "line_up:eleven_21_hands", None, "count", 10),
    ("s09.b01", "morph_layout:finale", "kitten", "kitten_family", 2),
    ("s09.b01", "morph_layout:finale", "minimog", "word", [2, 1, 0, 1]),
]

# Moves of the replayed game that break the rules or the story: each must be caught.
MOVE_CASES_4 = [
    ("s07.b02", "highlight:hexads_glow", 0, "move", [7, 4]),     # not Episode 1's first move
    ("s07.b02", "highlight:hexads_glow", 1, "move", [11, 1]),    # below 21: illegal
]

# (object, dotted path, wrong value): a stale or hand-edited math_objects.json
OBJECT_CASES_4 = [
    ("count:johnson", "edges", 16631),
    ("count:johnson", "quotient", [[0, 36], [6, 31]]),
    ("graph:example", "drop_one.4", 5),
    ("graph:game", "running_losing.3", 14),
    ("graph:game", "lowest_total", 16),
    ("deal:redeal", "first_player_loses", 132),
    ("structure:one_hand", "kitten_family", 2),
]

# (object, dotted path, wrong value): a stale or hand-edited math_objects.json
OBJECT_CASES = [
    ("minimog", "rows.0.0", 3),
    ("tetracode", "word_a1_b1", [1, 1, 2, 1]),
    ("hand:example", "odd_man_out", [1, 1, 2, 0]),
    ("test:example", "forced_word", [1, 1, 0, 2]),
    ("moves:example_to_hexads", "down", [[4, 3], [7, 5]]),
    ("count:forbidden", "hexads", 3),
]


def find(cues, beat, name, phase, nth=0, key=None):
    found = []
    for s in cues["beats"][beat]:
        for v in list(s.get("do", [])) + list(s.get("with", [])):
            if isinstance(v, dict) and visual_name(v) == name and (phase is None or v.get("phase") == phase) \
                    and (key is None or key in v):
                found.append(v)
    if len(found) > nth:
        return found[nth]
    raise KeyError((beat, name, phase))


def set_path(obj, path, value):
    keys = path.split(".")
    for k in keys[:-1]:
        obj = obj[int(k)] if isinstance(obj, list) else obj[k]
    last = keys[-1]
    if isinstance(obj, list):
        obj[int(last)] = value
    else:
        obj[last] = value


def run(cues, objects, n=3):
    outline = load(f"ep{n}/outline.json")
    cast = load("cast.json")["characters"]
    reactions = {k for k in cues.get("reactions", {}) if not k.startswith("_")}
    return simulate(outline, cues, objects, cast, reactions)


EPISODES = {2: (CUE_CASES_2, [], OBJECT_CASES_2, ("s04.b03", "point_ring:translate", None, "result", [1, 2, 4, 5, 6, 9])),
            3: (CUE_CASES, [], OBJECT_CASES, ("s05.b02", "assemble_codeword:forced", None, "word", [1, 1, 0, 2])),
            4: (CUE_CASES_4, MOVE_CASES_4, OBJECT_CASES_4, ("s08.b01", "probability_bar", "fraction", "fraction", "774/894"))}


def check_episode(n, missed):
    cue_cases, move_cases, object_cases, _ = EPISODES[n]
    cues = load(f"ep{n}/cues.json")
    objects = load("math_objects.json")["objects"]
    base = run(cues, objects, n)
    if base:
        sys.exit(f"ep{n}: the unchanged cues give errors:\n  " + "\n  ".join(base))
    count = 0
    for beat, name, phase, key, wrong in cue_cases:
        c = copy.deepcopy(cues)
        v = find(c, beat, name, phase, key=key)
        v[key] = wrong
        errs = run(c, objects, n)
        print(f"{'caught' if errs else 'MISSED'}  ep{n} cue {beat} {name}{'/' + phase if phase else ''} {key}={wrong!r}"
              + (f"\n          {errs[0]}" if errs else ""))
        if not errs:
            missed.append((n, beat, name, key))
        count += 1
    for beat, name, nth, key, wrong in move_cases:
        c = copy.deepcopy(cues)
        find(c, beat, name, None, nth)[key] = wrong
        errs = run(c, objects, n)
        print(f"{'caught' if errs else 'MISSED'}  ep{n} cue {beat} {name} (#{nth + 1}) {key}={wrong!r}"
              + (f"\n          {errs[0]}" if errs else ""))
        if not errs:
            missed.append((n, beat, name, key))
        count += 1
    for ref, path, wrong in object_cases:
        o = copy.deepcopy(objects)
        set_path(o[ref], path, wrong)
        errs = run(cues, o, n)
        print(f"{'caught' if errs else 'MISSED'}  ep{n} math_objects.json {ref}.{path}={wrong!r}"
              + (f"\n          {errs[0]}" if errs else ""))
        if not errs:
            missed.append((n, ref, path))
        count += 1
    return count


def check_build(n, missed):
    beat, name, phase, key, wrong = EPISODES[n][3]
    cues = load(f"ep{n}/cues.json")
    with tempfile.TemporaryDirectory() as tmp:
        dst = Path(tmp) / "animation" / "series"
        shutil.copytree(HERE, dst, ignore=shutil.ignore_patterns("__pycache__"))
        c = copy.deepcopy(cues)
        find(c, beat, name, phase)[key] = wrong
        (dst / f"ep{n}" / "cues.json").write_text(json.dumps(c, indent=1))
        r = subprocess.run([sys.executable, "check_outline.py"], cwd=dst, capture_output=True, text=True)
        caught = r.returncode == 1 and name in r.stdout
        print(f"{'caught' if caught else 'MISSED'}  check_outline.py on a copy with a wrong ep{n} {name} {key}: exit {r.returncode}")
        if not caught:
            missed.append(f"check_outline.py ep{n}")


def main():
    eps = [int(sys.argv[sys.argv.index("--episode") + 1])] if "--episode" in sys.argv else sorted(EPISODES)
    missed, n = [], 0
    for ep in eps:
        n += check_episode(ep, missed)
    if "--build" in sys.argv:
        for ep in eps:
            check_build(ep, missed)
            n += 1
    print(f"{n - len(missed)} of {n} planted errors caught")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
