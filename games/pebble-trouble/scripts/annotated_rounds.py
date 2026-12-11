"""Produce Section 11 of the tabletop rulebook, "Three winning rounds, move by move".

Run from the folder games/pebble-trouble:

    python3 scripts/annotated_rounds.py            # print the LaTeX of the section
    python3 scripts/annotated_rounds.py --check    # compare it with the rulebook

The three rounds are real play on the classic board. The comments are written
below, by hand. Everything else comes from the engine: the positions, the
coins, the inspector's answers, the rolls behind the screen, and the list of
legal moves in each position. The script stops if a comment says something
that the engine does not do, or if the options named at a move are not
exactly the legal moves of the position. ("Give up" is always legal and is
not listed.)

The rulebook and the program use the same words: pebbler, pebble, goal and
Submit, which the program types as submit.

The section sits in docs/rules-of-the-pebble-trouble-game.tex between the two
lines that begin "% BEGIN annotated rounds" and "% END annotated rounds".
"""
from __future__ import annotations

import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

from pebble_trouble import boards  # noqa: E402
from pebble_trouble.engine import GameEngine, IllegalMoveError  # noqa: E402

RULEBOOK = os.path.join(HERE, "..", "docs", "rules-of-the-pebble-trouble-game.tex")
BEGIN, END = "% BEGIN annotated rounds", "% END annotated rounds"

WORDS = {"load": "Load", "comp": "Compute", "insp": "Inspect", "store": "Store", "forget": "Forget"}
ALL_MOVES = [f"{w} {n}" for w in WORDS for n in "ABCDEF"] + ["submit"]

# Comments that are used at more than one move.
FINISHED = "a coin for a pebble that is finished."
NOT_NEEDED = "a coin that is never needed."
ASKED = "2 coins for an answer already given."
LOSES = "loses a certified pebble."
RELOAD = "a needed pebble would have to be loaded again."
JUST_MADE = "throws away the pebble just made."

SEED_GOOD, SEED_TRAP = 18, 30

ROUND_1 = "load A, load B, comp D, insp D, store D, forget A, forget D, load C, comp E, insp E, " \
          "forget B, forget C, load D, comp F, insp F, store F, submit"
ROUND_2 = "load A, load B, comp D, insp D, forget D, comp D, insp D, store D, forget A, forget D, load C, " \
          "comp E, insp E, forget B, forget C, load D, comp F, insp F, store F, submit"
ROUND_3 = "load A, load B, comp D, insp D, forget A, load C, comp E, insp E, forget B, forget C, " \
          "comp F, insp F, store F, submit"

