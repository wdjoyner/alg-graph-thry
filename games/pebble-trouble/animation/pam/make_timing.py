"""Write timing.json and the shared mouse choreography from a render.

    python make_timing.py MARKERS.json            # write both files
    python make_timing.py MARKERS.json --check    # are they up to date, and
                                                  # are the footage's
                                                  # constraints met?

The markers say which scene they are of, and each scene has its own files
(SCENES below), so that staging one scene never rewrites another's:

Scene 2 writes  timing.json            every cue, line and beat of the scene
        ../mouse-choreography.json     the mouse moves, clicks, hand stop and
                                       screen events of the staged beats, for
                                       the game footage to match
        and reads  ../board-footage-constraints.json   what the game footage
                                       needs of those times (kept by its maker)
Scene 1 writes  timing-scene1.json and ../mouse-choreography-scene1.json
                                       (moves, a drag, a scroll, clicks, keys
                                       and screen events: the chatbot's reply,
                                       the newsletter, Find, the game's title)
        and reads  ../screen-footage-constraints-scene1.json, if its maker
                                       has written one

MARKERS.json is the editing-marker file PAM's player writes beside a scene's
video when it is rendered with PAM_MARKERS=1 (sceneN.markers.json).  The
character animation and the game footage are made separately; this file is
what the game footage is timed to.  For each cue and line of the scene it
gives the frame the player reached it on, and for each named step beat of a
staged cue (click_load_a, hand_stops_hand, rejected, ...) the frame worked
out from the cue file: the cue's frame, plus the lengths of the timed blocks
before the beat's block, plus the beat's place in its block.

Frames are PAM base frames (15 a second) counted from the first frame of the
scene's video; seconds are frames / 15.  Line identifiers are the script's.

Needs only Python's standard library.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SERIES = HERE.parents[3] / "graph-theory-ai" / "animation" / "series"
sys.path.insert(0, str(SERIES))
from script_tools import parse  # noqa: E402

NO_TIME = {"release", "attach_face", "constrain"}
PHASES = ("anticipation", "action", "reaction", "recovery")


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def room_props():
    """The room's props, as the sidecar has them (the series set
    adams-bedroom, with staging.json's changes: series/make_cast.py)."""
    for step in load(HERE / "pam_sidecar.json"):
        if step.get("action") == "props":
            return step["items"]
    sys.exit("pam_sidecar.json has no props")


def block_beats(step):
    """(length, [(beat, frame in block)]) of a timed parallel or a perform.
    The length is None for a block that gives none (it lasts as long as its
    steps, a spoken line among them)."""
    if step["action"] == "perform":
        start, t = {}, 0
        for ph in PHASES:
            start[ph] = t
            t += step["phases"].get(ph, 0)
        length = t
    else:
        start, length = {}, step.get("frames")      # None: as long as its steps
    beats = [(s["beat"], start.get(s.get("phase"), 0) + s.get("at", 0), s)
             for s in step["do"] if "beat" in s]
    return length, beats


def cue_beats(cue_id, steps):
    """[(beat, frames after the cue starts)]; stops at the first step whose
    length is not stated, and says so if a beat comes after it."""
    out, t, lost = [], 0, None
    for s in steps:
        a = s.get("action")
        if a in NO_TIME or "_comment" in s:
            continue
        if a in ("parallel", "perform") and lost is None:
            length, beats = block_beats(s)
            out += [(b, t + at, st) for b, at, st in beats]
            if length is None:      # a block that lasts as long as a spoken line
                lost = f"block {s.get('id')} states no length"
            else:
                t += length
        else:
            if lost is None:
                lost = f"step {a} has no stated length"
            if "beat" in s or any("beat" in x for x in s.get("do", [])):
                sys.exit(f"cue {cue_id}: a beat follows a step of unknown length ({lost})")
    return out


def build(markers):
    fps = markers["fps"]
    scene = markers["scene"]
    sid = "s%02d" % int(scene.replace("scene", ""))
    script = parse(HERE.parent / "script.fountain")
    cues = load(HERE / "cues" / "animation_cues.json")["cues"]
    audio = load(HERE / "line_audio.json")["lines"]
    ids = [lid for lid in script["lines"] if lid.startswith(sid + ".")]
    said = [m for m in markers["markers"] if m["kind"] == "line"]
    if len(said) != len(ids):
        sys.exit(f"{scene}: {len(said)} lines were spoken, the script has {len(ids)}")

    def sec(f):
        return round(f / fps, 3)

    out = {"_about": [
        "Generated by make_timing.py from a render's editing markers and the cue file; do not edit by hand.",
        "frame counts PAM base frames (15 a second) from the first frame of the scene's video.  A line lasts as long as its recorded clip.",
        "staged is false for a beat whose cue is still a placeholder: its time will change when it is staged."],
        "scene": scene, "fps": fps, "frames": markers["frames"], "seconds": sec(markers["frames"]),
        "cues": [], "beats": [], "lines": []}
    steps_of = {}
    for m in markers["markers"]:
        if m["kind"] != "cue":
            continue
        cue = cues.get(m["label"])
        if cue is None:
            continue
        staged = not str(cue.get("note", "")).startswith("PLACEHOLDER")
        out["cues"].append({"id": m["label"], "frame": m["frame"], "seconds": sec(m["frame"]), "staged": staged})
        if staged:
            for beat, at, step in cue_beats(m["label"], cue["steps"]):
                out["beats"].append({"beat": beat, "cue": m["label"],
                                     "frame": m["frame"] + at, "seconds": sec(m["frame"] + at)})
                steps_of[(beat, m["frame"] + at)] = step
    for lid, m in zip(ids, said):
        line = script["lines"][lid]
        if m["label"].lower() != line["speaker"] or m["note"] != line["text"]:
            sys.exit(f"{lid}: the render spoke {m['note']!r}, the script has {line['text']!r}")
        n = audio[lid]["frames"]
        out["lines"].append({"id": lid, "speaker": line["speaker"], "frame": m["frame"], "frames": n,
                             "seconds": sec(m["frame"]), "end_seconds": sec(m["frame"] + n)})
    return out, steps_of


