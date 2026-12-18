import bpy
import math
import random
import json
import sys
from pathlib import Path
from mathutils import Vector


ROOT = Path(__file__).resolve().parent
random.seed(20261217)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
SCENE = bpy.context.scene
SCENE.unit_settings.system = "METRIC"
SCENE.unit_settings.scale_length = 1.0
SCENE.render.engine = "BLENDER_EEVEE"
SCENE.render.resolution_x = 1280
SCENE.render.resolution_y = 720
SCENE.render.resolution_percentage = 70
SCENE.render.image_settings.file_format = "PNG"
SCENE.render.film_transparent = False
SCENE.render.image_settings.color_mode = "RGBA"
SCENE.render.filepath = str(ROOT / "beidahu_overview.png")
SCENE.render.resolution_percentage = int(sys.argv[sys.argv.index("--scale") + 1]) if "--scale" in sys.argv else 70
SCENE.render.image_settings.color_depth = "8"
SCENE.render.fps = 30
SCENE.view_settings.look = "AgX - Medium High Contrast"


def collection(name):
    c = bpy.data.collections.new(name)
    SCENE.collection.children.link(c)
    return c


COL_META = collection("00_META · Research and scene controls")
COL_TERRAIN = collection("01_TERRAIN · Snow mountain and gullies")
COL_RUNS = collection("02_RUNS · Named ski pistes")
COL_LIFTS = collection("03_LIFTS · Gondolas chairs and towers")
COL_VILLAGE = collection("04_VILLAGE · Hotels plaza and base station")
COL_FOREST = collection("05_FOREST · High detail trees and forest")
COL_RIME = collection("06_RIME · Frost snow and snowmaking")
COL_SIGNS = collection("07_SIGNS · Trail signs and wayfinding")
COL_LIGHTS = collection("08_LIGHTS · Night lighting and beacons")


def link_only(obj, coll):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def prop(obj, **values):
    for key, value in values.items():
        obj[key] = value
    return obj


def hex_color(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def node_input(bs, name):
    return bs.inputs.get(name)


def make_mat(name, color, roughness=0.7, metallic=0.0, emission=None, emission_strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    rgb = (*hex_color(color), 1.0)
    bs.inputs["Base Color"].default_value = rgb
    bs.inputs["Roughness"].default_value = roughness
    bs.inputs["Metallic"].default_value = metallic
    if node_input(bs, "Emission Color") and emission:
        bs.inputs["Emission Color"].default_value = (*hex_color(emission), 1.0)
        bs.inputs["Emission Strength"].default_value = emission_strength
    return m


def make_snow_mat(name, base="#eaf4fb", dark="#c1dce9", scale=3.0):
    m = make_mat(name, base, 0.82)
    nt = m.node_tree
    bs = nt.nodes.get("Principled BSDF")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.72
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*hex_color(dark), 1.0)
    ramp.color_ramp.elements[1].color = (*hex_color(base), 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bs.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.24
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return m


SNOW = make_snow_mat("Snow · packed powder with wind texture", "#eef7ff", "#c7e1ed", 2.4)
SNOW_RUN = make_snow_mat("Snow · groomed piste", "#f7fbff", "#d5eaf5", 11.0)
SNOW_RIME = make_mat("Rime ice · translucent white", "#e7f7ff", 0.28, 0.05, "#d8f4ff", 0.4)
SNOW_SHADOW = make_mat("Snow shadow · blue ambient", "#bad4e2", 0.92)
ROCK = make_mat("Mountain rock beneath snow", "#3a4e57", 0.96)
ROAD = make_mat("Plaza stone and asphalt", "#596870", 0.84)
ROAD_EDGE = make_mat("Snowy road edge", "#d9e9f1", 0.9)
WOOD = make_mat("Lodge timber", "#70452f", 0.62)
WOOD_LIGHT = make_mat("Lodge light timber", "#a56e45", 0.58)
STONE = make_mat("Lodge fieldstone", "#75828a", 0.86)
ROOF = make_mat("Roof charcoal", "#242e35", 0.4, 0.25)
ROOF_SNOW = make_mat("Roof snow cap", "#dcebf3", 0.92)
GLASS = make_mat("Warm glass", "#274b5b", 0.12, 0.35, "#ffc76e", 1.6)
GLASS_COLD = make_mat("Blue glass", "#7eaabd", 0.16, 0.3)
METAL = make_mat("Lift steel", "#333d43", 0.32, 0.72)
METAL_RED = make_mat("Lift red paint", "#b93935", 0.42, 0.28)
METAL_ORANGE = make_mat("Safety orange", "#e37332", 0.45, 0.18)
BLACK = make_mat("Trail black", "#141a1f", 0.46)
GREEN = make_mat("Novice trail green", "#3e9c6b", 0.46)
BLUE = make_mat("Intermediate trail blue", "#2c78c8", 0.42)
WHITE = make_mat("Trail white marker", "#f8fbff", 0.5)
RED_NET = make_mat("Safety net red", "#be3f3d", 0.68)
WOOD_DARK = make_mat("Tree bark dark", "#2e211d", 0.92)
WOOD_BROWN = make_mat("Tree bark", "#5c3d2e", 0.93)
NEEDLE = make_mat("Spruce needles", "#1d513c", 0.9)
NEEDLE_DARK = make_mat("Spruce needles shade", "#102f2a", 0.94)
RIME = make_mat("Rime crystals", "#e9f7ff", 0.28, 0.08, "#d9f3ff", 0.55)
FROST_BLUE = make_mat("Frozen shadow", "#a8d5e6", 0.62)
SIGN_CYAN = make_mat("Trail sign cyan", "#1b9ec1", 0.35, 0.15, "#5bd5f2", 1.4)
SIGN_YELLOW = make_mat("Trail sign yellow", "#f5be34", 0.38, 0.1, "#ffc94e", 1.2)
LIGHT = make_mat("Village warm light", "#ffb95e", 0.28, 0.05, "#ffb14d", 5.0)
LIGHT_WHITE = make_mat("Cool beacon", "#d7efff", 0.24, 0.05, "#bde9ff", 3.0)


def add_cube(name, loc, dims, mat, coll, rot=0.0, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    obj = link_only(bpy.context.object, coll)
    obj.name = name
    obj.dimensions = dims
    obj.rotation_euler[2] = rot
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("small softened edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    return obj


def add_cylinder(name, a, b, radius, mat, coll, vertices=10):
    a = Vector(a)
    b = Vector(b)
    delta = b - a
    if delta.length < 0.001:
        return None
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=delta.length, location=(a + b) / 2)
    obj = link_only(bpy.context.object, coll)
    obj.name = name
    obj.rotation_euler = delta.to_track_quat("Z", "Y").to_euler()
    if mat:
        obj.data.materials.append(mat)
    return obj


def add_cone(name, loc, radius1, radius2, depth, mat, coll, rot=0.0, vertices=8):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius1, radius2=radius2, depth=depth, location=loc, rotation=(0, 0, rot))
    obj = link_only(bpy.context.object, coll)
    obj.name = name
    if mat:
        obj.data.materials.append(mat)
    return obj


def add_cone_between(name, a, b, radius, mat, coll):
    a = Vector(a)
    b = Vector(b)
    delta = b - a
    if delta.length < 0.001:
        return None
    bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=radius, radius2=0.012, depth=delta.length, location=(a + b) / 2)
    obj = link_only(bpy.context.object, coll)
    obj.name = name
    obj.rotation_euler = delta.to_track_quat("Z", "Y").to_euler()
    obj.data.materials.append(mat)
    return obj


def add_uv_sphere(name, loc, scale, mat, coll, segments=12, rings=8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, location=loc)
    obj = link_only(bpy.context.object, coll)
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    return obj


def add_curve(name, points, bevel, mat, coll, cyclic=False):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 2
    curve.bevel_depth = bevel
    curve.bevel_resolution = 2
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for p, co in zip(spline.points, points):
        p.co = (*co, 1.0)
    spline.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, curve)
    coll.objects.link(obj)
    if mat:
        curve.materials.append(mat)
    return obj