# Each note: mark, reason, extra words behind the screen, and the other options
# as (moves, comment) pairs. "says" is the inspector's answer, where there is one.
NOTES_1 = {
    1: dict(why="Memory is empty, so nothing can be computed yet. $D$ needs $A$ and $B$; $E$ needs $B$ and $C$. "
                "This pebbler starts with $D$.",
            others=[("load B, load C", "just as good. Starting with $E$ costs the same in the end.")]),
    2: dict(why="Now both needed pebbles of $D$ are in memory.",
            others=[("load C", "$A$ and $C$ compute nothing together. $B$ would still be needed, and then either "
                               "the first calculation has four occupied slots, or a pebble is forgotten and paid for again."),
                    ("forget A", "throws away the coin just paid.")]),
    3: dict(why="Three occupied slots, counting the new pebble. The chance of a mistake is 1 in 6, the lowest there is. "
                "The inspector says only ``You made D.1.''",
            others=[("load C", "then $D$ would be computed with four occupied slots, and the chance would be "
                               "1 in 2 (Example 2 of Section~6)."),
                    ("forget A, forget B", RELOAD)]),
    4: dict(mark="!", says=True,
            why="$A$ and $B$ are in memory right now, so this is the cheapest moment to check \\peb{D.1}. Later "
                "they would have to be loaded again, for 2 more coins. The inspector says ``Accepted.'' "
                "$A$ and $B$ are trusted, so \\peb{D.1} is certified.",
            others=[("store D", "the trap of Section~8. It costs a coin to save a pebble that is wrong 1 time in 6."),
                    ("load C", "memory would be full, and nothing could be computed."),
                    ("forget A, forget B", "then \\peb{D.1} could not be inspected."),
                    ("forget D", JUST_MADE)]),
    5: dict(mark="!",
            why="$D$ must leave memory, so that $E$ can be computed with three occupied slots, and it must come back "
                "for $F$. Storing it now and loading it later costs 2 coins. On average that is cheaper than "
                "leaving it in memory: Round~3 shows the gamble.",
            others=[("insp D", ASKED),
                    ("forget D", "loses a certified pebble. A new one costs at least 3 coins."),
                    ("load C", "possible, but the same choice comes next, to store $D$ or to gamble."),
                    ("forget A", "fine, because $A$ is finished. It is the next move."),
                    ("forget B", "$B$ is needed for $E$, and would cost a coin to load again.")]),
    6: dict(why="$A$ is finished: only $D$ needs it, and $D$ is certified and stored. Forgetting is free.",
            others=[("forget D", "fine. It is the next move."),
                    ("load C", "fine, if $D$ is forgotten before $E$ is computed."),
                    ("forget B", "$B$ is needed for $E$."),
                    ("insp D", ASKED)]),
    7: dict(why="\\peb{D.1} is safe in the library, so the copy in memory can go. Now $E$ will be computed with "
                "three occupied slots.",
            others=[("load C", "keeps $D$ in memory while $E$ is computed, with four occupied slots. This is Round~3."),
                    ("load A", FINISHED),
                    ("forget B", "$B$ is needed for $E$.")]),
    8: dict(why="$E$ needs $B$ and $C$. $B$ never left memory, so it was paid for only once.",
            others=[("load D", "too early. With $D$ back in memory, $E$ would be computed with four occupied slots."),
                    ("load A", FINISHED),
                    ("forget B", "$B$ is needed for $E$.")]),
    9: dict(why="Three occupied slots again: 1 chance in 6.",
            others=[("load A, load D", "a fourth occupied slot, and the chance becomes 1 in 2."),
                    ("forget B, forget C", RELOAD)]),
    10: dict(mark="!", says=True,
             why="The reasoning of move 4: $B$ and $C$ are in memory now. The inspector says ``Accepted,'' and "
                 "\\peb{E.1} is certified.",
             others=[("store E", "a coin that is never needed, because $E$ can stay in memory until $F$ is computed."),
                     ("load D", "possible, but nothing is gained. $E$ must still be inspected while $B$ and $C$ are here."),
                     ("load A", FINISHED),
                     ("forget B, forget C", "then \\peb{E.1} could not be inspected."),
                     ("forget E", JUST_MADE)]),
    11: dict(why="$B$ and $C$ are finished. Both must go before $F$ is computed, so that $F$ has three occupied "
                 "slots. The order does not matter.",
             others=[("forget C", "just as good. It is the next move."),
                     ("load D", "fine, if $B$ and $C$ are forgotten before $F$ is computed."),
                     ("store E", NOT_NEEDED),
                     ("insp E", ASKED),
                     ("load A", FINISHED),
                     ("forget E", LOSES)]),
    12: dict(why="Memory now holds only the certified \\peb{E.1}.",
             others=[("load D", "fine, if $C$ is forgotten before $F$ is computed."),
                     ("load A, load B", FINISHED),
                     ("store E", NOT_NEEDED),
                     ("forget E", LOSES)]),
    13: dict(why="The certified \\peb{D.1} comes back for one coin, with no new roll of the die. This is what the "
                 "store at move 5 bought.",
             others=[("load A, load B, load C", FINISHED),
                     ("store E", NOT_NEEDED),
                     ("forget E", LOSES)]),
    14: dict(why="Both needed pebbles are certified, and there are three occupied slots.",
             screen="At four occupied slots a 3 would have been a mistake.",
             others=[("load A, load B, load C", "a coin for a fourth occupied slot."),
                     ("store E", NOT_NEEDED),
                     ("forget D, forget E", "a needed pebble would be lost, or would have to be loaded again.")]),
    15: dict(mark="!", says=True,
             why="There is only one submission, and an unchecked \\peb{F.1} is wrong 1 time in 6. The "
                 "inspector says ``Accepted,'' and \\peb{F.1} is certified, because \\peb{D.1} and \\peb{E.1} are. "
                 "Had the answer been ``Rejected,'' the reply is to forget $F$ and compute it again, at 3 coins a "
                 "try: $D$ and $E$ are certified and still in memory.",
             others=[("store F", "and then Submit is 2 coins cheaper, and it loses 1 round in 6. Wins come first."),
                     ("forget D, forget E", "then \\peb{F.1} could not be inspected."),
                     ("forget F", JUST_MADE),
                     ("load A, load B, load C", FINISHED),
                     ("store E", NOT_NEEDED)]),
    16: dict(why="Only a pebble in the library can be submitted, never one in memory. This coin cannot be saved.",
             others=[("insp F", ASKED),
                     ("forget F", "loses the certified pebble before it is stored."),
                     ("forget D, forget E", "free and harmless, but nothing is gained."),
                     ("load A, load B, load C", FINISHED),
                     ("store E", NOT_NEEDED)]),
    17: dict(mark="!",
             why="The library holds a certified $F$. Nothing can make it better, and every other move with a "
                 "price only raises the score. The answer is 17, and the goal is reached for 15 coins. That is the least this plan can cost: "
                 "3 loads of starting pebbles, 3 computes, 3 inspections, a store and a load for $D$, and a store for $F$.",
             others=[("load A, load B, load C, insp F, store E", "coins for nothing."),
                     ("forget D, forget E, forget F", "free, and pointless.")]),
}