# ── the mouse choreography shared with the game footage ──────────────────

TARGETS = {
    "rest": "Where the pointer waits: clear of every control (on the setup page before New game, on the board after it).",
    "setup_board": "The Board menu of the setup controls.  The click on it chooses The apprentice's board (one step).",
    "setup_show": "The Pebbles show menu.  The click on it chooses Nothing (face down).",
    "setup_seed": "The Seed box.  The click puts the cursor in it; the 5 is typed (keys).",
    "setup_new_game": "The New game button.",
    "library_a": "The blue pebble A in the Library column.",
    "library_b": "The blue pebble B in the Library column.",
    "button_compute": "The Compute button of row C.",
    "button_inspect": "The Inspect button of row C, with its price on it.",
    "button_forget": "The Forget button of row C.",
    "button_store": "The Store button of row C.",
    "button_submit": "The Submit button.  It is disabled, with the hint 'Store a pebble of C first.' beside it, until a pebble of C is in the Library.",
}
SCREEN = {
    "page_ready": "The page has loaded (Python too) and its setup controls can be used; Coins spent shows 0.",
    "board_chosen": "The Board menu shows The apprentice's board (one step).",
    "show_chosen": "Pebbles show shows Nothing (face down).",
    "seed_is_5": "The Seed box shows 5.",
    "board_appears": "The new game's board is up: A and B feeding C, the goal.",
    "copies_arrive": "The copies of A and B have reached Memory (the library still shows A and B).",
    "c1_appears": "C.1 is in Memory.",
    "rejected": "The message that the inspector REJECTS C.1 can be read.",
    "c1_forgotten": "C.1 is gone from Memory.  Coins spent still shows 5, and the copies of A and B are still in Memory.",
    "c2_appears": "C.2 is in Memory.",
    "accepted": "The message that the inspector ACCEPTS C.2 can be read, and Coins spent shows 8.",
    "insert_certified": "The script's insert begins: the mark on C.2 reads certified.  It lasts until Adam's line starts.",
    "submit_disabled": "Nothing has changed: Submit is disabled.  The hint beside it can be read: Store a pebble of C first.  The second click, half a second later, changes nothing either.",
    "c_stored": "A pebble of C is in the Library, and Coins spent shows 9.",
    "goal_reached": "The banner can be read: The goal is reached, for 9 coins.",
    "panel_opens": "The panel The pebbles turned over has opened below.  The pebbles in the table stay face down.",
    "replay_begins": "The editorial replay of the two attempts begins (the overlays 2 + 3 = 6, then 2 + 3 = 5).  It has until Adam's next line starts: four seconds.",
}
CLICK_HOLD = 2          # base frames between a click's press and its release
ORIGIN = "s02.b01"      # the sequence's times are counted from this cue (s02.b03 until the opening was staged)

