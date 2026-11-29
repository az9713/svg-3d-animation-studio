"""Run with blender --background --python-exit-code 1 --python tools/verify_five_native.py."""
import json
import hashlib
from pathlib import Path
import sys

import bpy


repo = Path(__file__).resolve().parents[1]
originals = Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else None
out = repo / "publication/five-film-native-check.json"
baseline = {r["project"]:r for r in json.loads(out.read_bytes())["scenes"]} if out.exists() else {}


def signature():
    values = hashlib.sha256()
    scene = bpy.context.scene
    for frame in (1, 192, 384):
        scene.frame_set(frame)
        for obj in sorted(scene.objects, key=lambda o:o.name):
            values.update(obj.name.encode("utf8"))
            for row in obj.matrix_world:
                values.update(repr(tuple(row)).encode("ascii"))
    return values.hexdigest()


reports = []
for source in sorted((repo / "projects").glob("*/screening/source/source-edition.json")):
    project = source.parents[2]
    scene_file = project / json.loads(source.read_bytes())["scene"]
    if originals:
        bpy.ops.wm.open_mainfile(filepath=str(originals / project.name / scene_file.name))
        expected = signature()
    else:
        expected = baseline[project.name]["sampled_world_transform_sha256"]
    bpy.ops.wm.open_mainfile(filepath=str(scene_file))
    scene = bpy.context.scene
    counts = {"objects": len(bpy.data.objects), "meshes": len(bpy.data.meshes),
              "curves": len(bpy.data.curves), "cameras": len(bpy.data.cameras),
              "actions": len(bpy.data.actions)}
    actual = signature()
    assert actual == expected, project.name
    checked = 0
    for collection in (bpy.data.images, bpy.data.fonts, bpy.data.sounds, bpy.data.movieclips):
        for block in collection:
            path = getattr(block, "filepath", "")
            if not path or path == "<builtin>" or getattr(block, "source", "") in ("VIEWER", "GENERATED"):
                continue
            if getattr(block, "packed_file", None) or getattr(block, "packed_files", []):
                checked += 1
                continue
            resolved = Path(bpy.path.abspath(path)).resolve()
            assert resolved.is_relative_to(project) and resolved.is_file(), block.name
            checked += 1
    assert (scene.frame_start, scene.frame_end, scene.render.fps) == (1, 384, 24)
    for frame in (1, 192, 384):
        scene.frame_set(frame)
        assert scene.camera and scene.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
    reports.append({"project": project.name, "file": scene_file.name, **counts, "sampled_world_transform_sha256":actual,
                    "external_or_packed_datablocks_checked": checked, "frames_evaluated": [1, 192, 384]})
assert len(reports) == 5
out.write_text(json.dumps({"blender": bpy.app.version_string, "scenes": reports}, indent=2) + "\n", encoding="utf8")
print("Opened and evaluated five public native scenes.")