NOTES_2 = {
    4: dict(mark="!", says=False,
            why="The move that saves the round. In Section~8 the pebbler stored this very pebble without asking, and "
                "lost the round. Here the inspector says ``Rejected.''",
            others=[("store D", "the trap of Section~8."),
                    ("load C", "memory would be full, and nothing could be computed."),
                    ("forget A, forget B", "then \\peb{D.1} could not be inspected."),
                    ("forget D", "throws away a pebble that might have been right.")]),
    5: dict(why="\\peb{D.1} is known to be wrong. Memory cannot hold two pebbles for $D$, so it must go before a "
                "new one is made.",
            others=[("store D", "a coin to save a pebble that is known to be wrong."),
                    ("insp D", "2 coins for the same answer. The inspector never makes a mistake."),
                    ("load C", "keeps the wrong pebble and fills memory. Every $F$ made from \\peb{D.1} is wrong."),
                    ("forget A, forget B", "they are needed at once, for the second try.")]),
    6: dict(why="$A$ and $B$ never left memory, so the second try costs only the compute. The die has no memory "
                "either: the chance of a mistake is again 1 in 6.",
            others=[("load C", "then $D$ would be computed with four occupied slots."),
                    ("forget A, forget B", RELOAD)]),
    7: dict(mark="!", says=True,
            why="A new try needs its own inspection: the rejection of \\peb{D.1} says nothing about \\peb{D.2}. "
                "The inspector says ``Accepted,'' and \\peb{D.2} is certified.",
            others=[("store D", "a coin to save a pebble that is wrong 1 time in 6."),
                    ("load C", "memory would be full, and nothing could be computed."),
                    ("forget A, forget B", "then \\peb{D.2} could not be inspected."),
                    ("forget D", JUST_MADE)]),
}