# ── scene 1: the chatbot's reply, the newsletter, Find, the game's title ──
TARGETS_1 = {
    "rest": "Where the pointer waits: clear of the reply's text, and of everything that can be clicked.",
    "newsletter": "The school newsletter where it first is (its window's title bar, low on the screen or behind the reply): where Adam takes hold of it.",
    "newsletter_placed": "The same title bar once the newsletter is beside the reply: where he lets go.",
    "pebble_trouble_link": "The link to Pebble Trouble that Eve points at, near the top of the screen (a bookmark, say).  The click opens the game in a new tab.",
}
FOCUS_1 = {
    "newsletter": "The newsletter's window, which has the keyboard after the drag: Ctrl+F opens its Find box.",
    "find_box": "The newsletter's Find box.  The letters typed spell chess; Enter runs the search.",
}
SCREEN_1 = {
    "reply_up": "The chatbot's reply fills the screen and can be read: CHESS CLUB MEETS FRIDAY.",
    "newsletter_beside_reply": "The newsletter is beside the reply, both readable.",
    "pages_scrolled": "The newsletter has rolled by, pages of it, and is still; no chess club is in sight.",
    "find_box_opens": "The Find box is open in the newsletter, empty.",
    "one_match": "Find shows one match and the newsletter has jumped to it: THURSDAY, highlighted.",
    "insert_thursday_friday": "The script's insert begins: the newsletter's THURSDAY beside the reply's FRIDAY.  It lasts until Adam's line starts.",
    "title_fills": "The new tab is up and the title PEBBLE TROUBLE fills the screen.",
}
SCENES = {
    "scene2": {"timing": "timing.json", "choreography": "mouse-choreography.json",
               "constraints": "board-footage-constraints.json"},
    "scene1": {"timing": "timing-scene1.json", "choreography": "mouse-choreography-scene1.json",
               "constraints": "screen-footage-constraints-scene1.json"},
    "scene3": {"timing": "timing-scene3.json", "choreography": "mouse-choreography-scene3.json",
               "constraints": "board-footage-constraints-scene3.json"},
    "scene4": {"timing": "timing-scene4.json", "choreography": "mouse-choreography-scene4.json",
               "constraints": "screen-footage-constraints-scene4.json"},
}
# What fills the frame when each scene opens (Draft 10): the room, or the
# game.  shot.<frame> beats change it (tools/build_cues.py, CUTS).
FIRST_FRAME = {"scene1": "room", "scene2": "board", "scene3": "room", "scene4": "room"}
SHOTS_ABOUT = (
    "shots and frames (Draft 10): what fills the frame, and when it changes.  frame room: the room, with the screen laid "
    "over the monitor.  frame board: the game fills the whole frame, and the lines over it are off screen (O.S.).  "
    "push_in: from start to end the camera moves in on the monitor until the screen fills the frame; the screen's "
    "footage, laid over the monitor, grows with it.  dissolve: the room dissolves to the game over the dissolve's "
    "length, from start.  A cut takes no time.  frames lists the stretches of one frame from the start of the scene's "
    "video to its end; the room stretches are the character animation's, the board stretches the footage's.  Over the "
    "board, zoom in on the part a line is about (the script's note).")


def choreography_3(timing, steps_of):
    """Scene 3's choreography (the classic board, played twice): moves,
    clicks, the key typed and what the screen must show, from the step
    beats of its cues.  The targets and screen events are described in
    tools/scene3_cues.py."""
    sys.path.insert(0, str(HERE / "tools"))
    import scene3_cues
    targets, shown = scene3_cues.target_notes(), scene3_cues.SCREEN_NOTES
    fps = timing["fps"]
    origin = next(c["frame"] for c in timing["cues"] if c["id"] == "s03.b01")
    rest_x = room_props()["mouse"]["x"]

    def t(frame):
        return round((frame - origin) / fps, 3)

    moves, clicks, keys, screen = [], [], [], []
    at, x_at, xs = "rest", rest_x, {"rest": rest_x}
    for b in sorted(timing["beats"], key=lambda b: b["frame"]):
        name, frame = b["beat"], b["frame"]
        step = steps_of[(name, frame)]
        kind = name.split(".")
        if name.startswith("mouse.move."):
            target, partial = kind[2], kind[-1] == "partial"
            if target not in targets:
                sys.exit(f"{b['cue']}: a move to {target}, which scene3_cues.target_notes does not name")
            end, x_end = frame + step["frames"], step["attached"]["x"]
            moves.append({"from": at, "to": target, "start": t(frame), "end": t(end),
                          "start_frame": frame, "end_frame": end, "reaches_target": not partial,
                          "_x0": x_at, "_x1": x_end})
            if not partial:
                xs[target] = x_end
            x_at, at = x_end, (target if not partial else f"short of {target}")
        elif name.startswith("mouse.click."):
            if at != kind[2]:
                sys.exit(f"{b['cue']}: a click on {kind[2]} while the pointer is at {at}")
            clicks.append({"on": kind[2], "press": t(frame), "release": t(frame + CLICK_HOLD),
                           "press_frame": frame, "release_frame": frame + CLICK_HOLD})
        elif name.startswith("key."):
            if at != kind[2]:
                sys.exit(f"{b['cue']}: a key typed into {kind[2]} while the pointer is at {at}")
            keys.append({"key": kind[1], "into": kind[2], "press": t(frame), "press_frame": frame})
        elif name.startswith("screen."):
            ev = name.split(".", 1)[1]
            end = frame + step["frames"]
            screen.append({"event": ev, "by": t(frame), "frame": frame,
                           **({"until": t(end), "until_frame": end} if step["frames"] > 1 else {}),
                           "what": shown[ev]})
    for m in moves:
        x0, x1 = m.pop("_x0"), m.pop("_x1")
        full = xs.get(m["to"], x1) - x0
        m["fraction_of_path"] = 1.0 if m["reaches_target"] else (round((x1 - x0) / full, 2) if full else 0.0)
    lines = [{"id": l["id"], "speaker": l["speaker"], "start": t(l["frame"]),
              "end": t(l["frame"] + l["frames"])} for l in timing["lines"]]
    eve = next(c["frame"] for c in timing["cues"] if c["id"] == "s03.b13")
    return {"_about": [
        "The mouse choreography of scene 3 (s03.b01 to s03.b15d), shared by the character animation and the game footage.  Generated by pam/make_timing.py from the cue file and a render of scene 3; do not edit by hand.  To ask for a change, write board-footage-constraints-scene3.json beside this file (the format of board-footage-constraints.json).",
        "It has the form of mouse-choreography.json (scene 2), without hand_stop.  Two games are played on the classic board with seed 2: Adam's, from the origin, and Eve's, from eves_game_starts.  Adam has the mouse in both: in hers, Eve points at each row and calls the move, and he clicks it.",
        "Times are seconds from the first frame of the cue s03.b01 (origin).  The _frame values are PAM base frames (15 a second) from the first frame of scene 3's video.",
        "A move goes from one target to another.  reaches_target false: the move is interrupted, because Eve speaks; the pointer stops short of the target (fraction_of_path) and stands there until the next move in this file starts from it.  There are two, toward Forget on A and toward Forget on B.",
        "A click is on the target the pointer is resting on; press and release are 2 frames apart.  keys: the 2 typed into the Seed box.",
        "screen lists what the footage must show by a given time, because a character reacts to it or speaks of it then.  An event with until is one of the script's inserts, freezes or holds: the room is held from by to until for it.",
        "lines gives each spoken line's start and end, for the cuts.  The pointer does nothing that is not listed: between events it stands still.",
        "In a constraints file, the second move to a target, click on it or key into it is TARGET#2 (click:a_load#2.press is Eve's game), as are screen events that happen twice (screen:board_appears is Adam's game; the constraint names only the last one that carries a name, so name Eve's by its click).",
        "Where Eve's arm is aimed on the screen is in pam/layout.json (scene3_points): proposed places, to be corrected there when the footage of the classic board exists."],
        "format": 1, "fps": fps, "scene": timing["scene"],
        "origin": {"cue": "s03.b01", "scene_frame": origin, "scene_seconds": round(origin / fps, 3)},
        "length": t(timing["frames"]),
        "eves_game_starts": t(eve),
        "targets": {k: v for k, v in targets.items() if k == "rest" or any(m["to"] == k for m in moves)},
        "moves": moves, "clicks": clicks, "keys": keys, "screen": screen, "lines": lines}


