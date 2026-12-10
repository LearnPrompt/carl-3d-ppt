"""Blend offline: blender --background --python-exit-code 1 --python scripts/build_clay_textured.py."""
import json
import math
import struct
import sys
from pathlib import Path
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_clay_greybox as g
import bpy
from mathutils import Quaternion, Vector
import numpy as np

SIZE = 512
MARGIN = 3
AXES = Quaternion((1, 0, 0), -math.pi / 2)  # Blender Z-up -> glTF Y-up
SUPPORT = "Medal.Clay_rest"
PALETTE = {
    "Tray": ("F6EFE6", .86, 0),
    "Sky": ("6BBAD8", .78, 0),
    "Honey": ("F2C86B", .82, 0),
    "Parchment": ("F2DFB6", .88, 0),
    "Engraving": ("C4A06E", .88, 0),
    "CoralBand": ("E26D52", .74, 0),
    "ClaspPin": ("E9B95B", .62, 0),
    "Walnut": ("9C6F4B", .76, 0),
    "Sage": ("68B899", .76, 0),
    "Apricot": ("F19B73", .76, 0),
    "Ivory": ("F5EDE2", .78, 0),
    "Vermilion": ("E25A43", .72, 0),
    "MatteGold": ("F1C55C", .56, .18),
    "Slate": ("4B6378", .85, 0),
}
scene = g.scene


def linear_color(hex_color):
    rgb = (int(hex_color[i:i+2], 16) / 255 for i in (0, 2, 4))
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in rgb) + (1,)


def surface(name, color, rough, metal=0):
    material = g.matte(name, .5, rough)
    material.diffuse_color = linear_color(color)
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = material.diffuse_color
    shader.inputs["Metallic"].default_value = metal
    return material


def split(obj, base, accent, predicate):
    obj.data.materials.clear()
    obj.data.materials.append(base)
    obj.data.materials.append(accent)
    for face in obj.data.polygons:
        face.material_index = int(predicate(face))