def add_text(name, body, loc, size, mat, coll, rot=(math.pi / 2, 0, 0), extrude=0.02, align="CENTER"):
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = body
    curve.align_x = align
    curve.align_y = "CENTER"
    curve.size = size
    curve.extrude = extrude
    curve.bevel_depth = 0.006
    obj = bpy.data.objects.new(name, curve)
    coll.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rot
    curve.materials.append(mat)
    return obj


def point_on_line(a, b, t):
    return Vector(a).lerp(Vector(b), t)


def look_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


# The model uses a metric visual frame. Public marketing statistics are stored
# as metadata, while the visible run ribbons remain compact enough for a single
# panoramic scene and an interactive first-person walkthrough.
def terrain_height(x, y):
    base = max(0.0, (y + 1080.0) * 0.075)
    peak_left = 720.0 * math.exp(-(((x + 520.0) / 720.0) ** 2 + ((y - 580.0) / 920.0) ** 2))
    peak_right = 820.0 * math.exp(-(((x - 460.0) / 610.0) ** 2 + ((y - 720.0) / 850.0) ** 2))
    north_ridge = 180.0 * math.exp(-(((x + 50.0) / 1350.0) ** 2 + ((y - 1330.0) / 500.0) ** 2))
    saddle = 235.0 * math.exp(-((x / 310.0) ** 2 + ((y - 560.0) / 680.0) ** 2))
    ripples = 12.0 * math.sin(x * 0.007) * math.sin(y * 0.009)
    if y < -880.0:
        base *= 0.25
        peak_left *= 0.05
        peak_right *= 0.05
    return max(0.0, base + peak_left + peak_right + north_ridge - saddle + ripples)


