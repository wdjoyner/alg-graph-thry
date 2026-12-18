"""Write a PAM project's cast from the series' character designs.

    python make_cast.py --project DIR            # write DIR/pam_sidecar.json
    python make_cast.py --project DIR --check    # is it what would be written?
    python make_cast.py --sheet OUT.json         # a character sheet to render:
                                                 # front and both sides
    python make_cast.py --sheet OUT.json --expressions   # every expression
                                                 # (PAM_CAMERA_MODE=0, so the
                                                 # frame is the plain stage)

Adam and Eve are designed once, in characters_pam.json (style guide A-3:
one design everywhere).  A project says only where they stand and how big
its stage is, in DIR/staging.json:

    {"scale": 0.68,
     "characters": {"adam": {"offset": [-2.0, 0, 0], "pose": "standing_side"},
                    "eve": {"offset": [1.5, 0, 0], "facing": "left"}},
     "props": {"desk": {"type": "desk", "x": 0.0}}}

"scale" is the stage scale of a figure of height 1; each character's size
is that times its "height" in characters_pam.json.  A character's entry
may hold any cast key of PAM's (offset, pose, facing, depth, follow, ...);
the design's keys (build, colors, outfit, style, expressions) cannot be
overridden there, and this program says so if staging.json tries.  "props"
is copied into the sidecar as it is.

A project may name a reusable set of the series, "set": "adams-bedroom",
which is sets/adams-bedroom.json here: its props come first, then the
project's.  A project prop with a set prop's name replaces it, and one of
{"type": null} drops it.  The set's "scale" must be the project's.  The
set's "rt" (or the project's "props_rt") is how long each prop takes to
fade in at the start of a scene; 0 puts the room there at once.

The sidecar it writes holds a comment, the faces, the cast and the props.
A project that keeps a continuity ledger in its sidecar should not use
--project as it stands: the ledger is not carried over.

Needs only Python's standard library.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FRONT_FACE = 1.2     # PAM draws a front-view head narrower than a profile;
                     # this keeps the head the same size when it turns
DESIGN_KEYS = ("figure_type", "build", "gender", "torso_color", "outfit", "shape",
               "style", "expressions", "scale")


def designs():
    return json.loads((HERE / "characters_pam.json").read_text(encoding="utf-8"))


def style_of(design, ink, lift=0.0):
    """The PAM style of a figure: skin-colored joints, dark outlines, a
    dark speech bubble outline with dark text."""
    skin = design["skin"]
    return {
        "head_label": "",
        "edge_color": ink, "edge_width": 4.0,
        "node_color": skin, "node_stroke": ink,
        "head_color": skin, "head_stroke": ink,
        "bubble_color": ink, "bubble_text_color": "#1f2428",
        "bubble_lift": round(lift, 3),
    }


def face_key(name, expression=None):
    return name if not expression else f"{name}_{expression}"


def cast_entry(name, design, ink, scale, placement, bubble_lift=0.0):
    clash = sorted(k for k in placement if k in DESIGN_KEYS)
    if clash:
        raise SystemExit(f"staging.json: {name}: {', '.join(clash)} belong to "
                         "the design (characters_pam.json), not to a project")
    k = round(scale * design["height"], 4)
    entry = dict(design["cast"])
    entry["scale"] = {"sy": k, "sx": k, "anchor": "lankle"}
    entry["style"] = style_of(design, ink, bubble_lift * scale)
    entry["expressions"] = {face_key(name, e): dict(v)
                            for e, v in design["expressions"].items()}
    entry.update(placement)
    return entry


def faces(d):
    return {name: {**c["face"], "skin": c["skin"]}
            for name, c in d["characters"].items()}


def attach_face(d, name, stage_scale, view="front", expression=None):
    """The step that draws a character's head (front, lside or rside) on a
    stage of the given scale (the project's staging.json "scale")."""
    k = d["head"] * stage_scale * (FRONT_FACE if view == "front" else 1.0)
    return {"action": "attach_face", "who": name,
            "image": face_key(name, expression), "view": view,
            "scale": round(k, 3)}


def set_props(staging):
    """The project's props, after those of the set it names, if any."""
    props = {}
    if staging.get("set"):
        path = HERE / "sets" / f"{staging['set']}.json"
        if not path.exists():
            raise SystemExit(f"staging.json: no set {staging['set']!r} ({path})")
        the_set = json.loads(path.read_text(encoding="utf-8"))
        if the_set.get("scale") not in (None, staging["scale"]):
            raise SystemExit(f"staging.json: the set {staging['set']!r} is drawn "
                             f"for scale {the_set['scale']}, not {staging['scale']}")
        props.update(the_set["props"])
    for name, item in (staging.get("props") or {}).items():
        if isinstance(item, dict) and "type" in item and item["type"] is None:
            props.pop(name, None)
        else:
            props[name] = item
    return props


def set_rt(staging):
    """The set's "rt": how long each of its props takes to fade in (0: the
    room is there at once).  None: PAM's default (half a second each)."""
    if not staging.get("set"):
        return None
    return json.loads((HERE / "sets" / f"{staging['set']}.json").read_text(encoding="utf-8")).get("rt")


def sidecar(staging):
    d = designs()
    scale = staging["scale"]
    cast = {}
    for name, placement in staging.get("characters", {}).items():
        if name not in d["characters"]:
            raise SystemExit(f"staging.json: no design for {name!r}")
        cast[name] = cast_entry(name, d["characters"][name], d["ink"], scale, placement,
                                d.get("bubble_lift", 0.0))
    out = [{"_comment": [
        "Written by graph-theory-ai/animation/series/make_cast.py from "
        "series/characters_pam.json and this project's staging.json; do not "
        "edit by hand.",
        f"Designs: {d['status']} (characters_pam.json)."]},
        {"action": "faces", "characters": {n: f for n, f in faces(d).items() if n in cast}},
        {"action": "cast", "characters": cast}]
    props = set_props(staging)
    if props:
        step = {"action": "props", "items": props}
        rt = staging.get("props_rt", set_rt(staging))
        if rt is not None:
            step["rt"] = rt
        out.append(step)
    return out


def dumps(obj):
    return json.dumps(obj, indent=1, ensure_ascii=False) + "\n"


SHEET_SCALE = 0.6       # fits six figures across the plain stage


def sheet(expressions=False):
    """A scene that shows each character from the front and from both
    sides; with *expressions*, each character from the front in every
    expression.  Left to right in the order of characters_pam.json."""
    d = designs()
    ink = d["ink"]
    all_faces = faces(d)
    for name, c in d["characters"].items():     # every expression, spelled out
        for e, v in c["expressions"].items():
            all_faces[face_key(name, e)] = {**all_faces[name], **v}
    rows = []
    for name, c in d["characters"].items():
        if expressions:
            rows += [(name, c, "standing_front", "front", e, None)
                     for e in [None] + list(c["expressions"])]
        else:
            rows += [(name, c, "standing_front", "front", None, None),
                     (name, c, "standing_side", "rside", None, "right"),
                     (name, c, "standing_side_left", "lside", None, "left")]
    step = 13.0 / len(rows)
    cast, show = {}, []
    for i, (name, c, pose, view, expr, facing) in enumerate(rows):
        who = f"{name}{i}"
        place = {"pose": pose, "offset": [round(-6.5 + step * (i + 0.5), 2), 0, 0]}
        if facing:
            place["facing"] = facing
        cast[who] = cast_entry(name, c, ink, SHEET_SCALE, place)
        show.append({"action": "fade_in", "who": who, "rt": 0.1})
        a = attach_face(d, name, SHEET_SCALE, view, expr)
        a["who"] = who
        show.append(a)
    return [{"_comment": "Character sheet written by make_cast.py; render it with pam_player.py and PAM_CAMERA_MODE=0."},
            {"action": "set_background", "color": "#f3efe6"},
            {"action": "faces", "characters": all_faces},
            {"action": "cast", "characters": cast}] + show + [{"action": "wait", "frames": 15}]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--project")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--sheet")
    ap.add_argument("--expressions", action="store_true",
                    help="with --sheet: every expression, from the front")
    a = ap.parse_args()
    if a.sheet:
        Path(a.sheet).write_text(dumps(sheet(a.expressions)), encoding="utf-8")
        print("wrote", a.sheet)
        return
    if not a.project:
        ap.error("give --project DIR or --sheet OUT.json")
    proj = Path(a.project)
    text = dumps(sidecar(json.loads((proj / "staging.json").read_text(encoding="utf-8"))))
    target = proj / "pam_sidecar.json"
    if a.check:
        if not target.exists() or target.read_text(encoding="utf-8") != text:
            sys.exit(f"{target} is not what make_cast.py writes today")
        print(target, "is up to date")
        return
    target.write_text(text, encoding="utf-8")
    print("wrote", target)


if __name__ == "__main__":
    main()