def pigment():
    materials = {key: surface("Mat_" + key, *value) for key, value in PALETTE.items()}
    lens = surface("Mat_LensGlass", "EAF8FF", .06)
    glass = lens.node_tree.nodes.get("Principled BSDF")
    glass.inputs["Transmission Weight"].default_value = 1
    glass.inputs["IOR"].default_value = 1.45
    glass.inputs["Specular IOR Level"].default_value = .5
    colors = {
        "ClayTray": "Tray",
        "Magnifier.Biconvex_lens": lens,
        "Scroll.Continuous_spindle": "Walnut",
        "Scroll.Spool_fore": "Walnut",
        "Scroll.Spool_aft": "Walnut",
        "Scroll.Press_fit_binding": "CoralBand",
        "Scroll.Pillow_clasp": "CoralBand",
        "Scroll.Clasp_pin": "ClaspPin",
        "Medal.Recessed_medallion": "Vermilion",
        "Medal.Raised_five_point_star": "MatteGold",
        "Medal.Hanging_eye": "MatteGold",
        "Medal.Eye_boss": "MatteGold",
        "Medal.Swallowtail_L": "Slate",
        "Medal.Swallowtail_R": "Slate",
        SUPPORT: "Vermilion",
        **{f"Medal.Pearl_{i:02d}": "MatteGold" for i in range(1, 25)},
    }
    obj = bpy.data.objects
    for name, key in colors.items():
        slots = obj[name].data.materials
        slots.clear()
        slots.append(materials[key] if isinstance(key, str) else key)
    # The approved frame and neck are a fused mesh, so split by face, not by cutting it.
    split(g.frame, materials["Sky"], materials["Honey"], lambda f: f.center.y < -.82)

    def groove(face):
        indices = list(face.vertices)
        if any(i >= g.nv * g.w for i in indices):
            return False
        us = [g.section[i // g.w][4] for i in indices]
        if min(us) < 0:
            return False
        u = sum(us) / len(us)
        y = sum(g.ys[i % g.w] for i in indices) / len(indices)
        return any(.33 <= u <= end - .012 and abs(y - cy - .006 * math.sin(11*u + idx)) < .018
                   for idx, (cy, end) in enumerate(zip((-.43, -.15, .13, .41), (.84, .76, .86, .71))))

    split(obj["Scroll.Continuous_spiral_and_engraved_tail"], materials["Parchment"],
          materials["Engraving"], groove)
    # The existing raised socket annuli are the cream axle sleeves. Their bore stays open.
    for name, key, radius in [("Gear.Driver_10T", "Sage", .352), ("Gear.Pinion_6T", "Apricot", .219)]:
        split(obj[name], materials[key], materials["Ivory"],
              lambda f: f.center.z > .247 and math.hypot(f.center.x, f.center.y) < radius)
    # Each UV atlas has its own texture sockets, including the shared ivory within the gear atlas.
    return lens


def pivot_gears():
    driver = bpy.data.objects["Gear.Driver_10T"]
    axis = g.empty("Obj03_Gear_Main", g.gear_plane)
    driver.parent = axis  # Both parent spaces agree at rest.
    g.pinion.name = "Obj03_Gear_Sub"


def enable_metal():
    scene.cycles.device = 'CPU'
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = 'METAL'
        prefs.refresh_devices()
        devices = [d for d in prefs.devices if d.type == 'METAL']
        if devices:
            for d in prefs.devices:
                d.use = d.type == 'METAL'
            scene.cycles.device = 'GPU'
    except (AttributeError, KeyError, RuntimeError, TypeError, ValueError) as exc:
        print(f"Metal unavailable: {exc}", flush=True)
    print(f"Cycles: {scene.cycles.device}", flush=True)


def cycles_job(operation, reset=lambda: None):
    try:
        result = operation()
        if 'FINISHED' not in result:
            raise RuntimeError(f"Cycles operation did not finish: {result}")
    except RuntimeError:
        if scene.cycles.device != 'GPU':
            raise
        print("Metal operation failed; retrying on Cycles CPU.", flush=True)
        scene.cycles.device = 'CPU'
        reset()
        if 'FINISHED' not in operation():
            raise RuntimeError("Cycles CPU retry did not finish")


def selection(objects):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def unwrap(objects):
    selection(objects)
    for obj in objects:
        obj.data.uv_layers.new(name="ClayUV", do_init=False)
    bpy.context.scene.tool_settings.use_uv_select_sync = True
    bpy.ops.object.mode_set(mode='EDIT')
    try:
        bpy.ops.mesh.select_all(action='SELECT')
        result = bpy.ops.uv.smart_project(angle_limit=math.radians(74), island_margin=0,
                                          area_weight=.25, correct_aspect=False, scale_to_bounds=False)
        if 'FINISHED' not in result:
            raise RuntimeError(f"Smart UV failed: {result}")
        result = bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION',
                                         margin=(MARGIN + 1) / SIZE)
        if 'FINISHED' not in result:
            raise RuntimeError(f"Atlas packing failed: {result}")
    finally:
        bpy.ops.object.mode_set(mode='OBJECT')


def bake_image(name):
    image = bpy.data.images.new(name, SIZE, SIZE, alpha=False)
    image.colorspace_settings.name = 'Non-Color'
    return image


def export_occlusion_group():
    # The Blender 5.2 exporter recognizes this group name and socket.
    group = bpy.data.node_groups.new("glTF Material Output", 'ShaderNodeTree')
    group.interface.new_socket(name="Occlusion", in_out='INPUT', socket_type='NodeSocketFloat')
    return group


def bake_atlas(root, objects, all_meshes, group):
    unwrap(objects)
    normal = bake_image(root.name + "_micro_normal")
    ao = bake_image(root.name + "_seam_ao")
    materials = {mat for obj in objects for mat in obj.data.materials}
    states = []
    for mat in materials:
        tree = mat.node_tree
        nodes, links = tree.nodes, tree.links
        bsdf = nodes.get("Principled BSDF")
        output = nodes.get("Material Output")
        noise = nodes.new('ShaderNodeTexNoise')
        noise.inputs["Scale"].default_value = 92
        noise.inputs["Detail"].default_value = 2
        noise.inputs["Roughness"].default_value = .64
        coord = nodes.new('ShaderNodeTexCoord')
        links.new(coord.outputs["Object"], noise.inputs["Vector"])
        bump = nodes.new('ShaderNodeBump')
        bump.inputs["Strength"].default_value = .23
        bump.inputs["Distance"].default_value = .022
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        tex_n = nodes.new('ShaderNodeTexImage')
        tex_n.image = normal
        tex_a = nodes.new('ShaderNodeTexImage')
        tex_a.image = ao
        for node in nodes:
            node.select = False
        tex_n.select = True
        nodes.active = tex_n
        states.append((tree, bsdf, output, noise, coord, bump, tex_n, tex_a))

    # Bake self/contact occlusion within each rigid assembly, not the pose-specific
    # shadow cast onto the tray. Moving footprints are handled by live shadows.
    group_meshes = set(g.descendants(root))
    hide = [(obj, obj.hide_render) for obj in all_meshes]
    for obj, _ in hide:
        obj.hide_render = obj not in group_meshes
    try:
        selection(objects)
        cycles_job(lambda: bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT',
                                               margin=MARGIN, margin_type='EXTEND', use_clear=True))
        emitters = []
        for tree, _, output, _, _, _, tex_n, tex_a in states:
            nodes, links = tree.nodes, tree.links
            occlusion = nodes.new('ShaderNodeAmbientOcclusion')
            occlusion.samples = 16
            occlusion.inputs["Distance"].default_value = .38
            emission = nodes.new('ShaderNodeEmission')
            links.new(occlusion.outputs["AO"], emission.inputs["Color"])
            links.new(emission.outputs[0], output.inputs["Surface"])
            tex_n.select = False
            tex_a.select = True
            nodes.active = tex_a
            emitters.append((occlusion, emission))
        cycles_job(lambda: bpy.ops.object.bake(type='EMIT', margin=MARGIN,
                                               margin_type='EXTEND', use_clear=True))
    finally:
        for obj, previous in hide:
            obj.hide_render = previous
    for image, kind in ((normal, "normal"), (ao, "ao")):
        pixels = np.empty(SIZE * SIZE * 4, dtype=np.float32)
        image.pixels.foreach_get(pixels)
        rgb = pixels.reshape(-1, 4)[:, :3]
        if kind == "normal":
            covered = rgb[rgb[:, 2] > .7]
            valid = len(covered) >= 1000 and float(covered[:, :2].std(axis=0).max()) > .003
        else:
            valid = np.count_nonzero((rgb[:, 0] > .025) & (rgb[:, 0] < .97)) >= 100
        if not np.isfinite(rgb).all() or not valid:
            raise RuntimeError(f"Missing or flat Cycles {kind}: {root.name}")
        image.pack()
    for state, extras in zip(states, emitters):
        tree, bsdf, output, noise, coord, bump, tex_n, tex_a = state
        for node in (noise, coord, bump, *extras):
            tree.nodes.remove(node)
        tree.links.new(bsdf.outputs[0], output.inputs["Surface"])
        mapped = tree.nodes.new('ShaderNodeNormalMap')
        mapped.uv_map = "ClayUV"
        tree.links.new(tex_n.outputs["Color"], mapped.inputs["Color"])
        tree.links.new(mapped.outputs["Normal"], bsdf.inputs["Normal"])
        settings = tree.nodes.new('ShaderNodeGroup')
        settings.node_tree = group
        tree.links.new(tex_a.outputs["Color"], settings.inputs["Occlusion"])
    print(f"Baked {root.name}: {SIZE}² tangent normals + assembly AO", flush=True)
    return [(tree, bsdf, tex_a) for tree, bsdf, *_, tex_a in states]