NOTES_3 = {
    5: dict(why="Here the pebbler leaves the plan. $D$ is not stored: it will stay in memory while $E$ is computed. "
                "That saves the coin for storing $D$ and the coin for loading it back.",
            others=[("store D", "the plan of Round~1."),
                    ("load C", "fine. It is the next move."),
                    ("forget B", "$B$ is needed for $E$."),
                    ("forget D", LOSES),
                    ("insp D", ASKED)]),
    6: dict(why="The needed pebbles of $E$ are in memory, and so is $D$.",
            others=[("store D", "still possible. Store $D$, forget it, and Round~1 is back."),
                    ("load A", FINISHED),
                    ("forget B", "$B$ is needed for $E$."),
                    ("forget D", LOSES)]),
    7: dict(mark="?!",
            why="Four occupied slots: a mistake on a roll of 1, 2 or 3. Count the cost. A try at $E$ with its "
                "inspection is 3 coins. At four occupied slots a try works half the time, so $E$ costs 6 coins on "
                "average. In Round~1 it costs 2 coins for the store and the load of $D$, and 3.6 for tries that work "
                "5 times in 6: 5.6 on average. The gamble is the worse bet, by a little.",
            screen="A 4 is safe by one pip.",
            others=[("store D", "the last moment to switch before this particular crowded computation."),
                    ("forget D", "$E$ would have three occupied slots, but a certified pebble is lost."),
                    ("load A", "fills memory, and then nothing can be computed."),
                    ("forget B, forget C", RELOAD)]),
    8: dict(mark="!", says=True,
            why="A pebble made with four occupied slots is wrong half the time, so nobody should build on it "
                "unchecked. The inspector says ``Accepted.'' Had the answer been ``Rejected,'' the better reply is to "
                "stop gambling: store $D$, forget $D$ and $E$, and compute $E$ again with three occupied slots. "
                "The sums are those of move 7: 5.6 coins against 6.",
            others=[("store D", "a coin that is needed only if $E$ is rejected. Ask first."),
                    ("store E", NOT_NEEDED),
                    ("forget B, forget C", "then \\peb{E.1} could not be inspected."),
                    ("forget D", LOSES),
                    ("forget E", JUST_MADE)]),
    9: dict(why="$B$ and $C$ are finished.",
            others=[("forget C", "just as good. It is the next move."),
                    ("insp E", ASKED),
                    ("store D, store E", "a coin that is never needed, because both stay in memory for $F$."),
                    ("forget D, forget E", LOSES)]),
    10: dict(mark="!",
             why="The move that is easy to miss. $F$ can already be computed, because $D$ and $E$ are in memory. "
                 "But with $C$ still there, $F$ would have four occupied slots. One free move brings the chance of "
                 "a mistake from 1 in 2 back to 1 in 6.",
             others=[("comp F", "four occupied slots. The roll for $F$ is going to be a 3, which is a mistake "
                                "at four occupied slots."),
                     ("load A, load B", FINISHED),
                     ("store D, store E", NOT_NEEDED),
                     ("forget D, forget E", LOSES)]),
    11: dict(why="Three occupied slots.",
             others=[("load A, load B, load C", "a coin for a fourth occupied slot."),
                     ("store D, store E", NOT_NEEDED),
                     ("forget D, forget E", LOSES)]),
    12: dict(mark="!", says=True,
             why="As in Round~1: there is only one submission, so ask first. The inspector says ``Accepted,'' and "
                 "\\peb{F.1} is certified.",
             others=[("store F", "and then Submit is 2 coins cheaper, and it loses 1 round in 6."),
                     ("forget D, forget E", "then \\peb{F.1} could not be inspected."),
                     ("forget F", JUST_MADE),
                     ("load A, load B, load C", FINISHED),
                     ("store D, store E", NOT_NEEDED)]),
    13: dict(why="Only a pebble in the library can be submitted.",
             others=[("insp F", ASKED),
                     ("forget F", "loses the certified pebble before it is stored."),
                     ("forget D, forget E", "free and harmless, but nothing is gained."),
                     ("load A, load B, load C", FINISHED),
                     ("store D, store E", NOT_NEEDED)]),
    14: dict(mark="!",
             why="The goal is reached for 13 coins, 2 fewer than Round~1 with the very same dice. No certified win can "
                 "cost less: 3 loads, 3 computes, 3 inspections, and the store for $F$.",
             others=[("load A, load B, load C, insp F, store D, store E", "coins for nothing."),
                     ("forget D, forget E, forget F", "free, and pointless.")]),
}


