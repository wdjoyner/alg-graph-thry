"""Scene 4 of the Pebble Trouble film (s04.b01 to s04.b04): back to the
chatbot, the newsletter checked, the reminder, and the end card.

build_cues.py imports this and calls cues(h), where h holds its helpers
(say, move, click, face, pose, tic, point, hand, drop, beat, key, typing,
shot, S, L, TEXT).

The scene is in the room, the screen laid over the monitor, until the hold
on the reminder (s04.b03): there the film cuts to the screen full frame,
the reminder dissolves to the game with a blank seed, and the frame stays
on the game to the end card; Eve's last line is off screen.
Adam has the mouse and the keys; Eve reaches over and types PICK UP ADAM
herself.  The acting inside a line is timed to its sentences (S and L, from
the recorded clips), so it follows if the voices are recorded again.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Mouse x on the desk for scene 4's own targets (scene 1's newsletter and
# newsletter_placed are reused).
TARGETS_X = {"chatbot_tab": -1.74, "calendar": -1.62}

TARGET_NOTES = {
    "rest": "Where the pointer waits: clear of everything that can be clicked.",
    "chatbot_tab": "The chatbot's tab, at the top of the window: the click brings back its reply, CHESS CLUB MEETS FRIDAY.",
    "newsletter": "The school newsletter's window (its title bar), where it lies when the chatbot's tab comes back: where Adam takes hold of it.",
    "newsletter_placed": "The same title bar once the newsletter is beside the reply: where he lets go.",
    "calendar": "The calendar (a dock icon, or a button of the browser): the click opens a new reminder, its text box ready for typing.",
}
FOCUS_NOTES = {
    "newsletter": "The newsletter's window, which has the keyboard after the drag: Ctrl+F opens its Find box.",
    "find_box": "The newsletter's Find box.  The letters typed spell chess club (space is the space bar); Enter runs the search.",
    "reminder": "The new reminder's text box.  Adam types chess club 4pm; then Eve, leaning in, adds pick up adam (typed_by eve).",
}
SCREEN_NOTES = {
    "chatbot_up": "The chatbot's tab is up again: its reply, CHESS CLUB MEETS FRIDAY, readable.",
    "friday_beside_thursday": "The newsletter is beside the reply: the reply's FRIDAY and the newsletter's THURSDAY can be read side by side.  Held until Adam's line starts.",
    "find_box_opens": "The Find box is open in the newsletter, empty.",
    "chess_club_found": "Find shows its match and the newsletter has jumped to it: CHESS CLUB, highlighted.",
    "thursdays_at_four": "The newsletter has rolled down one line: under CHESS CLUB, THURSDAYS AT FOUR. BRING A FRIEND.  Held (the script's 'this time he scrolls down a line') until Adam's line starts.",
    "reminder_opens": "A new calendar reminder is open, its text box empty and ready.",
    "reminder_typed": "The reminder reads CHESS CLUB 4PM, on next Thursday.",
    "pick_up_adam": "The reminder reads CHESS CLUB 4PM PICK UP ADAM.",
    "hold_reminder": "The script's 'Hold on the reminder': the film cuts to the screen, which fills the frame, and the reminder stays as it is, readable, until the dissolve.",
    "dissolve_to_game": "The reminder dissolves to the game (the screen still fills the frame).",
    "blank_seed": "The dissolve ends on the game's setup page with an empty Seed box.",
    "end_card": "The end card: PLAY PEBBLE TROUBLE, the full URL https://wdjoyner.github.io/alg-graph-thry/games/pebble-trouble/web/ and a scannable link to it, and the credits for the game and its web implementation as the page lists them.  Held eight seconds, to the end of the film.",
}


def cues(h):
    say, move, click, face, pose, tic = h["say"], h["move"], h["click"], h["face"], h["pose"], h["tic"]
    point, hand, drop, beat, key, typing, shot = (h["point"], h["hand"], h["drop"], h["beat"], h["key"],
                                                  h["typing"], h["shot"])
    S, L, TEXT = h["S"], h["L"], h["TEXT"]
    P = {k: v["stage"] for k, v in json.load(open(HERE.parent / "layout.json"))["scene1_points"].items()
         if k != "_about"}
    out = {}

    def cue(bid, note, *steps):
        out[bid] = {"scene": "scene4", "note": note, "steps": [s for s in steps if s is not None]}

    def block(bid, name, do, frames=None):
        b = {"action": "parallel", "id": f"{bid}.{name}", "do": do}
        if frames is not None:
            b["frames"] = frames
        return b

    def line(bid, who, lid, note, at, *extra, before=(), after=()):
        do = [say(who, TEXT[lid], lid, at)]
        for e in extra:
            do += e if isinstance(e, list) else [e]
        cue(bid, note, *before, block(bid, "line", do, at + L(lid) + 7), *after)

    def eve_rests(lid, at):
        return pose("eve", "standing_side_left", at + L(lid) + 1)

    SCREEN = [-1.5, 0.35]
    a, act = 11, 4

    # ── s04.b01: back to the chatbot; FRIDAY beside THURSDAY ─────────────
    cue("s04.b01", "Adam clicks back to the chatbot's tab: its reply, CHESS CLUB MEETS FRIDAY.  He takes hold of the newsletter and drags it up beside the reply, and lets go: FRIDAY beside THURSDAY.  Eve watches, arms folded.",
        face("adam", "flat"), face("eve", "flat"),
        block("s04.b01", "back", [
            move("chatbot_tab", 6, 4),
            click("chatbot_tab", 13),
            beat("screen.chatbot_up", 19),
            {"action": "cross_arms", "who": "eve", "view": "side", "stay": True, "frames_reach": 5,
             "frames_hold": 2, "at": 6, "beat": "eve_folds_arms"},
            move("newsletter", 6, 24),
            beat("mouse.down.newsletter", 32),
            move("newsletter_placed", 10, 35),
            beat("mouse.up.newsletter_placed", 47),
            beat("screen.friday_beside_thursday", 49, 21),
            tic("adam", "nod", 52, 4)], 70))
    l = "s04.b01.l01a"
    line("s04.b01a", "adam", l, "'So the chatbot's memory got too crowded?'  Adam lifts his free hand at the reply, and shrugs the question.",
         act, hand("adam_reply", SCREEN, act, beat="adam_points_reply"), drop("adam_reply", act + L(l) - 8),
         tic("adam", "shrug", act + L(l) - 7, 8), before=[face("adam", "wry")])
    l = "s04.b01.l02b"
    line("s04.b01b", "eve", l, "'What were your odds when you got six?'  Eve unfolds her arms and opens her hands.",
         a, pose("eve", "palms_up_left", a - 3), eve_rests(l, a), before=[face("eve", "wry")])
    l = "s04.b01.l03b"
    line("s04.b01c", "adam", l, "'One in six.  Best on the board.'  Adam, pleased with that, nods on the second sentence.",
         a, tic("adam", "nod", a + S(l)[1], 4), before=[face("adam", "smile")])
    l = "s04.b01.l04a"
    line("s04.b01d", "eve", l, "'Mistakes happen at the best odds.  Crowding makes them likelier.'  Eve wags a finger on the first sentence and opens her hands on the second.",
         a, pose("eve", "wag_finger_left", a - 2), pose("eve", "palms_up_left", a + S(l)[1] - 2), eve_rests(l, a),
         before=[face("eve", "flat"), face("adam", "flat")])
    l = "s04.b01.l04e"
    line("s04.b01e", "adam", l, "'Like your thirteen.  So which was it?'  Adam points at Eve on 'your thirteen', drops his hand and shrugs the question.",
         a, hand("adam_thirteen", [-1.3, 1.0], a, 3, beat="adam_points_at_eve"), drop("adam_thirteen", a + S(l)[1] - 1),
         tic("adam", "shrug", a + S(l)[1], 8), before=[face("adam", "wry")])
    l = "s04.b01.l04d"
    line("s04.b01f", "eve", l, "'We don't know.  The dice are ours, not the chatbot's.'  Eve shakes her head, then points at the reply on 'not the chatbot's'.",
         a, tic("eve", "head_shake", a, 8), point(P["reply"], a + S(l)[1], L(l) - S(l)[1] - 5), eve_rests(l, a),
         before=[face("eve", "flat")])
    l = "s04.b01.l05"
    line("s04.b01g", "adam", l, "'But I know how to check it.'  Adam turns to the screen with a smile and nods.",
         a, tic("adam", "nod", a + 6, 4), before=[face("adam", "smile")])

    # ── s04.b02: CHESS CLUB, and a line further down ─────────────────────
    keys = [("ctrl_f", "newsletter", 5)]
    t = 13
    for ch in "chess club":
        keys.append(("space" if ch == " " else ch, "find_box", t))
        t += 3
    keys.append(("enter", "find_box", t + 2))
    t_enter = t + 2
    cue("s04.b02", "Adam types into Find: Ctrl+F, 'chess club', Enter.  CHESS CLUB, highlighted.  This time he scrolls down a line: THURSDAYS AT FOUR.  BRING A FRIEND.  He nods slowly; Eve smiles.",
        block("s04.b02", "find", [*typing(keys, 0),
                                   beat("screen.find_box_opens", 8),
                                   beat("screen.chess_club_found", t_enter + 4)], t_enter + 8),
        {"action": "release", "id": f"adam_types_{len(keys)}"},
        face("eve", "smile"),
        block("s04.b02", "one_more_line", [
            beat("mouse.scroll.newsletter_placed", 2, 8),
            beat("screen.thursdays_at_four", 12, 30),
            tic("adam", "nod", 20, 4, beat="adam_reads_on")], 42))
    l = "s04.b02.l00b"
    line("s04.b02a", "adam", l, "'The newsletter's my library.  And I'm the inspector.'  Adam lifts his free hand at the newsletter on the first sentence, and taps his chest on the second.",
         act, hand("adam_library", [-1.42, 0.8], act, beat="adam_points_newsletter"),
         drop("adam_library", act + S(l)[1] - 1), tic("adam", "nod", act + S(l)[1] + 2, 4),
         before=[face("adam", "smile")])
    l = "s04.b02.l00a"
    line("s04.b02b", "eve", l, "'Cheaper, too.'  Eve nods.",
         a, tic("eve", "nod", a, 4))
    l = "s04.b02.l01"
    line("s04.b02c", "adam", l, "'Next Thursday.  Four o'clock.  You free?'  Adam turns a hopeful face toward Eve and shrugs the question.",
         a, tic("adam", "shrug", a + S(l)[2], 8), before=[face("adam", "smile", "front")])
    l = "s04.b02.l02"
    line("s04.b02d", "eve", l, "'I go every Thursday, Adam.'  Eve opens her hands, smiling; Adam's face drops, then he laughs it off with a nod.",
         a, pose("eve", "palms_up_left", a - 3), eve_rests(l, a), tic("adam", "nod", a + L(l) + 2, 4),
         before=[face("eve", "smile")], after=[face("adam", "wry")])

    # ── s04.b03: the reminder; Eve adds to it; dissolve to the game ──────
    reminder = []
    t = 14
    for ch in "chess club 4pm":
        reminder.append(("space" if ch == " " else ch, "reminder", t))
        t += 3
    t_adam = t
    eve0 = t_adam + 12                    # she has leaned in by then
    eve_keys = []
    t = eve0
    for ch in " pick up adam":
        eve_keys.append(beat(f"key.{'space' if ch == ' ' else ch}.reminder_eve", t))
        t += 3
    t_eve = t
    hold = t_eve + 6
    cue("s04.b03", "Adam clicks the calendar and types the reminder: CHESS CLUB 4PM.  Eve leans in, puts a hand on the desk and reaches over to the keys: PICK UP ADAM.  She straightens.  Cut to the screen, full frame: hold on the reminder, then it dissolves to the game with a blank seed.",
        face("eve", "smile"),
        block("s04.b03", "remind", [
            move("calendar", 6, 2),
            click("calendar", 10),
            beat("screen.reminder_opens", 13),
            *typing(reminder, 13),
            beat("screen.reminder_typed", t_adam),
            pose("eve", "bow_left", t_adam + 2, 6, beat="eve_leans_in"),
            {"action": "constrain", "id": "eve_types", "type": "joint_to_point", "who": "eve", "joint": "rwrist",
             "point": [1.0, -1.08], "blend": 4, "at": t_adam + 5},
            *eve_keys,
            beat("screen.pick_up_adam", t_eve),
            drop("eve_types", t_eve + 1),
            pose("eve", "standing_side_left", t_eve + 2, 6),
            tic("adam", "nod", t_eve + 4, 4),
            shot("board", hold),
            beat("screen.hold_reminder", hold, 30)], hold + 30),
        {"action": "release", "id": f"adam_types_{len(reminder)}"},
        block("s04.b03", "dissolve", [
            beat("screen.dissolve_to_game", 0, 15),
            beat("screen.blank_seed", 15)], 22))
    l = "s04.b03.l01a"
    line("s04.b03a", "eve", l, "'Your turn.  Ten games.  Count your wins, then your coins.'  Off screen: the game fills the frame.  (In the room, Eve points at the screen and then at the audience.)",
         a, point([0.3, 1.0], a, L(l) - 6), eve_rests(l, a))

    # ── s04.b04: the end card ───────────────────────────────────────────
    cue("s04.b04", "The end card over the game: PLAY PEBBLE TROUBLE, the URL and a scannable link, the credits.  Eight seconds.",
        block("s04.b04", "end_card", [beat("screen.end_card", 0, 120)], 120))
    return out