def position(value):
    return list(AXES @ value)


def transform(obj):
    pos, quat, _ = obj.matrix_local.decompose()
    rot = AXES @ quat @ AXES.inverted()
    return {"position": position(pos), "quaternion": [rot.x, rot.y, rot.z, rot.w]}


def poses_and_cameras():
    original = g.POSES[:]
    objects = g.PROPS + [g.prop]
    g.place(0)
    anchors = {}
    for i, root in enumerate(g.PROPS, 1):
        points = [p for obj in g.descendants(root) for p in g.coords(obj)]
        center = [(min(p[a] for p in points) + max(p[a] for p in points)) / 2 for a in (0, 1)]
        anchor = g.empty(f"Anchor_{i:02}", root)
        anchor.location = root.matrix_world.inverted() @ Vector((*center, max(p.z for p in points) + .30))
        anchors[anchor.name] = {"parent": root.name, "position": position(anchor.location)}
    g.POSES.append(None)
    samples = []
    try:
        for k in range(17):
            t = k / 16
            g.POSES[2] = [tuple(a + (b-a)*t for a, b in zip(p, q)) for p, q in zip(*original)]
            g.place(2)
            samples.append({obj.name: transform(obj) for obj in objects})
    finally:
        g.POSES[:] = original
    cameras = {}

    def capture(label, azimuth, elevation):
        verts = g.camera.data.view_frame(scene=scene)
        bounds = [f(v[axis] for v in verts) for axis in (0, 1) for f in (min, max)]
        distance = 19
        target = g.camera.location + g.camera.rotation_euler.to_quaternion() @ Vector((0, 0, -distance))
        cameras[label] = {"position": position(g.camera.location), "target": position(target),
                          "azimuth": azimuth, "elevation": elevation, "distance": distance,
                          "bounds": bounds, "near": g.camera.data.clip_start, "far": g.camera.data.clip_end}

    for beat, az, el in ((0, 4, 43), (1, 0, 44)):
        g.shot((0, 0, .42), az, el, 18.55, (-.129, .076))
        capture(f"beat{beat}", az, el)
    g.place(1)
    g.fill_shot([p for obj in g.descendants(g.mag) for p in g.coords(obj)], -9, 51, 1.52)
    capture("closeup", -9, 51)
    return {"coordinateSystem": "glTF Y-up", "movingNodes": [o.name for o in objects],
            "beats": [samples[0], samples[-1]], "samples": samples, "anchors": anchors,
            "cameras": cameras, "gears": {"Obj03_Gear_Main": 10, "Obj03_Gear_Sub": 6}}


