"""Scene 3 of the Pebble Trouble film (s03.b01 to s03.b15d): the classic
board, played once by Adam and once to Eve's directions.

build_cues.py imports this and calls cues(h), where h holds its helpers
(say, move, click, face, pose, tic, point, hand, drop, beat, key, S, L, X).

Who has the mouse.  Adam, throughout, as in scenes 1 and 2 (the editor's
decision of December 18, 2026, now in the script too): in Eve's game she
points at each move and he clicks it.

How a game move is staged.  op(target, event) is a move of the pointer to
the target (6 frames), a click 3 frames after it arrives, and the screen
event the click causes 8 frames after the click: 22 frames a move in Adam's
game, 18 in Eve's, which she calls briskly.

The acting inside a line is timed to its sentences (S and L, from the
recorded clips), so it follows if the voices are recorded again.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROWS = "abcdef"
# Where the mouse is on the desk for each thing on the classic board: the
# columns of the table left to right, and a little farther for each row down,
# so that a move from one row's button to the next row's can be seen.  The
# far end (-1.47) is the end of Adam's reach.
COLUMN = {"load": -1.80, "library_cell": -1.76, "compute": -1.62, "inspect": -1.56,
          "store": -1.53, "forget": -1.50}


def targets():
    """Mouse x for every scene 3 target that build_cues.X does not have."""
    out = {}
    for i, r in enumerate(ROWS):
        for col, x in COLUMN.items():
            out[f"{r}_{col}"] = round(x + 0.006 * i, 3)
    out["d1_load"] = -1.77          # the saved blue D.1 in the Library column
    out["button_compare"] = -1.72
    return out


def cues(h):
    say, move, click, face, pose, tic = h["say"], h["move"], h["click"], h["face"], h["pose"], h["tic"]
    point, hand, drop, beat, key, S, L, TEXT = (h["point"], h["hand"], h["drop"], h["beat"], h["key"],
                                               h["S"], h["L"], h["TEXT"])
    P = {k: v["stage"] for k, v in json.load(open(HERE.parent / "layout.json"))["scene3_points"].items()
         if k != "_about"}
    out = {}
    count = {"hand": 0}

    def cue(bid, note, *steps):
        out[bid] = {"scene": "scene3", "note": note, "steps": [s for s in steps if s is not None]}

    def block(bid, name, do, frames=None):
        b = {"action": "parallel", "id": f"{bid}.{name}", "do": do}
        if frames is not None:
            b["frames"] = frames
        return b

    def op(target, event, t, gap=22, typed=None):
        """One game move starting at frame t.  Returns (steps, the frame
        the next may start)."""
        steps = [move(target, 6, t), click(target, t + 9)]
        if typed:
            steps.append(key(typed, target, t + 13))
        if event:
            steps.append(beat("screen." + event, t + 17))
        return steps, t + gap

    def game(seq, t, gap=22):
        steps = []
        for item in seq:
            s, t = op(item[0], item[1], t, gap, *item[2:])
            steps += s
        return steps, t

    def adam_points(pt, start, end):
        """Adam's free hand goes up at something from start to end, and
        comes back (a nod, which also settles the arm)."""
        count["hand"] += 1
        cid = f"adam_hand_{count['hand']}"
        return [hand(cid, pt, start), drop(cid, end), tic("adam", "nod", end + 1, 4)]

    def line(bid, who, lid, note, at, *extra, before=(), after=()):
        """A cue that speaks one line, with the acting around it."""
        do = [say(who, TEXT[lid], lid, at)]
        for e in extra:
            do += e if isinstance(e, list) else [e]
        # a stated length, so that a block after the line can carry beats
        cue(bid, note, *before, block(bid, "line", do, at + L(lid) + 7), *after)

    def eve_rests(lid, at):
        """Eve's arms come down just after her line."""
        return pose("eve", "standing_side_left", at + L(lid) + 1)

    SCREEN, DESK = [-1.5, 0.35], [-1.5, 0.3]
    a, same, act = 11, 7, 4          # the pause before a line: after the other's line, one's own, an action

    # ── s03.b01: Adam sets up the classic board ──────────────────────────
    setup, t = game([("setup_board", "board_chosen"), ("setup_show", "show_chosen"),
                     ("setup_seed", "seed_is_2", "2"), ("setup_new_game", "board_appears")], 12)
    cue("s03.b01", "Adam takes the mouse.  He chooses The classic board, Nothing (face down), types 2 for the seed and clicks New game: the board is up.  Eve points up at the goal, F, while the picture is traced, and her arm comes down for the insert, Memory 0/4.",
        block("s03.b01", "setup", [
            {"action": "constrain", "id": "adam_on_mouse", "type": "joint_to_prop", "who": "adam", "joint": "rwrist",
             "prop": "mouse", "point": [0, 0.11], "blend": 6, "at": 0, "beat": "adam_takes_mouse"},
            *setup], t),
        block("s03.b01", "picture", [
            beat("screen.trace_arrows", 0, 44),
            point(P["picture_f"], 4, 30, beat="eve_points_goal"),
            pose("eve", "standing_side_left", 40),
            beat("screen.insert_memory", 46, 22),
            tic("adam", "nod", 50, 4)], 68))
    l = "s03.b01.l01a"
    line("s03.b01a", "adam", l, "'My turn to pick the seed.  What's the goal?'  Adam, pleased with himself; he shrugs the question.",
         act, tic("adam", "shrug", act + S(l)[1], 8), before=[face("adam", "smile")])
    l = "s03.b01.l02"
    line("s03.b01b", "eve", l, "'F.  You need D plus E.'  Eve points at F in the picture, then down at the rows D and E.",
         a, point(P["picture_f"], a - 3, S(l)[1] - 4), point(P["row_d"], a + S(l)[1], L(l) - S(l)[1] - 6), eve_rests(l, a))
    l = "s03.b01.l03"
    line("s03.b01c", "adam", l, "'D's a sum.  E's a product.  They both use B.'  Adam's free hand goes up at the screen as he works it out, and he nods on B.",
         a, adam_points(SCREEN, a, a + S(l)[2] - 2), before=[face("adam", "flat")])

    # ── s03.b02: load A and B, compute D; Eve stops him twice ────────────
    g, t = game([("a_load", "a_loaded"), ("b_load", "b_loaded"), ("d_compute", "d1_appears")], 2)
    cue("s03.b02", "Adam loads A and B and computes D: D.1 appears, Coins spent 3.  His pointer starts toward Forget on A, and stops short when Eve speaks.",
        block("s03.b02", "loads", [*g, move("a_forget", 4, t, partial=-1.57)], t + 6))
    l = "s03.b02.l00a"
    line("s03.b02a", "eve", l, "'Check D now.  Later, A and B cost two coins to load again.'  Eve points at row D.  Adam nods, moves to Inspect on D and clicks: the inspector ACCEPTS D.1, Coins spent 5.  His pointer starts toward Forget on B, and stops short again.",
         2, point(P["row_d"], 0, L(l) - 4), tic("adam", "nod", 2 + S(l)[1], 4), eve_rests(l, 2),
         after=[block("s03.b02a", "inspect", [*op("d_inspect", "d1_accepted", 4)[0],
                                               move("b_forget", 4, 26, partial=-1.53)], 32)])
    l = "s03.b02.l01a"
    line("s03.b02b", "eve", l, "'You done with that B?'  Eve opens her hands.",
         2, pose("eve", "palms_up_left", 0), eve_rests(l, 2), before=[face("eve", "wry")])
    l = "s03.b02.l02"
    line("s03.b02c", "adam", l, "'Almost paid to load it twice.'  Adam shakes his head at himself.",
         a, tic("adam", "head_shake", a, 8), before=[face("adam", "wry")])

    # ── s03.b03: forget A, load C; the odds jump ─────────────────────────
    g, t = game([("a_forget", "a_forgotten"), ("c_load", "c_loaded")], 2)
    cue("s03.b03", "He clicks Forget on A instead, and loads C: Memory holds B, C and D, Coins spent 6.  Freeze on Next calculation wrong: 50.0%, in red.  Adam starts.",
        face("adam", "flat"), face("eve"),
        block("s03.b03", "forget_a", g, t),
        face("adam", "dismay"),
        block("s03.b03", "fifty", [beat("screen.freeze_fifty", 0, 26), tic("adam", "startle", 4, 6)], 26))
    l = "s03.b03.l01a"
    line("s03.b03a", "adam", l, "'Fifty percent?  I've still got an empty spot.'  Adam's free hand goes up at the odds, then at the empty slot.",
         act, adam_points(SCREEN, act, act + L(l) - 3))
    l = "s03.b03.l02"
    line("s03.b03b", "eve", l, "'Where's the answer going to go?'  Eve points at the empty slot of Memory.",
         a, point(P["memory"], a - 3, L(l) - 4), eve_rests(l, a))
    l = "s03.b03.l03a"
    line("s03.b03c", "adam", l, "'That fills the last one.'  Adam nods slowly.",
         a, tic("adam", "nod", a + 4, 4), before=[face("adam", "flat")])

    # ── s03.b04: the question to the audience ────────────────────────────
    cue("s03.b04", "Frame the red B, C and D together.  Adam looks at them.",
        block("s03.b04", "frame", [beat("screen.frame_b_c_d", 0, 18)], 18))
    l = "s03.b04.l01"
    line("s03.b04a", "adam", l, "'I need B and C to multiply.  I need D at the end.  Where am I supposed to put...'  Adam's free hand goes up at the screen and stays there, stuck.  Then six seconds are held for the card HOW WOULD YOU GET THE ODDS BACK DOWN?: Adam shakes his head, Eve folds her arms and waits.",
         act, hand("adam_stuck", SCREEN, act),
         after=[{"action": "release", "id": "adam_stuck"},
                block("s03.b04a", "pause_card", [
                    beat("screen.pause_card", 0, 90),
                    tic("adam", "nod", 0, 4),
                    {"action": "cross_arms", "who": "eve", "view": "side", "stay": True, "frames_reach": 5,
                     "frames_hold": 2, "at": 6},
                    tic("adam", "head_shake", 30, 8)], 90)])

    # ── s03.b05: the idea ────────────────────────────────────────────────
    cue("s03.b05", "Adam slides the pointer slowly along row D to the empty cell in the Library column.",
        block("s03.b05", "cursor", [move("d_library_cell", 14, 2), beat("adam_gets_idea", 16, 6)], 22))
    l = "s03.b05.l01a"
    line("s03.b05a", "adam", l, "'Can I park D over here?'  Adam turns the question to Eve with his free hand at the Library.",
         act, adam_points(DESK, act, act + L(l) - 2), before=[face("adam", "smile")])
    l = "s03.b05.l02"
    line("s03.b05b", "eve", l, "'What's it going to cost you?'  Eve unfolds her arms and opens her hands.",
         a, pose("eve", "palms_up_left", a - 4), eve_rests(l, a), before=[face("eve", "wry")])

    # ── s03.b06: store D; nothing happens ────────────────────────────────
    g, t = game([("d_store", "d_stored")], 2)
    cue("s03.b06", "Adam clicks Store on D: a blue D.1 is in the Library, the red one stays, Coins spent 7.  He waits for the odds to change.  Still 50.0%.",
        face("adam", "flat"), face("eve"),
        block("s03.b06", "store", [*g, beat("screen.still_fifty", t, 22)], t + 22))
    l = "s03.b06.l01a"
    line("s03.b06a", "adam", l, "'One coin.  And nothing happened.'  Adam shrugs.",
         act, tic("adam", "shrug", act + S(l)[1], 8), before=[face("adam", "dismay")])
    l = "s03.b06.l02"
    line("s03.b06b", "eve", l, "'Count the red ones.'  Eve points at Memory.",
         a, point(P["memory"], a - 3, L(l) - 3), eve_rests(l, a))
    l = "s03.b06.l03a"
    line("s03.b06c", "adam", l, "'I made a copy.'  Adam nods: he has it.",
         a, tic("adam", "nod", a + 2, 4), before=[face("adam", "flat")])

    # ── s03.b07: forget D; the odds drop ─────────────────────────────────
    g, t = game([("d_forget", "d_forgotten")], 2)
    cue("s03.b07", "Adam clicks Forget on D: the red D.1 is gone, the blue copy stays.  Hold for the insert: Next calculation wrong drops from 50.0% to 16.7%.",
        block("s03.b07", "forget_d", [*g, beat("screen.insert_odds_drop", t, 22)], t + 22))
    l = "s03.b07.l01"
    line("s03.b07a", "adam", l, "'There!  Back to one chance in six.'  Adam's free hand goes up at the odds.",
         act, adam_points([-1.3, 1.25], act, act + L(l) - 4), before=[face("adam", "smile")])

    # ── s03.b07d to s03.b07j: the probability illustration, and the
    # phone-number exchange (the editor's, December 18) ─────────────────
    # The game fills the frame throughout: the lines are off screen, and the
    # footage's illustration (four slots full: three losing faces of six;
    # three full: one) runs from screen.probability_illustration to
    # screen.probability_illustration_ends, at least fifteen seconds, with
    # its highlights on the words.  The acting in the room is not seen.
    cue("s03.b07d", "The probability illustration begins over the board (four slots full: three of six faces lose; three full: one).  It holds through the phone-number exchange, at least fifteen seconds.",
        face("adam", "wry"), face("eve", "flat"),
        block("s03.b07d", "illustration", [beat("screen.probability_illustration", 0)], 8))
    l = "s03.b07.l04"
    line("s03.b07e", "adam", l, "'Why should a full memory make me more likely to get it wrong?'  Adam lifts his free hand at the odds.",
         a, adam_points([-1.3, 1.25], a, a + L(l) - 8))
    l = "s03.b07.l05"
    line("s03.b07f", "eve", l, "'Ever tried doing arithmetic in your head while remembering a phone number?'  Eve taps her temple, then opens her hands.",
         a, pose("eve", "chin_hand_left", a - 2), pose("eve", "palms_up_left", a + L(l) - 14), eve_rests(l, a),
         before=[face("eve", "wry")])
    l = "s03.b07.l06"
    line("s03.b07g", "adam", l, "'Yes.'  Adam nods.", 6, tic("adam", "nod", 6, 4))
    l = "s03.b07.l07"
    line("s03.b07h", "eve", l, "'Now remember three phone numbers.'  Eve holds up a hand on 'three'.",
         a, pose("eve", "wag_finger_left", a + 6), eve_rests(l, a), before=[face("eve", "smile")])
    l = "s03.b07.l08"
    line("s03.b07i", "adam", l, "'I see your point.'  Adam nods slowly, a wry face.",
         a, tic("adam", "nod", a + 4, 6), before=[face("adam", "wry")])
    l = "s03.b07.l09"
    line("s03.b07j", "eve", l, "'That's what the game is trying to imitate.'  Eve points at the screen.  The illustration holds a moment after her line, then ends.",
         a, point(P["odds"] if "odds" in P else [0.9, 1.5], a, L(l) - 4), eve_rests(l, a),
         after=[block("s03.b07j", "illustration_ends", [beat("screen.probability_illustration_ends", 15)], 18)])

    # ── s03.b08: compute and inspect E ───────────────────────────────────
    g, t = game([("e_compute", "e1_appears"), ("e_inspect", "e1_accepted")], 2)
    cue("s03.b08", "Adam computes E and inspects it: the inspector ACCEPTS E.1, Coins spent 10.  He nods.",
        face("adam", "flat"), face("eve"),
        block("s03.b08", "e", [*g, tic("adam", "nod", t, 4)], t + 6))
    l = "s03.b08.l01b"
    line("s03.b08a", "eve", l, "'Two more coins?  You'll check F anyway.'  Eve opens her hands, then points at row F.",
         act, pose("eve", "palms_up_left", act - 3), point(P["row_f"], act + S(l)[1], L(l) - S(l)[1] - 6), eve_rests(l, act))
    l = "s03.b08.l02b"
    g, t = game([("b_forget", "b_forgotten"), ("c_forget", "c_forgotten"), ("d1_load", "d_loaded")], 4)
    line("s03.b08b", "adam", l, "'I got six once.'  Adam says it flatly, without looking round.  Then he forgets B and C and loads the saved blue D.1: Coins spent 11.  Hold on D and E together in Memory.",
         a, tic("adam", "head_shake", a, 8),
         after=[block("s03.b08b", "make_room", [*g, beat("screen.hold_d_and_e", t, 20)], t + 20)])

    # ── s03.b09: Adam wins ───────────────────────────────────────────────
    g, t = game([("f_compute", "f1_appears"), ("f_inspect", "f1_accepted"), ("f_store", "f_stored"),
                 ("button_submit", "goal_reached")], 2)
    cue("s03.b09", "Adam computes F, inspects it (ACCEPTS F.1), stores it and submits: Coins spent 15, and the banner, The goal is reached, for 15 coins.  His free hand goes up at it; Eve nods.  Four seconds are held for the reveal: D = 2 + 3 = 5, E = 3 x 4 = 12, F = 5 + 12 = 17.",
        block("s03.b09", "f", g, t),
        face("adam", "smile"), face("eve", "smile"),
        block("s03.b09", "reached", [
            hand("adam_cheers", [-1.3, 1.25], 0, 3, beat="adam_arm_up"),
            tic("eve", "nod", 3, 4),
            drop("adam_cheers", 14),
            tic("adam", "nod", 15, 4),
            beat("screen.reveal_builds", 8, 60)], 68))
    l = "s03.b09.l01"
    line("s03.b09a", "adam", l, "'Seventeen.  Fifteen coins.  Beat that.'  Adam points at Eve on 'Beat that'.",
         act, hand("adam_dares", [-1.3, 1.0], act + S(l)[2], 3, beat="adam_points_at_eve"))

    # ── s03.b10: the computer players ────────────────────────────────────
    g, t = game([("button_compare", "table_fills")], 14)
    cue("s03.b10", "Adam's arm drops.  Eve points at Compare with the computer players; Adam moves to it and clicks.  A table fills the panel: five computer players, the same dice.",
        {"action": "release", "id": "adam_dares"},
        block("s03.b10", "compare", [
            tic("adam", "nod", 0, 4),
            point(P["button_compare"], 2, 12, beat="eve_points_compare"),
            *g,
            pose("eve", "standing_side_left", t - 4)], t + 4))
    l = "s03.b10.l01"
    line("s03.b10a", "adam", l, "'I meant you.'  Adam, flat.",
         act, tic("adam", "head_shake", act, 8), before=[face("adam", "flat")])

    # ── s03.b11: gambler-3 ───────────────────────────────────────────────
    cue("s03.b11", "Eve points at one row of the table.  Hold for the insert: gambler-3, WIN, 9 coins, no inspections.  Adam starts.",
        face("eve", "wry"),
        block("s03.b11", "gambler", [
            point(P["table_row"], 0, 22, beat="eve_points_gambler"),
            beat("screen.insert_gambler", 6, 22),
            tic("adam", "startle", 14, 6)], 30))
    l = "s03.b11.l01"
    line("s03.b11a", "adam", l, "'Nine coins?'  Adam's free hand goes up at the row.",
         act, adam_points(SCREEN, act, act + L(l) - 1), before=[face("adam", "dismay")])
    l = "s03.b11.l02"
    line("s03.b11b", "eve", l, "'It never pays the inspector.  It got lucky.'  Eve shakes her head, then opens her hands.  Her arms come down, and two seconds are held for the insert: the same row's record over 1,000 games.",
         a, tic("eve", "head_shake", a, 8), pose("eve", "palms_up_left", a + S(l)[1] - 2),
         after=[block("s03.b11b", "record", [pose("eve", "standing_side_left", 0),
                                             beat("screen.insert_record", 4, 30)], 34)])
    l = "s03.b11.l03"
    line("s03.b11c", "adam", l, "'And loses four games in ten.'  Adam nods: that is the price.",
         act, tic("adam", "nod", act + 6, 4), before=[face("adam", "flat")])
    l = "s03.b11.l04"
    line("s03.b11d", "eve", l, "'My turn.  Same dice.'  Eve points at herself with a raised finger, then at the screen.",
         a, pose("eve", "wag_finger_left", a - 2), point(P["setup"], a + S(l)[1], L(l) - S(l)[1] - 5), eve_rests(l, a),
         before=[face("eve", "smile")])

    # ── s03.b13: Eve's game, by Adam's hand ──────────────────────────────
    # Seed 2 again and New game; then her line, and she calls the moves
    # and points at each row in turn; he clicks.
    g, t = game([("setup_new_game", "board_appears")], 6, 18)
    cue("s03.b13", "Eve's game.  Seed 2 again: Eve points at the setup controls and Adam clicks New game.",
        face("adam"), face("eve"),
        block("s03.b13", "new_game", [*g, point(P["setup"], 0, 6 + 18 - 6, beat="eve_calls_moves"),
                                      pose("eve", "standing_side_left", t)], t + 6))
    l = "s03.b13.l04"
    seq = [("a_load", "a_loaded"), ("b_load", "b_loaded"), ("d_compute", "d1_appears"),
           ("d_inspect", "d1_accepted"), ("a_forget", "a_forgotten"), ("c_load", "c_loaded")]
    aims = ["row_a", "row_b", "row_d", "row_d", "row_a", "row_c"]
    g, t = game(seq, 6, 18)
    pts = [point(P[k], 6 + 18 * i - (6 if i == 0 else 0), 18 - 6 + (6 if i == 0 else 0)) for i, k in enumerate(aims)]
    line("s03.b13c", "eve", l, "'No parking D this time.  No checking E.  Four coins cheaper.'  Eve counts the two off on a wagging finger and opens her hands on the price.  Then she calls each move and points at its row, and Adam clicks it: load A and B, compute D, inspect D (ACCEPTS D.1), forget A, load C.  Coins spent 6.  She leaves D in Memory.  Freeze on Next calculation wrong: 50.0%, in red.",
         a, pose("eve", "wag_finger_left", a - 2), pose("eve", "palms_up_left", a + S(l)[2] - 2), eve_rests(l, a),
         before=[face("eve", "smile")],
         after=[block("s03.b13c", "eve_plays", [*g, *pts, pose("eve", "standing_side_left", t)], t + 6),
                block("s03.b13c", "fifty", [beat("screen.freeze_fifty_eve", 0, 22)], 22)])
    l = "s03.b13.l02"
    line("s03.b13a", "adam", l, "'You're at fifty percent.'  Adam's free hand goes up at the odds.",
         act, adam_points(SCREEN, act, act + L(l) - 1), before=[face("adam", "wry")])
    l = "s03.b13.l03"
    seq = [("e_compute", "e1_appears_memory_full"), ("b_forget", "b_forgotten"), ("c_forget", "c_forgotten"),
           ("f_compute", "f1_appears")]
    aims = ["row_e", "row_b", "row_c", "row_f"]
    g, t = game(seq, 6, 18)
    pts = [point(P[k], 6 + 18 * i - (6 if i == 0 else 0), 18 - 6 + (6 if i == 0 else 0)) for i, k in enumerate(aims)]
    line("s03.b13b", "eve", l, "'I'll check F.'  Eve points at row F.  Then, to her pointing, Adam computes E (Memory 4/4; she does not have it inspected), forgets B and C, and computes F.  Coins spent 8.",
         a, point(P["row_f"], a - 3, L(l) - 4), eve_rests(l, a), before=[face("eve", "smile")],
         after=[block("s03.b13b", "eve_plays_on", [*g, *pts, pose("eve", "standing_side_left", t)], t + 6)])

    # ── s03.b14: F is accepted, and the goal is not reached ──────────────
    g1, t1 = game([("f_inspect", "f1_accepted"), ("f_store", "f_stored")], 6, 18)
    cue("s03.b14", "Eve points at row F: Adam inspects it (ACCEPTS F.1, Coins spent 10) and stores it (Coins spent 11).  Hold for the insert, the hint beside Submit: Submit would use F.1 (step accepted).  Not certified.  She points at Submit; he clicks.  The banner: The goal is not reached.  You spent 11 coins.  Eve starts; Adam turns a wry face to her.",
        block("s03.b14", "f", [*g1, point(P["row_f"], 0, t1 - 8, beat="eve_points_f"),
                               pose("eve", "standing_side_left", t1 - 2),
                               beat("screen.insert_hint_not_certified", t1 + 4, 36)], t1 + 40),
        block("s03.b14", "submit", [point(P["button_submit"], 0, 12, beat="eve_points_submit"),
                                    *op("button_submit", "goal_not_reached", 6)[0],
                                    pose("eve", "standing_side_left", 20)], 26),
        face("eve", "flat"), face("adam", "wry"),
        block("s03.b14", "not_reached", [tic("eve", "startle", 0, 6, beat="eve_starts"),
                                         tic("adam", "nod", 4, 4),
                                         beat("hold_on_banner", 8, 14)], 22))

    # ── s03.b15: the reveal ──────────────────────────────────────────────
    cue("s03.b15", "Four seconds are held for the reveal: E = 3 x 4 = 13, in red, then F = 5 + 13 = 18.  Adam shakes his head at it; Eve folds her arms.",
        block("s03.b15", "reveal", [
            beat("screen.reveal_wrong", 0, 60),
            {"action": "cross_arms", "who": "eve", "view": "side", "stay": True, "frames_reach": 5,
             "frames_hold": 2, "at": 20},
            tic("adam", "head_shake", 34, 8)], 60))
    l = "s03.b15.l01"
    line("s03.b15a", "adam", l, "'Three times four is thirteen?'  Adam's free hand goes up at the red 13.",
         act, hand("adam_thirteen", SCREEN, act), before=[face("adam", "smile")])
    l = "s03.b15.l02"
    line("s03.b15b", "eve", l, "'What's five plus thirteen?'  Adam's hand drops.  Eve, arms folded, tips her head at him.",
         a, tic("adam", "nod", 0, 4), tic("eve", "nod", a + 2, 4),
         before=[{"action": "release", "id": "adam_thirteen"}, face("eve", "wry")])
    l = "s03.b15.l03"
    line("s03.b15c", "adam", l, "'Eighteen.  It checked your adding.'  Adam nods on 'Eighteen', and his free hand goes up at the screen.",
         a, tic("adam", "nod", a, 4), adam_points(SCREEN, a + S(l)[1], a + L(l) - 2), before=[face("adam", "flat")])
    l = "s03.b15.l04"
    line("s03.b15d", "eve", l, "'Nobody checked my multiplying.'  Eve unfolds her arms and opens her hands; then they come down.",
         a, pose("eve", "palms_up_left", a - 4), eve_rests(l, a), before=[face("eve", "flat")])
    return out