def choreography_1(timing, steps_of):
    """Scene 1's choreography: what the mouse and keys do and what the
    screen must show, from the step beats of its cues."""
    fps = timing["fps"]
    origin = next(c["frame"] for c in timing["cues"] if c["id"] == "s01.b01")
    rest_x = room_props()["mouse"]["x"]

    def t(frame):
        return round((frame - origin) / fps, 3)

    moves, clicks, keys, screen, drags, scrolls, crossings = [], [], [], [], [], [], []
    at, held = "rest", None
    for b in sorted(timing["beats"], key=lambda b: b["frame"]):
        name, frame = b["beat"], b["frame"]
        step = steps_of[(name, frame)]
        kind = name.split(".")
        if name.startswith("mouse.move."):
            end = frame + step["frames"]
            moves.append({"from": at, "to": kind[2], "start": t(frame), "end": t(end),
                          "start_frame": frame, "end_frame": end, "reaches_target": True,
                          "fraction_of_path": 1.0, "button_held": held is not None})
            at = kind[2]
        elif name.startswith("mouse.click."):
            if at != kind[2]:
                sys.exit(f"{b['cue']}: a click on {kind[2]} while the pointer is at {at}")
            clicks.append({"on": kind[2], "press": t(frame), "release": t(frame + CLICK_HOLD),
                           "press_frame": frame, "release_frame": frame + CLICK_HOLD})
        elif name.startswith("mouse.down."):
            if at != kind[2] or held:
                sys.exit(f"{b['cue']}: the button goes down on {kind[2]} while the pointer is at {at}")
            held = {"from": kind[2], "press": t(frame), "press_frame": frame}
        elif name.startswith("mouse.up."):
            if at != kind[2] or not held:
                sys.exit(f"{b['cue']}: the button comes up on {kind[2]} while the pointer is at {at}")
            held.update(to=kind[2], release=t(frame), release_frame=frame)
            drags.append({k: held[k] for k in ("from", "to", "press", "release", "press_frame", "release_frame")})
            held = None
        elif name.startswith("mouse.scroll."):
            end = frame + step["frames"]
            scrolls.append({"on": kind[2], "start": t(frame), "end": t(end),
                            "start_frame": frame, "end_frame": end})
        elif name.startswith("key."):
            if kind[2] not in FOCUS_1:
                sys.exit(f"{b['cue']}: a key typed into {kind[2]}, which FOCUS_1 does not name")
            keys.append({"key": kind[1], "into": kind[2], "press": t(frame), "press_frame": frame})
        elif name.startswith("screen."):
            ev = name.split(".", 1)[1]
            screen.append({"event": ev, "by": t(frame), "frame": frame, "what": SCREEN_1[ev]})
        elif name == "eve_walks_round":
            # Eve crosses in front of the screen on her way round the desk.
            # The walk eases in and out, so the times are padded by 6 frames.
            lay, mon = load(HERE / "layout.json"), room_props()["screen"]
            x0, x1, n = lay["scene1_eve"]["start_x"], step["x"], step["frames"]
            left, right = mon["x"] - mon["width"] / 2 - 0.6, mon["x"] + mon["width"] / 2 + 0.6
            f0 = frame + max(int(n * (left - x0) / (x1 - x0)) - 6, 0)
            f1 = frame + min(int(n * (right - x0) / (x1 - x0)) + 6, n)
            crossings.append({"who": "eve", "walk_start": t(frame), "walk_end": t(frame + n),
                              "start": t(f0), "end": t(f1), "start_frame": f0, "end_frame": f1,
                              "what": "Eve walks from behind Adam to the right end of the desk, on the audience's side.  Between start and end she is in front of the screen (padded): footage laid over the screen must go behind her there, or the film must be on the room."})
    if held:
        sys.exit("a drag in scene 1 never ends")
    lines = [{"id": l["id"], "speaker": l["speaker"], "start": t(l["frame"]),
              "end": t(l["frame"] + l["frames"])} for l in timing["lines"]]
    return {"_about": [
        "The screen choreography of scene 1 (s01.b01 to s01.b05a), shared by the character animation and whoever makes the screen's contents.  Generated by pam/make_timing.py from the cue file and a render of scene 1; do not edit by hand.  To ask for a change, write screen-footage-constraints-scene1.json beside this file (the format of board-footage-constraints.json).",
        "It has the form of mouse-choreography.json (scene 2), with these differences: there is no hand_stop; drags and scrolls are new; a move made with the button held has button_held true; keys go to the thing that has the keyboard (focus), not to what the pointer is on; lines gives each spoken line's start and end, for the cuts.",
        "Adam's hand moves the mouse on these times in the character animation, and his free hand goes to the keys from the first key to the last.  He has the mouse throughout, as in scene 2: Eve tells him what to open and he opens it.",
        "Times are seconds from the first frame of the cue s01.b01 (origin).  The _frame values are PAM base frames (15 a second) from the first frame of scene 1's video.",
        "A drag: the button goes down at press on the target from, the pointer moves (the move with button_held true), and the button comes up at release on the target to.  A scroll: the wheel rolls from start to end with the pointer over the thing named.",
        "screen lists what the screen must show by a given time, because a character reacts to it or speaks of it then.  The pointer does nothing that is not listed: between events it stands still.",
        "screen_crossed says when a character is in front of the screen.  Eve starts behind Adam's chair and walks round the desk, in front of him and of the screen, while she explains the context window (s01.b04a); she is at the right end of the desk, where scene 2 finds her, when that line ends.",
        "Where Eve's arm is aimed on the screen is in pam/layout.json (scene1_points): proposed places, to be corrected there if the screen is laid out otherwise."],
        "format": 1, "fps": fps, "scene": timing["scene"],
        "origin": {"cue": "s01.b01", "scene_frame": origin, "scene_seconds": round(origin / fps, 3)},
        "length": t(timing["frames"]),
        "targets": TARGETS_1, "focus": FOCUS_1,
        "moves": moves, "drags": drags, "scrolls": scrolls, "clicks": clicks, "keys": keys,
        "screen": screen, "screen_crossed": crossings, "lines": lines}