def export_glb():
    selection([obj for root in g.ASSET_ROOTS for obj in [root, *root.children_recursive]])
    with tempfile.TemporaryDirectory(dir=g.ASSETS) as tmp:
        path = Path(tmp) / "clay_textured.glb"
        for quality in (88, 76, 65):
            result = bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB',
                                               use_selection=True, export_texcoords=True, export_normals=True,
                                               export_animations=False, export_materials='EXPORT',
                                               export_image_format='JPEG', export_image_quality=quality,
                                               export_lights=False, export_cameras=False, export_yup=True)
            if 'FINISHED' not in result:
                raise RuntimeError(f"GLB export failed: {result}")
            if path.stat().st_size <= 4_500_000:
                break
        size = path.stat().st_size
        if size > 4_500_000:
            raise RuntimeError(f"GLB exceeds 4.5 MB: {size:,} bytes")
        with path.open('rb') as stream:
            magic, version, total, length, kind = struct.unpack('<4s4I', stream.read(20))
            assert (magic, version, total, kind) == (b'glTF', 2, size, 0x4E4F534A)
            glb = json.loads(stream.read(length))
        assert all(i.get("mimeType") == "image/jpeg" and "bufferView" in i for i in glb["images"])
        assert len(glb["images"]) >= 10
        nodes = {node["name"] for node in glb["nodes"]}
        assert {"ClayTray", *g.NAMES, "Obj03_Gear_Main", "Obj03_Gear_Sub",
                SUPPORT, *(f"Anchor_{i:02}" for i in range(1, 5))} <= nodes
        mats = {mat["name"]: mat for mat in glb["materials"]}
        assert "KHR_materials_transmission" in mats["Mat_LensGlass"]["extensions"]
        for name in PALETTE:
            mat = mats["Mat_" + name]
            assert "normalTexture" in mat and "occlusionTexture" in mat, mat["name"]
            assert mat["occlusionTexture"]["index"] != mat["normalTexture"]["index"], mat["name"]
        path.replace(g.ASSETS / path.name)
    print(f"Verified GLB: {size:,} bytes, {len(glb['images'])} embedded JPEGs", flush=True)


def render_references(references):
    # glTF's independent AO socket is ignored by Blender's shader.
    for tree, bsdf, tex in references:
        base = bsdf.inputs["Base Color"]
        multiply = tree.nodes.new('ShaderNodeMixRGB')
        multiply.blend_type = 'MULTIPLY'
        multiply.inputs[0].default_value = .52
        multiply.inputs[1].default_value = base.default_value
        tree.links.new(tex.outputs["Color"], multiply.inputs[2])
        tree.links.new(multiply.outputs["Color"], base)
    scene.cycles.samples = 56
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 10
    scene.cycles.transmission_bounces = 6
    scene.render.image_settings.color_mode = 'RGB'
    g.floor.hide_render = False
    g.floor.data.materials.clear()
    g.floor.data.materials.append(surface("Studio_Apricot", "EFE3D3", .95))
    g.world.node_tree.nodes["Background"].inputs[0].default_value = (.78, .71, .62, 1)
    g.place(1)
    for view in ("beat1", "closeup"):
        if view == "beat1":
            g.shot((0, 0, .42), 0, 44, 18.55, (-.129, .076))
        else:
            g.fill_shot([p for obj in g.descendants(g.mag) for p in g.coords(obj)], -9, 51, 1.52)
        path = g.RENDERS / f"blender_ref_{view}.png"
        scene.render.filepath = str(path)
        cycles_job(lambda: bpy.ops.render.render(write_still=True))
        with path.open('rb') as stream:
            header = stream.read(24)
        assert header[:8] == b'\x89PNG\r\n\x1a\n' and struct.unpack('>II', header[16:]) == (1920, 1080)
        print(f"Verified 1920×1080: {path.name}", flush=True)


def main():
    g.ASSETS.mkdir(exist_ok=True)
    g.RENDERS.mkdir(exist_ok=True)
    g.resolution(1920, 1080)
    pivot_gears()
    lens = pigment()
    data = poses_and_cameras()
    for beat in (0, 1):
        g.place(beat)
        g.check_physics(beat)
    g.floor.hide_render = True
    enable_metal()
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    all_meshes = [mesh for root in g.ASSET_ROOTS for mesh in g.descendants(root)]
    group = export_occlusion_group()
    references = []
    for root in g.ASSET_ROOTS:
        objects = [mesh for mesh in g.descendants(root) if lens not in list(mesh.data.materials)]
        references.extend(bake_atlas(root, objects, all_meshes, group))
    g.place(0)
    export_glb()
    (g.ASSETS / "clay_poses.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    render_references(references)


if __name__ == "__main__":
    main()