def fail(message: str) -> None:
    raise SystemExit("annotated_rounds.py: " + message)


def do(engine: GameEngine, command: str):
    word, _, node = command.partition(" ")
    if word == "submit":
        return engine.submit()
    return {"load": engine.load, "comp": engine.compute, "insp": engine.inspect,
            "store": engine.store, "forget": engine.forget}[word](node)


def legal_moves(seed: int, played: list) -> set:
    """Every legal move after the moves in `played`, found by replaying the round."""
    found = set()
    for candidate in ALL_MOVES:
        engine = GameEngine(boards.classic_board(), seed=seed)
        for command in played:
            do(engine, command)
        try:
            do(engine, candidate)
            found.add(candidate)
        except IllegalMoveError:
            pass
    return found


def name(command: str) -> str:
    word, _, node = command.partition(" ")
    return "Submit" if word == "submit" else f"{WORDS[word]} {node}"


def tex_pebble(label: str) -> str:
    return f"\\peb{{{label}}}" if "." in label else f"${label}$"


def join_names(commands: list) -> str:
    names = [f"\\op{{{name(c)}}}" for c in commands]
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + " or " + names[-1]


def play(seed: int, script: str) -> list:
    """Replay a round. One record for each move."""
    engine = GameEngine(boards.classic_board(), seed=seed)
    records, played = [], []
    for number, command in enumerate(script.split(", "), 1):
        options = legal_moves(seed, played)
        if command not in options:
            fail(f"move {number} ({command}) is not legal")
        word = command.partition(" ")[0]
        slots_before = len(engine.memory)
        result = do(engine, command)
        played.append(command)
        records.append(dict(number=number, command=command, options=options, word=word, result=result,
                            pebble=result if word == "comp" else None, occupied=slots_before + 1,
                            memory=[s.label for s in engine.memory.values()], coins=engine.stats.coins))
    reveal = engine.reveal()
    true = reveal.true_values
    for record in records:
        if record["pebble"] is not None:
            pebble = record["pebble"]
            record["face"] = int(6 * reveal.rolls[pebble.id]) + 1
            record["mistake"] = pebble.id in reveal.errors
            record["value"] = pebble.value
            record["label"] = pebble.label
            # The die of the rulebook: a mistake on 1 at three occupied slots, on 1, 2, 3 at four.
            if record["mistake"] != (record["face"] <= (1 if record["occupied"] <= 3 else 3)):
                fail(f"the roll of {pebble.label} does not agree with the rule of the die")
    if not engine.stats.won or true["F"] != 17:
        fail("a round does not reach the goal")
    return records


def annotate(record: dict, note: dict) -> str:
    """The LaTeX of one annotated move."""
    command, options = record["command"], record["options"]
    named = [c.strip() for moves, _ in note["others"] for c in moves.split(",")]
    if len(named) != len(set(named)) or set(named) | {command} != options or command in named:
        fail(f"move {record['number']} ({command}): the options named are {sorted(named)}, "
             f"the legal moves are {sorted(options - {command})}")
    if record["word"] == "insp" and note.get("says") is not record["result"]:
        fail(f"move {record['number']}: the inspector's answer is not the one in the note")
    memory = ", ".join(tex_pebble(label) for label in record["memory"])
    coins = f"{record['coins']} coin" + ("" if record["coins"] == 1 else "s")
    where = f"Memory: {memory} \\textbar{{}} {coins}"
    if record["word"] == "store":
        where = f"Library gains {tex_pebble(record['result'].label)} \\textbar{{}} {coins}"
    if record["word"] == "submit":
        where = f"The goal is reached \\textbar{{}} {coins}"
    lines = [f"\\amove{{{record['number']}. {name(command)}{note.get('mark', '')}}}{{{where}}}", note["why"]]
    if record["pebble"] is not None:
        verdict = "a mistake" if record["mistake"] else "no mistake"
        behind = f"roll {record['face']}, {verdict}, {tex_pebble(record['label'])} $= {record['value']}$."
        if note.get("screen"):
            behind += " " + note["screen"]
        lines[-1] += f" \\behind{{{behind}}}"
    others = " ".join(f"{join_names([c.strip() for c in moves.split(',')])}: {text}" for moves, text in note["others"])
    lines.append(f"\\others{{{others}}}")
    return "\n".join(lines) + "\n"


