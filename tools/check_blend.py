"""Read-only consistency checks for the extracted South Pulse projects.

Use CPython 3.11 with bpy 4.5.3. Run separately from an interactive Blender
session because open_mainfile replaces the current document in the process.
"""
import argparse
from collections import Counter
from pathlib import Path

import bpy


PROJECTS = {
    0: "00-South-Pulse.blend",
    1: "01-Light-Scan.blend",
    2: "02-South-Campus.blend",
    3: "03-Elm.blend",
    4: "04-Opening-Edit.blend",
    5: "05-Sound-Edit.blend",
}
GROUPS = {"scenes": (1, 2, 3), "opening": (4,), "full": tuple(PROJECTS)}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def check_editor(scene, root, multitrack):
    duration = scene.frame_end - scene.frame_start + 1
    require(scene.frame_start == 0 and duration in (450, 1392), scene.name)
    strips = scene.sequence_editor.strips
    kinds = Counter()
    active = Counter()

    def check(path):
        require(path.resolve().is_relative_to(root), f"Outside the project: {path}")
        require(path.is_file() and path.stat().st_size, f"Missing file: {path}")

    for strip in strips:
        if strip.type == "SOUND":
            require(strip.sound.filepath.startswith("//"), strip.name)
            check(Path(bpy.path.abspath(strip.sound.filepath)))
            kinds["sound"] += 1
            continue
        require(strip.type == "IMAGE" and strip.directory.startswith("//"), strip.name)
        folder = Path(bpy.path.abspath(strip.directory))
        is_plate = folder.name == "Plates"
        require(is_plate or folder.name == "Graphics", folder)
        require(strip.frame_final_duration == len(strip.elements), strip.name)
        for offset, elem in enumerate(strip.elements):
            image = folder / elem.filename
            check(image)
            frame = strip.frame_final_start + offset
            require(elem.filename == f"f{frame:04d}.png", elem.filename)
            if is_plate:
                active[frame] += 1
                for size in ("25", "50"):
                    check(folder / "BL_proxy" / "images" / size / (elem.filename + "_proxy.jpg"))
            kinds[folder.name] += 1
    require(active == Counter(range(duration)), f"Plate gap or overlap in {scene.name}")
    expected = (46 if duration == 1392 else 29) if multitrack else 1
    require(kinds["sound"] == expected, f"Wrong number of sounds in {scene.name}")
    print(f"  {scene.name} | {dict(kinds)}", flush=True)
    return duration


def inspect_project(root, number):
    path = root / PROJECTS[number]
    require(path.is_file(), f"File not found: {path}")
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    data = bpy.data
    require(not data.libraries, f"Unexpected linked library in {path.name}")
    require(not any(t.use_module for t in data.texts), "Unexpected registered text module")
    external = [x for x in bpy.utils.blend_paths(absolute=False, packed=True, local=True)
                if x and not x.startswith("//")]
    require(not external, f"{len(external)} absolute paths in {path.name}")
    images = [im for im in data.images if im.users and im.source == "FILE"]
    for image in images:
        require(image.packed_file and image.packed_file.size and min(image.size) > 0, image.name)
    if number in (0, 2):
        require(len(images) == 14, "Check the campus textures")
        lamps = [o for o in data.objects if o.type == "LIGHT" and o.name.startswith("路灯 ")]
        require(len(lamps) == 315, "Check the campus lights")
    if number in (1, 2, 3):
        scene = bpy.context.scene
        require(scene.camera and scene.render.fps == 24, scene.name)
        expected_frame = {1: 127, 2: 317, 3: 565}[number]
        require(scene.frame_current == expected_frame, f"Unexpected initial frame of {scene.name}")
        if number == 2:
            for frame, prefix in [(0, "01"), (261, "02"), (887, "02"), (1300, "03"), (1364, "02")]:
                scene.frame_set(frame)
                require(scene.camera.name.startswith(prefix), f"Camera at frame {frame}")
                require(data.objects["鼎新楼"].hide_render == (frame == 261), "Dingxin visibility")
            require(data.objects["路灯 001"].data.energy > 0, "Light animation")
    else:
        timelines = []
        for scene in data.scenes:
            if scene.sequence_editor and len(scene.sequence_editor.strips):
                require(scene.render.fps == 24 and scene.render.fps_base == 1, scene.name)
                require((scene.render.resolution_x, scene.render.resolution_y) == (3840, 2160),
                        scene.name)
                timelines.append(check_editor(scene, root, number == 5))
        require(sorted(timelines) == ([450] if number == 4 else [450, 1392]), path.name)
    print(f"OK  {path.name}  ({len(data.scenes)} scene(s), {len(images)} packed images)", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=GROUPS, nargs="?", default="scenes")
    parser.add_argument("--project", type=Path, default=Path("Blender"))
    args = parser.parse_args()
    for number in GROUPS[args.group]:
        inspect_project(args.project.resolve(), number)


if __name__ == "__main__":
    main()