def shot_list(timing, steps_of, origin, first):
    """(shots, frames): each change of frame, and the stretches of one
    frame from the start of the scene's video to its end."""
    fps = timing["fps"]

    def t(frame):
        return round((frame - origin) / fps, 3)

    shots, frames, cur, since = [], [], first, 0
    for b in sorted(timing["beats"], key=lambda b: b["frame"]):
        if not b["beat"].startswith("shot."):
            continue
        step, f = steps_of[(b["beat"], b["frame"])], b["frame"]
        kind, how = b["beat"].split(".", 1)[1], step.get("transition", "cut")
        n = step.get("frames", step.get("shot_frames", 0))
        shots.append({"to": kind, "transition": how, "start": t(f), "end": t(f + n),
                      "start_frame": f, "end_frame": f + n, "cue": b["cue"]})
        if kind != cur:
            frames.append({"frame": cur, "start": t(since), "end": t(f), "start_frame": since, "end_frame": f})
            if n:
                frames.append({"frame": how, "start": t(f), "end": t(f + n), "start_frame": f, "end_frame": f + n})
            cur, since = kind, f + n
    end = timing["frames"]
    frames.append({"frame": cur, "start": t(since), "end": t(end), "start_frame": since, "end_frame": end})
    return shots, frames


def choreography_4(timing, steps_of):
    """Scene 4's choreography: the chatbot's tab, the drag, Find, the
    scroll, the reminder (Adam's keys and Eve's), the dissolve to the game
    and the end card, from the step beats of its cues."""
    sys.path.insert(0, str(HERE / "tools"))
    import scene4_cues
    fps = timing["fps"]
    origin = next(c["frame"] for c in timing["cues"] if c["id"] == "s04.b01")

    def t(frame):
        return round((frame - origin) / fps, 3)

    moves, clicks, keys, screen, drags, scrolls = [], [], [], [], [], []
    at, held = "rest", None
    for b in sorted(timing["beats"], key=lambda b: b["frame"]):
        name, frame = b["beat"], b["frame"]
        step = steps_of[(name, frame)]
        kind = name.split(".")
        if name.startswith("mouse.move."):
            end = frame + step["frames"]
            if kind[2] not in scene4_cues.TARGET_NOTES:
                sys.exit(f"{b['cue']}: a move to {kind[2]}, which scene4_cues.TARGET_NOTES does not name")
            moves.append({"from": at, "to": kind[2], "start": t(frame), "end": t(end),
                          "start_frame": frame, "end_frame": end, "reaches_target": True,
                          "fraction_of_path": 1.0, "button_held": held is not None})
            at = kind[2]
        elif name.startswith("mouse.click."):
            if at != kind[2]:
                sys.exit(f"{b['cue']}: a click on {kind[2]} while the pointer is at {at}")
            clicks.append({"on": kind[2], "press": t(frame), "release": t(frame + CLICK_HOLD),
                           "press_frame": frame, "release_frame": frame + CLICK_HOLD})
        elif name.startswith("mouse.down."):
            held = {"from": kind[2], "press": t(frame), "press_frame": frame}
        elif name.startswith("mouse.up."):
            held.update(to=kind[2], release=t(frame), release_frame=frame)
            drags.append({k: held[k] for k in ("from", "to", "press", "release", "press_frame", "release_frame")})
            held = None
        elif name.startswith("mouse.scroll."):
            end = frame + step["frames"]
            scrolls.append({"on": kind[2], "lines": 1, "start": t(frame), "end": t(end),
                            "start_frame": frame, "end_frame": end})
        elif name.startswith("key."):
            into, by = (kind[2][:-4], "eve") if kind[2].endswith("_eve") else (kind[2], "adam")
            if into not in scene4_cues.FOCUS_NOTES:
                sys.exit(f"{b['cue']}: a key typed into {into}, which scene4_cues.FOCUS_NOTES does not name")
            keys.append({"key": kind[1], "into": into, "typed_by": by, "press": t(frame), "press_frame": frame})
        elif name.startswith("screen."):
            ev = name.split(".", 1)[1]
            end = frame + step["frames"]
            screen.append({"event": ev, "by": t(frame), "frame": frame,
                           **({"until": t(end), "until_frame": end} if step["frames"] > 1 else {}),
                           "what": scene4_cues.SCREEN_NOTES[ev]})
    if held:
        sys.exit("a drag in scene 4 never ends")
    lines = [{"id": l["id"], "speaker": l["speaker"], "start": t(l["frame"]),
              "end": t(l["frame"] + l["frames"])} for l in timing["lines"]]
    return {"_about": [
        "The screen choreography of scene 4 (s04.b01 to s04.b04), shared by the character animation and whoever makes the screen's contents.  Generated by pam/make_timing.py from the cue file and a render of scene 4; do not edit by hand.  To ask for a change, write screen-footage-constraints-scene4.json beside this file (the format of board-footage-constraints.json).",
        "It has the form of mouse-choreography-scene1.json: moves, a drag, a scroll, clicks, keys and screen events, and each line's start and end.  Keys go to the thing that has the keyboard (focus); typed_by says whose hand: Adam types CHESS CLUB 4PM into the reminder, and Eve, leaning in, adds PICK UP ADAM.  space is the space bar.",
        "Times are seconds from the first frame of the cue s04.b01 (origin).  The _frame values are PAM base frames (15 a second) from the first frame of scene 4's video.",
        "screen lists what the screen must show by a given time, because a character reacts to it or speaks of it then; an event with until is held from by to until.  The pointer does nothing that is not listed: between events it stands still.",
        "The scene is in the room until the hold on the reminder (s04.b03): there the film cuts to the screen full frame, the reminder dissolves to the game with a blank seed, Eve's last line is off screen, and the end card holds eight seconds to the end of the film."],
        "format": 1, "fps": fps, "scene": timing["scene"],
        "origin": {"cue": "s04.b01", "scene_frame": origin, "scene_seconds": round(origin / fps, 3)},
        "length": t(timing["frames"]),
        "targets": {k: v for k, v in scene4_cues.TARGET_NOTES.items() if k == "rest" or any(m["to"] == k for m in moves)},
        "focus": scene4_cues.FOCUS_NOTES,
        "moves": moves, "drags": drags, "scrolls": scrolls, "clicks": clicks, "keys": keys,
        "screen": screen, "lines": lines}


