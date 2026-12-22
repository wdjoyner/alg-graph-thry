"""Render the fixed Review D edit from the PAM full-figure matte build."""

import bpy
import json, math, sys
from pathlib import Path
from edit import drawing_holds

assets = Path(__file__).resolve().parent
work = Path(sys.argv[1]).resolve()
frames = work / "frames"
frames.mkdir(exist_ok=True)
holds = drawing_holds()
bpy.ops.wm.open_mainfile(filepath=str(work / "paint.blend"))
s = bpy.context.scene
if s.frame_end != 1402 or s.render.fps != 30:
    raise ValueError("Expected Scene 1 at 30 fps, 1402 frames")
s.render.engine = "BLENDER_EEVEE_NEXT"
s.render.resolution_x, s.render.resolution_y = 1280, 720
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.render.use_persistent_data = True
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.compression = 50


def plate():
    """Put the newsletter behind the walking figure for natural occlusion."""
    s.frame_set(761)
    p = next(
        x
        for x in s.objects
        if x.name.startswith("prop.screen.") and x.name.endswith(".fill")
    )
    x, y, z = p.matrix_world.translation
    bpy.ops.mesh.primitive_plane_add(
        size=2, location=(x, y - 0.075, z + 0.09), rotation=(math.pi / 2, 0, 0)
    )
    obj = bpy.context.object
    obj.scale = (1.538, 0.963, 1)
    obj.name = "Scene 1 review plate"
    m = bpy.data.materials.new("Chatbot")
    m.use_nodes = True
    nt = m.node_tree
    e = nt.nodes.new("ShaderNodeEmission")
    t = nt.nodes.new("ShaderNodeTexImage")
    nt.links.new(t.outputs[0], e.inputs[0])
    nt.links.new(e.outputs[0], nt.nodes.get("Material Output").inputs[0])
    obj.data.materials.append(m)
    t.image = bpy.data.images.load(str(assets / "newsletter.png"))
    return obj


def track(f, faces):
    # Material slot 5 is the ink for the closed mouth on the profile and turn.
    mouths = {}
    for o in faces:
        if o.hide_render:
            continue
        who = o.parent.constraints[0].target.name.split(".")[0]
        decal = o.instance_collection.objects[0]
        m = decal.data
        matrix = o.matrix_world @ decal.matrix_world
        pts = [
            matrix @ m.vertices[v].co
            for p in m.polygons
            if p.material_index == 5
            for v in p.vertices
        ]
        lo, hi = min(p.x for p in pts), max(p.x for p in pts)
        bottom, top = min(p.z for p in pts), max(p.z for p in pts)
        h = s.objects[who + ".mouth"].scale
        mouths[who] = [
            640 + 640 / 14.2 * (lo + hi),
            360 - 640 / 14.2 * (bottom + top),
            640 / 14.2 * (hi - lo),
            h.z,
            h.x,
        ]
    if set(mouths) != ({"adam"} if f <= 12 else {"adam", "eve"}):
        raise ValueError(f"Missing face at {f}")
    camera = [667.04, 291.5, 14.2]
    if f >= 1331:
        w = s.camera.data.ortho_scale
        camera = [
            640 + 1280 * (0.3 - s.camera.location.x) / w,
            360 - 1280 * (0.76 - s.camera.location.z) / w,
            w,
        ]
    return dict(mouth=mouths, camera=camera)


def save(path):
    s.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def render():
    faces = [
        o for o in s.objects if o.name.endswith(".face.shape") and o.instance_collection
    ]
    screen = plate()
    rows = []
    for f in range(1, 1403):
        s.frame_set(f)
        rows.append(track(f, faces))
        path = frames / f"{f}.png"
        if str(f) in holds or path.exists():
            continue
        screen.hide_render = not 761 <= f <= 1040
        s.eevee.taa_render_samples = 4 if 63 <= f <= 362 else 2
        # Dialogue shot holds the right side still over frame 63.
        s.render.use_border = s.render.use_crop_to_border = 63 < f <= 362
        s.render.border_min_x = 0
        s.render.border_max_x = 0.4
        s.render.border_min_y = 0.105
        s.render.border_max_y = 0.91
        save(path)
    (work / "tracks.json").write_text(json.dumps(rows))
    s.frame_set(25)
    screen.hide_render = True
    s.render.use_border = s.render.use_crop_to_border = False
    s.eevee.taa_render_samples = 2
    for a in list(s.objects):
        if a.name.startswith(("adam.", "eve.", "adam_", "eve_", "overlay.")):
            bpy.data.objects.remove(a, do_unlink=True)
    save(work / "room.png")


if __name__ == "__main__":
    render()