def build_terrain():
    nx, ny = 66, 60
    xmin, xmax = -1750.0, 1750.0
    ymin, ymax = -1250.0, 1720.0
    verts = []
    faces = []
    for j in range(ny):
        y = ymin + (ymax - ymin) * j / (ny - 1)
        for i in range(nx):
            x = xmin + (xmax - xmin) * i / (nx - 1)
            verts.append((x, y, terrain_height(x, y)))
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i
            faces.append((a, a + 1, a + nx + 1, a + nx))
    mesh = bpy.data.meshes.new("Beidahu terrain mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(SNOW)
    terrain = bpy.data.objects.new("Beidahu terrain · two peaks three faces", mesh)
    COL_TERRAIN.objects.link(terrain)
    prop(terrain, reference="Beidahu public coordinates approx 43.4100 N, 126.6200 E", peak_height_m=1398, base_height_m=506, normalized_visual_frame=True)

    # A darker skirt gives the mountain edge readable depth in the aerial view.
    add_cube("Mountain shadow floor", (0, 220, -58), (3700, 3200, 80), ROCK, COL_TERRAIN)
    add_cube("Village snow terrace", (0, -1060, 8), (2950, 440, 15), SNOW_SHADOW, COL_TERRAIN)

    # Groomed snow shelves in the base area.
    for x in range(-1400, 1401, 220):
        add_cube("base snow bank", (x, -885 + (abs(x) % 3) * 8, 17), (180, 34, 16), SNOW, COL_TERRAIN, bevel=7)
    return terrain


RUN_DATA = [
    ("H18 South Tower Avenue", "H18 NLOU AVENUE", (360, 1600), (220, -945), 4487, 709, 52, "easy"),
    ("H10 Chasing Wind Avenue", "H10 CHASING WIND", (-520, 1500), (-690, -925), 3154, 722, 38, "intermediate"),
    ("D14 Qingyun Avenue", "D14 QINGYUN", (830, 1450), (910, -910), 3012, 677, 45, "intermediate"),
    ("D13 Lightning", "D13 LIGHTNING", (1150, 1190), (1260, -840), 2468, 382, 32, "easy"),
    ("H6 Gangliang", "H6 GANGLIANG", (-980, 1240), (-100, -790), 2396, 595, 30, "intermediate"),
    ("Starlight Avenue", "STARLIGHT", (620, 1120), (420, -970), 2208, 303, 32, "easy"),
    ("D9 Black Ridge", "D9 BLACK RIDGE", (700, 1320), (440, -780), 1983, 569, 38, "advanced"),
    ("D28 Blue Traverse", "D28 BLUE TRAVERSE", (1200, 1090), (510, -820), 1901, 566, 38, "intermediate"),
    ("D15 Xiaoyao", "D15 XIAOYAO", (-220, 1180), (70, -940), 1891, 214, 34, "easy"),
    ("Lingyun", "LINGYUN", (-780, 1340), (-980, -820), 1380, 471, 30, "advanced"),
    ("Sunshine Avenue", "SUNSHINE", (-90, 940), (-380, -975), 1004, 184, 100, "intermediate"),
    ("H16 Twilight", "H16 TWILIGHT", (120, 820), (700, -960), 705, 118, 40, "easy"),
]


def difficulty_material(kind):
    return {"easy": GREEN, "intermediate": BLUE, "advanced": BLACK}.get(kind, WHITE)


def build_run(data, index):
    name, sign, start, end, length, drop, width, difficulty = data
    a = Vector((start[0], start[1], terrain_height(*start) + 2.6))
    b = Vector((end[0], end[1], terrain_height(*end) + 2.6))
    controls = []
    for t in [0.0, 0.18, 0.38, 0.58, 0.78, 1.0]:
        p = a.lerp(b, t)
        p.x += math.sin(t * math.pi * (2.0 + index * 0.11)) * (35.0 + index * 4.0)
        p.y += math.sin(t * math.pi * 1.7 + index) * 25.0
        p.z = terrain_height(p.x, p.y) + 3.0
        controls.append(p)
    points = []
    for seg in range(len(controls) - 1):
        p0 = controls[max(0, seg - 1)]
        p1 = controls[seg]
        p2 = controls[seg + 1]
        p3 = controls[min(len(controls) - 1, seg + 2)]
        for step in range(10 if seg < len(controls) - 2 else 11):
            t = step / 10.0
            t2 = t * t
            t3 = t2 * t
            p = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
            p.z = terrain_height(p.x, p.y) + 3.2
            points.append(p)
    verts = []
    for i, p in enumerate(points):
        tangent = (points[min(i + 1, len(points) - 1)] - points[max(0, i - 1)]).normalized()
        side = Vector((-tangent.y, tangent.x, 0)).normalized() * (width / 2.0)
        verts.extend([tuple(p + side), tuple(p - side)])
    faces = [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(len(points) - 1)]
    mesh = bpy.data.meshes.new(name + " mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(SNOW_RUN)
    obj = bpy.data.objects.new(name, mesh)
    COL_RUNS.objects.link(obj)
    prop(obj, public_length_m=length, public_drop_m=drop, public_width_m=width, difficulty=difficulty, source="Official Beidahu piste table / 2026 map cross-check")

    accent = difficulty_material(difficulty)
    # Edge markers and colored trail boards make the terrain legible at aerial distance.
    for i in range(3, len(points) - 1, max(3, int(32 / max(1, width / 20)))):
        p = points[i]
        tangent = (points[i + 1] - points[i - 1]).normalized()
        side = Vector((-tangent.y, tangent.x, 0)).normalized()
        for s in (-1, 1):
            q = p + side * (width * 0.49)
            q.z = terrain_height(q.x, q.y) + 3.0
            add_cylinder("trail marker pole", q, q + Vector((0, 0, 2.8)), 0.075, accent, COL_SIGNS, 7)
            add_cube("trail marker flag", q + Vector((0, 0, 2.55)), (0.34, 0.08, 0.34), accent, COL_SIGNS, bevel=0.04)
    # Compact label board near the lower landing.
    label_p = points[-5].copy()
    label_p.z = terrain_height(label_p.x, label_p.y) + 5.4
    add_cube(name + " label board", (label_p.x, label_p.y, label_p.z), (11, 0.35, 2.4), accent, COL_SIGNS, bevel=0.15)
    add_text(name + " label", sign, (label_p.x, label_p.y - 0.2, label_p.z + 0.03), 0.62, WHITE, COL_SIGNS, rot=(math.pi / 2, 0, math.pi / 2))
    return controls[0], controls[-1]


def build_runs():
    landings = []
    for i, data in enumerate(RUN_DATA):
        landings.append(build_run(data, i))
    # Beginner learning field and fencing at the resort base.
    add_cube("Beginner learning field", (0, -900, 22), (800, 290, 1.5), SNOW_RUN, COL_RUNS, bevel=8)
    for x in range(-380, 381, 38):
        add_cylinder("beginner red net post", (x, -1030, 23), (x, -1030, 25.2), 0.055, RED_NET, COL_RUNS, 6)
        add_cylinder("beginner red net post", (x, -770, 23), (x, -770, 25.2), 0.055, RED_NET, COL_RUNS, 6)
    return landings


LIFT_DATA = [
    ("G", "gondola", (-850, -930), (-560, 1420), 2100, 678),
    ("A", "gondola", (340, -930), (420, 1600), 2100, 680),
    ("D", "gondola", (910, -890), (820, 1450), 1949, 618),
    ("K", "gondola", (-1180, -820), (-780, 1380), 2008, 601),
    ("J", "gondola", (-420, -920), (-780, 1260), 1432, 388),
    ("H", "chair", (120, -900), (-980, 1270), 1224, 361),
    ("C", "chair", (-500, -940), (-950, 840), 1024, 188),
    ("B", "chair", (-160, -940), (-140, 630), 888, 199),
    ("E", "gondola", (550, -980), (620, 720), 1573, 301),
    ("UU", "gondola", (1020, -950), (1110, 330), 678, 88),
    ("O", "gondola", (1280, -880), (1330, 680), 1740, 320),
    ("M", "gondola", (790, -920), (1060, 1180), 1500, 520),
]


def make_gondola(name, pos, t, color=METAL_RED):
    x, y, z = pos
    hanger = add_cylinder(name + " hanger", (x, y, z + 10), (x, y, z + 4.2), 0.075, METAL, COL_LIFTS, 7)
    body = add_cube(name + " cabin", (x, y, z + 2.55), (3.8, 2.3, 3.2), GLASS_COLD, COL_LIFTS, bevel=0.28)
    add_cube(name + " cabin lower", (x, y, z + 1.15), (3.95, 2.38, 0.45), color, COL_LIFTS, bevel=0.12)
    add_cube(name + " cabin roof", (x, y, z + 4.2), (4.1, 2.45, 0.22), color, COL_LIFTS, bevel=0.09)
    for side in (-1, 1):
        add_cube(name + " window mullion", (x + side * 1.0, y, z + 2.6), (0.08, 2.4, 2.5), METAL, COL_LIFTS)
    return body


def make_chair(name, pos, t):
    x, y, z = pos
    add_cylinder(name + " hanger", (x, y, z + 7.8), (x, y, z + 4.4), 0.06, METAL, COL_LIFTS, 6)
    add_cube(name + " seat", (x, y, z + 3.95), (3.2, 1.25, 0.18), METAL_RED, COL_LIFTS, bevel=0.05)
    add_cube(name + " back", (x, y + 0.48, z + 4.7), (3.2, 0.15, 1.25), METAL_RED, COL_LIFTS, bevel=0.05)
    for side in (-1, 1):
        add_cylinder(name + " arm", (x + side * 1.28, y - 0.3, z + 4.1), (x + side * 1.28, y + 0.42, z + 5.0), 0.05, METAL, COL_LIFTS, 6)


def build_lift(data, index):
    name, kind, base, top, public_length, public_drop = data
    base = Vector((base[0], base[1], terrain_height(*base) + 2.0))
    top = Vector((top[0], top[1], terrain_height(*top) + 2.0))
    line_points = []
    for i in range(15):
        t = i / 14.0
        p = base.lerp(top, t)
        p.z = terrain_height(p.x, p.y) + 29.0 + 8.0 * math.sin(math.pi * t)
        line_points.append(tuple(p))
    add_curve(name + " cable", line_points, 0.075, BLACK, COL_LIFTS)
    direction = Vector((top.x - base.x, top.y - base.y, 0)).normalized()
    normal = Vector((-direction.y, direction.x, 0))
    tower_count = 5 if public_length < 1000 else 8
    for ti in range(1, tower_count + 1):
        t = ti / (tower_count + 1)
        p = base.lerp(top, t)
        ground = terrain_height(p.x, p.y)
        tower_h = 27.5 + 2.0 * math.sin(t * math.pi)
        add_cylinder(name + " tower mast", (p.x, p.y, ground), (p.x, p.y, ground + tower_h), 1.1, METAL_RED, COL_LIFTS, 10)
        top_p = Vector((p.x, p.y, ground + tower_h))
        add_cylinder(name + " cross arm", top_p - normal * 12.0, top_p + normal * 12.0, 0.42, METAL, COL_LIFTS, 8)
        for s in (-1, 1):
            wheel = add_cylinder(name + " pulley", top_p + normal * s * 8.5, top_p + normal * s * 9.2 + Vector((0, 0, -0.5)), 0.72, METAL, COL_LIFTS, 12)
    for ci, t in enumerate([0.08, 0.22, 0.36, 0.50, 0.64, 0.78, 0.92]):
        p = base.lerp(top, t)
        p.z = terrain_height(p.x, p.y) + 31.0 + 8.0 * math.sin(math.pi * t)
        if kind == "chair":
            make_chair(name + " chair " + str(ci), p, t)
        else:
            make_gondola(name + " cabin " + str(ci), p, t, METAL_ORANGE if name in ("A", "G") else METAL_RED)
    make_lift_station(name + " base station", base, top, kind, lower=True)
    make_lift_station(name + " top station", top, base, kind, lower=False)
    prop(bpy.data.objects[name + " cable"], public_length_m=public_length, public_drop_m=public_drop, lift_type=kind, source="Official Beidahu lift table / public map")


def make_lift_station(name, p, other, kind, lower=True):
    x, y = p.x, p.y
    z = terrain_height(x, y)
    add_cube(name + " house", (x, y, z + 6.0), (42, 25, 12), ROOF if not lower else METAL_RED, COL_LIFTS, bevel=2.0)
    add_cube(name + " glazed front", (x, y - 12 if lower else y + 12, z + 6.4), (34, 0.35, 7.5), GLASS, COL_LIFTS)
    add_cube(name + " snow lid", (x, y, z + 12.7), (45, 28, 1.8), ROOF_SNOW, COL_LIFTS, bevel=1.2)
    add_text(name + " station sign", name.split(" ")[0] + " STATION", (x, y - 12.4 if lower else y + 12.4, z + 10.2), 1.15, WHITE, COL_SIGNS, rot=(math.pi / 2, 0, 0))


def build_lifts():
    for i, data in enumerate(LIFT_DATA):
        build_lift(data, i)
    # Snowmaking cannons visible at the lower piste junctions.
    for i, (x, y) in enumerate([(-330, -830), (120, -855), (540, -820), (990, -780), (-820, -530), (780, -460), (280, 40), (-520, 100)]):
        z = terrain_height(x, y) + 3.0
        add_cylinder("snow cannon body", (x, y, z), (x, y, z + 2.8), 0.55, METAL, COL_RIME, 10)
        add_cylinder("snow cannon barrel", (x, y, z + 2.8), (x + 1.8, y + 0.1, z + 4.0), 0.24, METAL, COL_RIME, 8)
        add_curve("snow cannon mist", [(x + 1.8, y + 0.1, z + 4.0), (x + 5.5, y + 0.1, z + 5.0), (x + 10.0, y + 1.0, z + 5.7)], 0.08, RIME, COL_RIME)


def build_building(name, x, y, width, depth, floors, sign=None, style="hotel"):
    floor_h = 4.0
    h = floors * floor_h
    body_mat = STONE if style == "hotel" else WOOD_LIGHT
    add_cube(name + " main mass", (x, y, terrain_height(x, y) + h / 2 + 1.0), (width, depth, h), body_mat, COL_VILLAGE, bevel=1.0)
    # Timber structural frame and fieldstone plinth.
    z0 = terrain_height(x, y) + 1.0
    add_cube(name + " plinth", (x, y, z0 + 0.7), (width + 1.0, depth + 1.0, 1.4), STONE, COL_VILLAGE, bevel=0.25)
    for side in (-1, 1):
        front_y = y + side * (depth / 2 + 0.08)
        for level in range(floors):
            z = z0 + 1.2 + level * floor_h
            add_cube(name + " floor rail", (x, front_y, z), (width + 0.4, 0.18, 0.16), WOOD, COL_VILLAGE)
            for i in range(max(2, int(width / 8))):
                wx = x - width / 2 + 4.0 + i * (width - 8.0) / max(1, int(width / 8) - 1)
                add_cube(name + " warm window", (wx, front_y + side * 0.09, z + 1.5), (3.0, 0.18, 2.25), GLASS, COL_VILLAGE, bevel=0.1)
                add_cube(name + " window frame", (wx - 1.62, front_y + side * 0.12, z + 1.5), (0.12, 0.24, 2.5), WOOD, COL_VILLAGE)
                add_cube(name + " window frame", (wx + 1.62, front_y + side * 0.12, z + 1.5), (0.12, 0.24, 2.5), WOOD, COL_VILLAGE)
    # Pitched lodge roof plus separate snow layer so the snow reads in aerial view.
    roof_z = z0 + h + 1.2
    roof = add_cone(name + " pitched roof", (x, y, roof_z), max(width, depth) * 0.68, 0.0, 4.6, ROOF, COL_VILLAGE, rot=math.pi / 4, vertices=4)
    roof.scale.y = depth / max(width, depth)
    snowroof = add_cone(name + " snow roof", (x, y, roof_z + 2.0), max(width, depth) * 0.67, 0.0, 1.2, ROOF_SNOW, COL_VILLAGE, rot=math.pi / 4, vertices=4)
    snowroof.scale.y = depth / max(width, depth)
    # Balconies and a deep entrance canopy.
    for side in (-1, 1):
        for level in range(1, floors):
            add_cube(name + " balcony deck", (x, y + side * (depth / 2 + 1.0), z0 + level * floor_h + 0.25), (width * 0.82, 2.0, 0.22), WOOD, COL_VILLAGE, bevel=0.08)
            add_cube(name + " balcony rail", (x, y + side * (depth / 2 + 2.0), z0 + level * floor_h + 1.45), (width * 0.82, 0.12, 1.0), WOOD_LIGHT, COL_VILLAGE)
    add_cube(name + " entrance canopy", (x, y - depth / 2 - 3.2, z0 + 5.2), (min(14.0, width * 0.45), 6.0, 0.55), WOOD, COL_VILLAGE, bevel=0.3)
    if sign:
        add_cube(name + " sign panel", (x, y - depth / 2 - 3.35, z0 + 7.0), (min(18.0, width * 0.6), 0.22, 2.2), WOOD_DARK, COL_SIGNS, bevel=0.18)
        add_text(name + " sign", sign, (x, y - depth / 2 - 3.49, z0 + 7.05), 1.0, SIGN_YELLOW, COL_SIGNS, rot=(math.pi / 2, 0, 0))
    prop(bpy.data.objects[name + " main mass"], role="hotel", public_name=sign or name, floors=floors, source="Official Beidahu hotel navigation list")


def build_village():
    # Snow village and the ski-in / ski-out lodge cluster.
    add_cube("Village road", (0, -1110, 13), (2850, 120, 3), ROAD, COL_VILLAGE, bevel=8)
    add_cube("Village road snow edges", (0, -1042, 15), (2850, 11, 3.5), ROAD_EDGE, COL_VILLAGE, bevel=4)
    add_cube("Village road snow edges", (0, -1178, 15), (2850, 11, 3.5), ROAD_EDGE, COL_VILLAGE, bevel=4)
    add_cube("Ski base plaza", (0, -895, 18), (1800, 520, 3), ROAD, COL_VILLAGE, bevel=16)
    add_cube("Ski base plaza snow layer", (0, -895, 20), (1775, 496, 1.3), SNOW_RUN, COL_VILLAGE, bevel=14)

    hotels = [
        ("Club Med Beidahu", -620, -1120, 300, 100, 5, "CLUB MED"),
        ("Holiday Hotel", -220, -1118, 250, 95, 4, "HOLIDAY"),
        ("North America Time", 120, -1118, 290, 100, 5, "NORTH AMERICA"),
        ("Shanhuju", 510, -1118, 240, 94, 4, "SHANHUJU"),
        ("Star Camp", 850, -1118, 220, 90, 3, "STAR CAMP"),
        ("Indigo Lodge", -370, -925, 250, 95, 4, "INDIGO"),
        ("Snow Town Lodge", 420, -925, 320, 110, 4, "SNOW TOWN"),
    ]
    for item in hotels:
        build_building(*item)

    # Equipment hall: a more industrial glass building close to the lifts.
    x, y = 0, -760
    add_cube("Equipment Hall", (x, y, 33), (300, 88, 35), STONE, COL_VILLAGE, bevel=2.5)
    add_cube("Equipment Hall glass facade", (x, y - 44.5, 35), (280, 1.2, 26), GLASS, COL_VILLAGE, bevel=0.5)
    add_cube("Equipment Hall red fascia", (x, y - 45.3, 53), (292, 2.0, 4), METAL_RED, COL_VILLAGE, bevel=0.4)
    add_text("Equipment Hall sign", "BEIDAHU SKI CENTER", (x, y - 46.7, 51), 3.0, WHITE, COL_SIGNS, rot=(math.pi / 2, 0, 0))
    for i in range(-10, 11):
        xx = x + i * 12.4
        add_cube("equipment window mullion", (xx, y - 45.4, 34), (0.7, 2.1, 24), METAL, COL_VILLAGE)
        if i % 2 == 0:
            add_cube("ski rack", (xx, y - 50, 23), (2.5, 4.5, 5.5), WOOD, COL_VILLAGE, bevel=0.4)
            for q in range(-3, 4):
                add_cylinder("rental ski", (xx + q * 0.18, y - 52.2, 25), (xx + q * 0.18 + 0.8, y - 52.2, 32), 0.04, SIGN_YELLOW if q % 2 else SIGN_CYAN, COL_VILLAGE, 6)

    # Entrance plaza, lamps, banners and a clock tower.
    add_cube("Welcome forecourt", (0, -660, 21), (1000, 100, 2.5), SNOW_RUN, COL_VILLAGE, bevel=10)
    for xx in range(-460, 461, 70):
        add_cylinder("plaza light post", (xx, -690, 22), (xx, -690, 39), 0.33, METAL, COL_LIGHTS, 8)
        add_uv_sphere("plaza warm light", (xx, -690, 40), (1.2, 1.2, 1.2), LIGHT, COL_LIGHTS, 12, 8)
    add_cube("Welcome clock tower", (-520, -700, 55), (38, 38, 110), STONE, COL_VILLAGE, bevel=1.5)
    add_cube("Welcome clock face", (-520, -720, 94), (24, 1.0, 24), GLASS, COL_LIGHTS, bevel=1.0)
    add_text("clock tower label", "BDH", (-520, -721, 94), 4.0, SIGN_YELLOW, COL_SIGNS, rot=(math.pi / 2, 0, 0))
    for xx in range(-420, 421, 140):
        add_cube("vertical welcome banner", (xx, -698, 37), (0.35, 0.25, 20), SIGN_CYAN, COL_SIGNS)
        add_cube("vertical welcome banner", (xx + 9, -698, 37), (0.35, 0.25, 20), SIGN_YELLOW, COL_SIGNS)

    # A small frozen pond and a bridge give visitors a slower, non-ski view.
    add_cube("Frozen pond", (1120, -1045, 17), (350, 160, 1.2), FROST_BLUE, COL_VILLAGE, bevel=16)
    add_cube("Pond snow rim", (1120, -1045, 18), (370, 180, 1.2), SNOW, COL_VILLAGE, bevel=18)
    add_cube("Pond timber bridge", (1120, -1045, 24), (80, 220, 3.2), WOOD, COL_VILLAGE, bevel=1.2)
    for yy in range(-1140, -940, 20):
        add_cube("bridge rail", (1120 - 42, yy, 38), (4, 3, 26), WOOD_DARK, COL_VILLAGE)
        add_cube("bridge rail", (1120 + 42, yy, 38), (4, 3, 26), WOOD_DARK, COL_VILLAGE)


def create_hero_tree(name, x, y, scale=1.0, rime=True):
    ground = terrain_height(x, y)
    h = 34.0 * scale
    trunk_base = ground + 1.0
    trunk_points = [Vector((x, y, trunk_base)), Vector((x + 1.8 * scale, y - 1.5 * scale, ground + h * 0.28)), Vector((x - 1.0 * scale, y + 1.0 * scale, ground + h * 0.56)), Vector((x + 0.8 * scale, y, ground + h * 0.78))]
    for i in range(len(trunk_points) - 1):
        add_cylinder(name + " trunk", trunk_points[i], trunk_points[i + 1], (2.3 - i * 0.45) * scale, WOOD_BROWN if i == 0 else WOOD_DARK, COL_FOREST, 12)
    # Thick branching silhouette, then hundreds of small needle sprays.
    for level in range(4):
        z = ground + h * (0.38 + level * 0.13)
        count = 9 if level < 3 else 7
        for b in range(count):
            ang = (math.tau * b / count) + level * 0.45
            length = (13.0 - level * 1.7) * scale * (0.84 + random.random() * 0.28)
            root = Vector((x, y, z)) + Vector((random.uniform(-0.8, 0.8), random.uniform(-0.8, 0.8), random.uniform(-0.6, 0.6))) * scale
            tip = root + Vector((math.cos(ang) * length, math.sin(ang) * length, -length * (0.16 + level * 0.015)))
            mid = root.lerp(tip, 0.55) + Vector((0, 0, 1.4 * scale))
            add_cylinder(name + " branch", root, mid, 0.34 * scale, WOOD_DARK, COL_FOREST, 8)
            add_cylinder(name + " branch", mid, tip, 0.17 * scale, WOOD_BROWN, COL_FOREST, 7)
            for k in range(5):
                t = (k + 1) / 6.0
                center = root.lerp(tip, t)
                for q in range(3):
                    aa = ang + (q - 1) * 0.34
                    needle_tip = center + Vector((math.cos(aa) * (2.2 + q * 0.5) * scale, math.sin(aa) * (2.2 + q * 0.5) * scale, (0.7 + 0.55 * q) * scale))
                    add_cone_between(name + " needle spray", center, needle_tip, 0.13 * scale, NEEDLE if q else NEEDLE_DARK, COL_FOREST)
                    if rime and (k + q + level) % 3 == 0:
                        frost_tip = needle_tip + Vector((0, 0, 0.45 * scale))
                        add_cone_between(name + " rime tip", needle_tip, frost_tip, 0.11 * scale, RIME, COL_RIME)
    prop(bpy.data.objects.get(name + " trunk"), species="rime spruce", detail="hero tree with branching trunks, needle sprays and frost tips", reference="user-provided tree detail image")


def make_low_spruce_template():
    roots = []
    roots.append(add_cone("forest spruce trunk", (0, 0, 8), 1.2, 0.35, 16, WOOD_DARK, COL_FOREST, vertices=8))
    for z, r, h in [(5, 8, 8), (10, 6.8, 7), (15, 5.2, 6), (20, 3.7, 5)]:
        roots.append(add_cone("forest spruce foliage", (0, 0, z), r, 0.6, h, NEEDLE, COL_FOREST, vertices=8))
    for obj in roots:
        obj.hide_render = True
        obj.hide_viewport = True
    return roots


def instance_template(template, name, loc, scale, rime=False):
    created = []
    for source in template:
        obj = source.copy()
        obj.data = source.data
        obj.hide_render = False
        obj.hide_viewport = False
        obj.name = name + " · " + source.name
        obj.location = (loc[0], loc[1], loc[2])
        obj.scale = (scale, scale, scale)
        if rime and "foliage" in obj.name:
            obj.data.materials.clear()
            obj.data.materials.append(RIME)
        COL_FOREST.objects.link(obj)
        created.append(obj)
    return created


def build_forest():
    template = make_low_spruce_template()
    # Long forest bands leave a clean, readable corridor around the named pistes.
    hero_locations = [(-1060, -620, 1.0), (1110, -690, 1.15), (-1390, 500, 1.35), (1410, 640, 1.15), (-180, -530, 0.95), (620, -560, 1.1)]
    for i, (x, y, s) in enumerate(hero_locations):
        create_hero_tree("Rime spruce hero %02d" % i, x, y, s, True)
    for i in range(265):
        x = random.uniform(-1640, 1640)
        y = random.uniform(-720, 1600)
        z = terrain_height(x, y)
        # Keep a wide corridor around the base village and the main named ribbons.
        if y < -760 and abs(x) < 1300:
            continue
        nearest_run = min(abs(x - run[2][0]) + abs(y - run[2][1]) for run in RUN_DATA)
        if nearest_run < 180 and random.random() < 0.78:
            continue
        s = random.uniform(0.65, 1.65)
        instance_template(template, "Forest spruce %03d" % i, (x, y, z), s, random.random() < 0.22)


def build_rime_bushes():
    # Snow-laden deciduous silhouettes near the lodges complement the conifer forest.
    for i, (x, y) in enumerate([(-730, -1020), (-560, -980), (290, -1020), (700, -1010), (1020, -1000), (-900, -830), (950, -820)]):
        z = terrain_height(x, y) + 2
        for b in range(7):
            ang = math.tau * b / 7 + 0.22
            root = (x, y, z + 1)
            tip = (x + math.cos(ang) * (7 + i % 3), y + math.sin(ang) * (7 + i % 3), z + 7 + (b % 3) * 1.2)
            add_cylinder("rime willow branch", root, tip, 0.22, WOOD_DARK, COL_RIME, 7)
            for k in range(5):
                t = (k + 1) / 6
                p = Vector(root).lerp(Vector(tip), t)
                add_cone_between("rime twig", p, p + Vector((math.cos(ang + 0.7) * 2.4, math.sin(ang + 0.7) * 2.4, 1.7)), 0.07, RIME, COL_RIME)


def build_signs_and_metadata():
    # Large arrival sign, a trail color key and a small information board.
    add_cube("Arrival sign", (0, -560, 62), (300, 10, 58), WOOD_DARK, COL_SIGNS, bevel=3)
    add_text("Arrival sign text", "BEIDAHU SKI RESORT", (0, -566, 71), 6.4, SIGN_YELLOW, COL_SIGNS, rot=(math.pi / 2, 0, 0))
    add_text("Arrival sign subtext", "POWDER  ·  RIME  ·  MOUNTAINS", (0, -566, 58), 2.2, WHITE, COL_SIGNS, rot=(math.pi / 2, 0, 0))
    add_cube("Trail key board", (1390, -1010, 35), (155, 7, 100), WOOD_DARK, COL_SIGNS, bevel=2)
    add_text("Trail key title", "TRAIL KEY", (1390, -1014, 72), 3.1, WHITE, COL_SIGNS, rot=(math.pi / 2, 0, 0))
    for i, (label, mat) in enumerate([("EASY", GREEN), ("INTERMEDIATE", BLUE), ("ADVANCED", BLACK)]):
        yy = -1018 - i * 22
        add_cube("trail key swatch", (1354, yy, 55 - i * 21), (17, 1.1, 8), mat, COL_SIGNS, bevel=0.8)
        add_text("trail key label", label, (1408, yy - 0.7, 55 - i * 21), 2.3, WHITE, COL_SIGNS, rot=(math.pi / 2, 0, 0), align="LEFT")
    add_text("research plaque", (-1400, -970, 30), 0.01, WHITE, COL_META) if False else None


def setup_lighting_and_cameras():
    world = bpy.data.worlds.new("Beidahu winter atmosphere")
    SCENE.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    bg.inputs["Color"].default_value = (*hex_color("#8cb9d4"), 1.0)
    bg.inputs["Strength"].default_value = 0.38

    bpy.ops.object.light_add(type="SUN", location=(-900, -800, 1700))
    sun = link_only(bpy.context.object, COL_LIGHTS)
    sun.name = "Winter low sun"
    sun.data.energy = 3.2
    sun.data.angle = math.radians(8)
    sun.data.color = hex_color("#ffe5c4")
    look_at(sun, (0, 120, 260))

    bpy.ops.object.light_add(type="AREA", location=(0, -500, 220))
    area = link_only(bpy.context.object, COL_LIGHTS)
    area.name = "Village soft fill"
    area.data.energy = 2800
    area.data.shape = "DISK"
    area.data.size = 450
    area.data.color = hex_color("#b6ddf3")
    look_at(area, (0, -800, 0))

    bpy.ops.object.camera_add(location=(2480, -2850, 1530))
    cam = link_only(bpy.context.object, COL_META)
    cam.name = "Camera · full resort panorama"
    cam.data.lens = 34
    cam.data.clip_end = 9000
    look_at(cam, (0, 180, 390))
    SCENE.camera = cam

    bpy.ops.object.camera_add(location=(210, -790, 17))
    eye = link_only(bpy.context.object, COL_META)
    eye.name = "Camera · immersive ski village"
    eye.data.lens = 26
    eye.data.clip_end = 2500
    look_at(eye, (210, 140, 210))
    prop(eye, walkthrough_spawn="equipment hall / ski village", controls="WASD + mouse / touch")

    # Low-density atmospheric volume makes the upper lifts disappear into frost.
    fog = add_cube("Mountain frost volume", (0, 520, 460), (3500, 2600, 900), None, COL_RIME)
    fog.display_type = "WIRE"
    fog.hide_render = True
    prop(SCENE, atmospheric_frost="Use Eevee volumetric world or enable fog in the walkthrough")


def add_scene_metadata():
    meta = bpy.data.objects.new("README · Beidahu model metadata", None)
    COL_META.objects.link(meta)
    prop(meta,
         title="Beidahu Ski Resort immersive panorama",
         location="Jilin, China; public coordinates approx 43.4100 N, 126.6200 E",
         season="2026-27 public parameter snapshot",
         public_trails="81 trails / 86.5 km / 285 hectares / 15 lifts (Jilin provincial report, 2026-11-17)",
         official_piste_table="34 named alpine pistes; H18 4264 m; H10 3000 m; D14 2823 m; G lift 2100 m / 678 m drop",
         map_reference="OpenStreetMap / OpenSkiMap cross-check, Beidahu Jilin map page",
         visual_note="Full resort is a readable normalized panorama; each named run and lift stores the public measured value in custom properties",
         tree_note="Hero rime spruces use modeled trunk, branch, needle-spray and frost-tip layers; distance forest uses shared mesh instances",
         license_note="Reference images are retained for modeling study only; generated geometry and procedural materials are original scene assets")
    # A text object that is easy to find when opening Blender.
    add_text("scene title", "BEIDAHU  SKI  RESORT", (-1300, -1220, 31), 9.0, SIGN_CYAN, COL_META, rot=(math.pi / 2, 0, 0), extrude=0.08)


def export_scene():
    blend_path = ROOT / "Beidahu_Ski_Resort.blend"
    glb_path = ROOT / "Beidahu_Ski_Resort.glb"
    SCENE.render.filepath = str(ROOT / "beidahu_overview.png")
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    try:
        bpy.ops.export_scene.gltf(filepath=str(glb_path), export_format="GLB", export_apply=True, export_materials="EXPORT")
    except TypeError:
        bpy.ops.export_scene.gltf(filepath=str(glb_path), export_format="GLB", export_apply=True)
    stats = {
        "objects": len(bpy.data.objects),
        "meshes": len(bpy.data.meshes),
        "materials": len(bpy.data.materials),
        "runs_modeled": len(RUN_DATA),
        "lifts_modeled": len(LIFT_DATA),
        "references": [
            "https://www.beidahu.com/about/6.html",
            "https://www.beidahu.com/about/7.html",
            "http://jl.gov.cn/yaowen/202611/t20261117_3686608.html",
            "https://shredindex.com/resort/beidahujilin/map",
            "https://www.bigemap.net/city-143337.html",
        ],
    }
    (ROOT / "scene_stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    build_terrain()
    build_runs()
    build_lifts()
    build_village()
    build_forest()
    build_rime_bushes()
    build_signs_and_metadata()
    setup_lighting_and_cameras()
    add_scene_metadata()
    export_scene()
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "Beidahu_Ski_Resort.blend"))
    print("BEIDAHU_BUILD_DONE", len(bpy.data.objects), len(bpy.data.meshes), flush=True)


if __name__ == "__main__":
    main()