def choreography(timing, steps_of):
    """The mouse choreography of the staged beats, from their step beats."""
    fps = timing["fps"]
    origin = next(c["frame"] for c in timing["cues"] if c["id"] == ORIGIN)
    rest_x = room_props()["mouse"]["x"]

    def t(frame):
        return round((frame - origin) / fps, 3)

    moves, clicks, keys, screen, stop = [], [], [], [], {}
    at, x_at = "rest", rest_x          # where the pointer is, and the mouse
    for b in sorted(timing["beats"], key=lambda b: b["frame"]):
        name, frame = b["beat"], b["frame"]
        step = steps_of[(name, frame)]
        if name.startswith("mouse.move."):
            parts = name.split(".")
            target, partial = parts[2], parts[-1] == "partial"
            end = frame + step["frames"]
            x_end = step["attached"]["x"]
            if moves and moves[-1]["to"] == target and moves[-1]["end_frame"] == frame \
                    and not moves[-1]["reaches_target"]:
                m = moves[-1]                    # one move, written in two cues
                m["end_frame"], m["end"] = end, t(end)
            else:
                m = {"from": at, "to": target, "start": t(frame), "end": t(end),
                     "start_frame": frame, "end_frame": end, "_x0": x_at}
                moves.append(m)
            m["reaches_target"] = not partial
            m["_x1"] = x_end
            x_at = x_end
            at = target if not partial else f"short of {target}"
        elif name.startswith("mouse.click."):
            target = name.split(".")[2]
            if at != target:
                sys.exit(f"{b['cue']}: a click on {target} while the pointer is at {at}")
            clicks.append({"on": target, "press": t(frame), "release": t(frame + CLICK_HOLD),
                           "press_frame": frame, "release_frame": frame + CLICK_HOLD})
        elif name.startswith("key."):
            _, key, target = name.split(".")
            if at != target:
                sys.exit(f"{b['cue']}: a key typed into {target} while the pointer is at {at}")
            keys.append({"key": key, "into": target, "press": t(frame), "press_frame": frame})
        elif name == "mouse.stop.begin":
            stop.update(start=t(frame), start_frame=frame)
        elif name == "mouse.stop.end":
            stop.update(end=t(frame), end_frame=frame)
        elif name.startswith("screen."):
            ev = name.split(".", 1)[1]
            screen.append({"event": ev, "by": t(frame), "frame": frame, "what": SCREEN[ev]})
    if set(stop) != {"start", "start_frame", "end", "end_frame"}:
        sys.exit("the cues need both mouse.stop.begin and mouse.stop.end")
    # how far along its path an interrupted move got, from the mouse on the desk
    xs = {"rest": rest_x}
    for m in moves:
        if m["reaches_target"]:
            xs[m["to"]] = m["_x1"]
    for m in moves:
        x0, x1 = m.pop("_x0"), m.pop("_x1")
        if m["reaches_target"]:
            m["fraction_of_path"] = 1.0
        else:
            full = xs[m["to"]] - x0
            m["fraction_of_path"] = round((x1 - x0) / full, 2) if full else 0.0
    stop["pointer"] = ("Held still where the interrupted move left it, short of the Compute "
                       "button and not on it, from start to end.  It does not move again "
                       "before the next move in this file starts.")
    beat_8 = next(c["frame"] for c in timing["cues"] if c["id"] == "s02.b08")
    lines = [{"id": l["id"], "speaker": l["speaker"], "start": t(l["frame"]),
              "end": t(l["frame"] + l["frames"])} for l in timing["lines"]]
    return {"_about": [
        "The mouse choreography of scene 2 (s02.b01 to s02.b11d), for Draft 10.  Draft 10 adds lines over the board (s02.b05.l03 to l07, s02.b07.l06), so every time from s02.b05 on is later than in Draft 9's file.  Shared by the character animation and the game footage.  Generated by pam/make_timing.py from the cue file and a render of scene 2; do not edit by hand.  To ask for a change, edit board-footage-constraints.json beside this file.",
        "Adam's hand moves the mouse on these times in the character animation.  The pointer in the game footage should start and end each move, press and release each click, and stand still through Adam's hesitation (hand_stop), on the same times.",
        "Times are seconds from the first frame of the cue s02.b01 (origin; it was s02.b03 until the scene's opening was staged on December 18, 2026, so every time is larger than before by the length of the opening).  The _frame values are PAM base frames (15 a second) from the first frame of scene 2's video, for whoever reads the two renders side by side.",
        "A move goes from one target to another.  reaches_target false: the move is interrupted (Adam hesitates at Eve's warning; until Draft 8 her hand stopped his, and the key hand_stop keeps its name so that tools reading this file need no change); fraction_of_path says how far along the straight path from its start to its target the pointer is when it stops.",
        "A click is on the target the pointer is resting on.  press and release are 2 frames apart.",
        "keys lists what is typed, and into which target; the pointer is resting on that target.",
        "screen lists what the footage must show by a given time, because a character reacts to it then.",
        "The pointer does nothing that is not listed: between events it stands still.",
        "length is the end of the scene.  beat_8_starts is where the cue s02.b08 starts (Adam takes the mouse again, and the game fills the frame again).  Adam's hand is off the mouse from the rejection to beat_8_starts, and after Eve's last line; the pointer stands still then.  From the banner to the end of the scene the finished game stays on the screen (Draft 9: he no longer clicks over to the chatbot and back).",
        "lines gives each spoken line's start and end, for the cuts.",
        "In board-footage-constraints.json, the second move to a target, click on it or key into it is named TARGET#2, the third TARGET#3 (click:button_submit#2.press); the first keeps the plain name, so the constraints already written still mean what they meant."],
        "format": 1, "fps": fps, "scene": timing["scene"],
        "origin": {"cue": ORIGIN, "scene_frame": origin, "scene_seconds": round(origin / fps, 3)},
        "length": t(timing["frames"]),
        "beat_8_starts": t(beat_8),
        "targets": TARGETS,
        "moves": moves, "clicks": clicks, "keys": keys, "hand_stop": stop, "screen": screen,
        "lines": lines}