# What the choreography file says of each target and screen event (read by
# ../make_timing.py).
def target_notes():
    col = {"load": "The blue pebble {R} in the Library column: a click loads a copy into Memory.",
           "library_cell": "The empty cell of row {R} in the Library column.",
           "compute": "The Compute button of row {R}.", "inspect": "The Inspect button of row {R}.",
           "store": "The Store button of row {R}.", "forget": "The Forget button of row {R}."}
    used = ["a_load", "b_load", "c_load", "d_compute", "e_compute", "f_compute", "d_inspect", "e_inspect",
            "f_inspect", "d_store", "f_store", "a_forget", "b_forget", "c_forget", "d_forget", "d_library_cell"]
    out = {"rest": "Where the pointer waits: clear of every control.",
           "setup_board": "The Board menu of the setup controls.  The click on it chooses The classic board (Section 2).",
           "setup_show": "The Pebbles show menu.  The click on it chooses Nothing (face down).",
           "setup_seed": "The Seed box.  The click puts the cursor in it; the 2 is typed (keys).",
           "setup_new_game": "The New game button.  Its second click starts Eve's game, with the seed still 2."}
    for name in used:
        r, c = name.split("_", 1)
        out[name] = col[c].format(R=r.upper())
    out["d1_load"] = "The saved blue D.1 in the Library column: a click loads it back into Memory."
    out["button_submit"] = "The Submit button."
    out["button_compare"] = "The button Compare with the computer players (same dice)."
    return out