def same_options(a: list, b: list, pairs: list) -> None:
    for i, j in pairs:
        if a[i - 1]["options"] != b[j - 1]["options"] or a[i - 1]["command"] != b[j - 1]["command"]:
            fail(f"moves {i} and {j} of two rounds were said to be the same and are not")


def build() -> str:
    r1, r2, r3 = play(SEED_GOOD, ROUND_1), play(SEED_TRAP, ROUND_2), play(SEED_GOOD, ROUND_3)

    # What the text between the rounds says, checked against the engine.
    same_options(r2, r1, [(i, i) for i in (1, 2, 3)] + [(i, i - 3) for i in range(8, 21)])
    same_options(r3, r1, [(i, i) for i in (1, 2, 3, 4)])
    faces = lambda records: {r["label"]: r["face"] for r in records if r["pebble"] is not None}  # noqa: E731
    if faces(r1) != {"D.1": 5, "E.1": 4, "F.1": 3} or faces(r3) != faces(r1):
        fail(f"the dice of Rounds 1 and 3 are {faces(r1)} and {faces(r3)}")
    if faces(r2) != {"D.1": 1, "D.2": 5, "E.1": 2, "F.1": 3}:
        fail(f"the dice of Round 2 are {faces(r2)}")
    if (r1[-1]["coins"], r2[-1]["coins"], r3[-1]["coins"]) != (15, 18, 13):
        fail("the three rounds do not cost 15, 18 and 13 coins")
    if r2[2]["value"] != 6 or r3[3]["coins"] != 5 or r2[3]["result"] is not False:
        fail("the opening of Round 2 or Round 3 is not as described")
    # Round 3, move 10: computing F with C still in memory is a mistake with these dice.
    engine = GameEngine(boards.classic_board(), seed=SEED_GOOD)
    for command in ROUND_3.split(", ")[:9]:
        do(engine, command)
    if len(engine.memory) != 3 or engine.compute("F").value != 18:
        fail("F computed at move 10 of Round 3, with C in memory, is not a mistake")
    # The sums of Round 3, move 7, and the three averages.
    safe = 2 + Fraction(3) / Fraction(5, 6)
    gamble = Fraction(3) / Fraction(1, 2)
    switch = 3 + safe / 2
    if switch != Fraction(29, 5) or 4 + 2 * Fraction(18, 5) + switch != 17:
        fail("the adaptive gamble costs 17 coins on average")
    if (safe, gamble) != (Fraction(28, 5), 6) or 4 + 2 + 3 * Fraction(18, 5) != Fraction(84, 5) \
            or 4 + 2 * Fraction(18, 5) + gamble != Fraction(86, 5):
        fail("the average costs are not 5.6, 6, 16.8 and 17.2")

    out = [BEGIN + " (made by scripts/annotated_rounds.py; do not edit by hand)\n"]
    out.append(r"""\heading{11. Three winning rounds, move by move}
These three rounds are annotated the way chess games are. After each move come the resulting position, the reason for the move, and \emph{every} other move that was legal immediately before the selected move, with what is wrong or right with it. (A pebbler may also give up at any time. That always loses, and it is not listed.) A move marked ! is a key move. A move marked ?! is a gamble. In gray is what only the inspector knows.

\textbf{The plan.} In a tournament, wins come first and coins second (Section~9). So:
\begin{enumerate}[label=\arabic*.]
\item Submit only a certified $F$. That needs $D$, $E$ and $F$ each inspected and accepted.
\item Inspect a pebble as soon as it is made, while its needed pebbles are still in memory.
\item Compute with three occupied slots, not four.
\item Never pay for a pebble you do not need.
\end{enumerate}

\roundtitle{Round 1: the plan, with good dice (15 coins)}
""")
    out += [annotate(r1[i - 1], NOTES_1[i]) + "\n" for i in range(1, 18)]
    out.append(r"""\roundtitle{Round 2: a rejection, and the way back (18 coins)}
The first roll for $D$ and the rolls for $E$ and $F$ are those of the trap round of Section~8; the retry at $D$ rolls a 5. Moves 1 to 3 are the moves of Round~1, with the same options. But behind the screen the roll for \peb{D.1} is a 1: a mistake, and $\peb{D.1}=6$. The pebbler does not know.

""")
    out += [annotate(r2[i - 1], NOTES_2[i]) + "\n" for i in range(4, 8)]
    out.append(r"""Moves 8 to 20 are moves 5 to 17 of Round~1, with \peb{D.2} in place of \peb{D.1}, and the options are the same at every move. Behind the screen $E$ rolls a 2 and $F$ a 3: no mistakes at three occupied slots. The goal is reached for 18 coins. The rejection cost 3 coins: one compute and one inspection.

\roundtitle{Round 3: the gamble, with the dice of Round 1 (13 coins)}
Moves 1 to 4 are the moves of Round~1: \peb{D.1} is certified, and 5 coins are spent.

""")
    out += [annotate(r3[i - 1], NOTES_3[i]) + "\n" for i in range(5, 15)]
    out.append(r"""\Needspace{9\baselineskip}\smallheading{Was the gamble right?}
\par\noindent
\begin{tabularx}{\linewidth}{@{}c >{\raggedright\arraybackslash}p{.23\linewidth} c >{\raggedright\arraybackslash}X@{}}
\toprule
Round & Die rolls & Coins & What decided it \\
\midrule
1 & 5, 4, 3 & 15 & Nothing went wrong, and the plan cost what it must. \\
2 & 1 then 5, 2, 3 & 18 & The inspection at move 4. \\
3 & 5, 4, 3 & 13 & A roll of 4 at move 7. \\
\bottomrule
\end{tabularx}

Round~3 won 2 coins from Round~1. With the roll of 2 for $E$ in Round~2, the first crowded computation would fail, but the round can still be won. The uncrowded plan costs 16.8 coins on average; gambling once and switching after a rejection costs 17.0; repeating the crowded attempt until accepted costs 17.2. The middle-stage costs are 5.6, 5.8 and 6 coins respectively: the gamble-once cost is $3+(2+3.6)/2=5.8$. No strategy that wins with probability one costs less than 16.8 on average. (The game folder has a proof, \texttt{least-cost-classic-board.md}, which has not yet been refereed.)

""")
    out.append(END + "\n")
    return "".join(out)


def main() -> None:
    section = build()
    if "--check" not in sys.argv:
        sys.stdout.write(section)
        return
    with open(RULEBOOK, encoding="utf-8") as handle:
        text = handle.read()
    if BEGIN not in text or END not in text:
        fail("the rulebook has no annotated rounds")
    start = text.index(BEGIN)
    stop = text.index(END) + len(END) + 1
    if text[start:stop] != section:
        fail("the section in the rulebook differs from the one this script makes")
    annotated = sum(len(n) for n in (NOTES_1, NOTES_2, NOTES_3))
    print(f"ok: the rulebook's Section 11 is the one this script makes ({annotated} annotated moves, "
          "every legal option named at each).")


if __name__ == "__main__":
    main()