def events(ch):
    """Every named instant of a choreography: name -> seconds.  The first
    move to a target, click on it or key into it has the plain name; the
    second is TARGET#2, the third TARGET#3 (click:button_submit#2.press)."""
    out, seen = {}, {}

    def nth(kind, name):
        seen[kind, name] = seen.get((kind, name), 0) + 1
        return name if seen[kind, name] == 1 else f"{name}#{seen[kind, name]}"

    for m in ch["moves"]:
        tag = nth("move", m["to"] + ("" if m["reaches_target"] else ".partial"))
        out[f"move:{tag}.start"], out[f"move:{tag}.end"] = m["start"], m["end"]
    for c in ch["clicks"]:
        on = nth("click", c["on"])
        out[f"click:{on}.press"], out[f"click:{on}.release"] = c["press"], c["release"]
    for k in ch.get("keys", []):
        out[f"key:{nth('key', k['key'] + '.' + k['into'])}"] = k["press"]
    if "hand_stop" in ch:
        out["hand_stop.start"], out["hand_stop.end"] = ch["hand_stop"]["start"], ch["hand_stop"]["end"]
    for d in ch.get("drags", []):
        out[f"drag:{d['from']}.press"], out[f"drag:{d['to']}.release"] = d["press"], d["release"]
    for sc in ch.get("scrolls", []):
        out[f"scroll:{sc['on']}.start"], out[f"scroll:{sc['on']}.end"] = sc["start"], sc["end"]
    for s in ch["screen"]:
        out[f"screen:{s['event']}"] = s["by"]
    return out