SCREEN_NOTES = {
    "board_chosen": "The Board menu shows The classic board (Section 2).",
    "show_chosen": "Pebbles show shows Nothing (face down).",
    "seed_is_2": "The Seed box shows 2.",
    "board_appears": "The new game's board is up: the classic board, Memory 0/4, Coins spent 0.  (Its second time, for Eve's game: the same.)",
    "trace_arrows": "The board picture: the arrows into F, the goal, are traced, then back to D and E.  It has until the insert.",
    "insert_memory": "The script's insert: Memory 0/4.  It lasts until Adam's line starts.",
    "a_loaded": "A copy of A is in Memory.", "b_loaded": "A copy of B is in Memory.",
    "c_loaded": "A copy of C is in Memory: the red slots hold B, C and D, and Coins spent shows 6.",
    "d1_appears": "D.1 is in Memory, and Coins spent shows 3.",
    "d1_accepted": "The message that the inspector ACCEPTS D.1 can be read, and Coins spent shows 5.",
    "a_forgotten": "A is gone from Memory.",
    "freeze_fifty": "The script's freeze: Next calculation wrong: 50.0%, in red.  It lasts until Adam's line starts.",
    "frame_b_c_d": "The red B, C and D are framed together.",
    "pause_card": "The card HOW WOULD YOU GET THE ODDS BACK DOWN?, with a large pause icon, clear of the pebbles.  It is held six seconds.",
    "d_stored": "A blue D.1 is in the Library; the red D.1 is still in Memory; Coins spent shows 7.",
    "still_fifty": "Next calculation wrong still reads 50.0%.  Adam waits on it until his line.",
    "d_forgotten": "The red D.1 is gone from Memory; the blue copy stays in the Library.",
    "probability_illustration": "The probability illustration over the board, full frame: with four slots full, three of the die's six faces lose (50%); with three full, one face loses (16.7%).  It runs through the phone-number exchange (s03.b07.l04 to l09) to probability_illustration_ends, at least fifteen seconds; highlight what each line is about (the full memory, the extra numbers held, the faces that lose) on its words.",
    "probability_illustration_ends": "The probability illustration ends, half a second after Eve's 'That's what the game is trying to imitate.'; the board as the game shows it again.",
    "insert_odds_drop": "The script's insert: Next calculation wrong drops from 50.0% to 16.7%.  It lasts until Adam's line starts.",
    "e1_appears": "E.1 is in Memory.",
    "e1_accepted": "The message that the inspector ACCEPTS E.1 can be read, and Coins spent shows 10.",
    "b_forgotten": "B is gone from Memory.", "c_forgotten": "C is gone from Memory.",
    "d_loaded": "The saved D.1 is back in Memory, and Coins spent shows 11.",
    "hold_d_and_e": "Hold on D and E together in Memory.",
    "f1_appears": "F.1 is in Memory.  (In Eve's game: Coins spent shows 8.)",
    "f1_accepted": "The message that the inspector ACCEPTS F.1 can be read.  (In Eve's game: Coins spent shows 10.)",
    "f_stored": "A pebble of F is in the Library.  (In Eve's game: Coins spent shows 11.)",
    "goal_reached": "The banner can be read: The goal is reached, for 15 coins.",
    "reveal_builds": "After the reveal, the sums are built: D = 2 + 3 = 5, E = 3 x 4 = 12, then F = 5 + 12 = 17.  Four seconds, to Adam's line.",
    "table_fills": "The table of the five computer players, the same dice, fills the panel.",
    "insert_gambler": "The script's insert: the row gambler-3.  WIN, 9 coins, no inspections.",
    "insert_record": "The script's insert: the same row's last columns, its record over 1,000 games (it wins a little under six in ten).  Two seconds.",
    "freeze_fifty_eve": "The script's freeze, in Eve's game: Next calculation wrong: 50.0%, in red.",
    "e1_appears_memory_full": "E.1 is in Memory, which shows 4/4.  It is not inspected.",
    "insert_hint_not_certified": "The script's insert: the hint beside Submit.  Submit would use F.1 (step accepted).  Not certified.  2.4 seconds.",
    "goal_not_reached": "The banner can be read: The goal is not reached.  You spent 11 coins.",
    "reveal_wrong": "After the reveal, the sums are built: E = 3 x 4 = 13, in red, then F = 5 + 13 = 18.  Four seconds, to Adam's line.",
}