def unmet(ch, name="board-footage-constraints.json"):
    """The constraints of the footage's constraints file that *ch* breaks."""
    path = HERE.parent / name
    if not path.exists():
        return []
    ev, bad = events(ch), []
    for c in load(path).get("constraints", []):
        a, b = c["from"], c["to"]
        if a not in ev or b not in ev:
            bad.append(f"constraint names an unknown event: {a if a not in ev else b}")
            continue
        gap = round(ev[b] - ev[a], 3)
        if "min_seconds" in c and gap < c["min_seconds"]:
            bad.append(f"{a} to {b} is {gap} s; the footage needs at least {c['min_seconds']} s ({c.get('why', '')})")
        if "max_seconds" in c and gap > c["max_seconds"]:
            bad.append(f"{a} to {b} is {gap} s; the footage allows at most {c['max_seconds']} s ({c.get('why', '')})")
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("markers")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    timing, steps_of = build(load(a.markers))
    files = SCENES.get(timing["scene"])
    if files is None:
        sys.exit(f"{timing['scene']}: no choreography is written for this scene yet (SCENES)")
    ch = {"scene1": choreography_1, "scene2": choreography, "scene3": choreography_3,
          "scene4": choreography_4}[timing["scene"]](timing, steps_of)
    shots, frames = shot_list(timing, steps_of, ch["origin"]["scene_frame"], FIRST_FRAME[timing["scene"]])
    ch["_about"].append(SHOTS_ABOUT)
    ch.update(first_frame=FIRST_FRAME[timing["scene"]], shots=shots, frames=frames)
    shots0, frames0 = shot_list(timing, steps_of, 0, FIRST_FRAME[timing["scene"]])   # seconds of the video
    timing.update(first_frame=FIRST_FRAME[timing["scene"]], shots=shots0, frames_shown=frames0)
    outputs = [(HERE / files["timing"], timing), (HERE.parent / files["choreography"], ch)]
    texts = [(p, json.dumps(o, indent=1, ensure_ascii=False) + "\n") for p, o in outputs]
    bad = unmet(ch, files["constraints"])
    if a.check:
        for p, text in texts:
            if not p.exists() or p.read_text(encoding="utf-8") != text:
                sys.exit(f"{p.name} is not what make_timing.py writes from these markers")
        if bad:
            sys.exit("\n".join(bad))
        print(f"{files['timing']} and {files['choreography']} are up to date; the footage's constraints are met")
        return
    for p, text in texts:
        p.write_text(text, encoding="utf-8")
        print("wrote", p)
    for line in bad:
        print("NOT MET:", line)
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
