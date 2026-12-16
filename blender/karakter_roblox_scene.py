# Karakter BARU gaya Roblox (blocky) — dibangun lewat kode Blender Python.
# Animasi 5 detik: lompat, melambai, menoleh/berayun, kaki melangkah.
# Render: Eevee, 1080x1920, 30 fps, frame 1..150.
import bpy, math, os
from mathutils import Vector

BASE = os.environ.get("ROBLOX_BASE", "/home/hatch/workspace/render-roblox-3d")
os.makedirs(BASE, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 150
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.eevee.taa_render_samples = 16  # v2: lebih cepat, kualitas datar tetap bersih
scene.eevee.use_soft_shadows = True
scene.eevee.shadow_cube_size = '1024'
scene.eevee.use_gtao = False  # v2: GTAO mati, render jauh lebih cepat
scene.view_settings.view_transform = 'Standard'  # warna datar cerah khas Roblox
scene.view_settings.look = 'None'

def mat(name, color, roughness=0.55, emission=None, strength=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = roughness
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1.0)
        b.inputs["Emission Strength"].default_value = strength
    return m

# v2: warna dipekatkan khas Roblox (nilai linear Principled)
SKIN   = mat("KulitKuning", (1.0, 0.52, 0.0))
BLUE   = mat("TorsoBiru",   (0.0, 0.12, 0.95))
BLUE_D = mat("BiruGelap",   (0.0, 0.05, 0.55))
GREEN  = mat("KakiHijau",   (0.0, 0.48, 0.05))
BLACK  = mat("Hitam",       (0.01, 0.01, 0.015), 0.45)
WHITE  = mat("Putih",       (0.95, 0.95, 0.95))
RED    = mat("TopiMerah",   (0.80, 0.015, 0.015))
RED_D  = mat("MerahGelap",  (0.45, 0.01, 0.01))
ORANGE = mat("Oranye",      (0.95, 0.30, 0.0))
BASE_G = mat("Baseplate",   (0.05, 0.62, 0.10), 0.8)
BASE_D = mat("StudHijau",   (0.03, 0.50, 0.08), 0.8)
WALL   = mat("Langit",      (0.10, 0.45, 0.95), 0.95)
CLOUD  = mat("AwanPutih",   (1.0, 1.0, 1.0), 0.9)
YELLOW = mat("Bintang",     (1.0, 0.65, 0.0), 0.4, emission=(1.0,0.6,0.0), strength=0.35)
PINK   = mat("Pipi",        (1.0, 0.18, 0.28), 0.6, emission=(1.0,0.2,0.3), strength=0.15)

def parent_keep(child, parent):
    bpy.context.view_layer.update()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()

def box(name, loc, dims, material, bevel=0.035, parent=None, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        mod = o.modifiers.new("Bevel", 'BEVEL')
        mod.width = bevel; mod.segments = 3; mod.limit_method = 'ANGLE'
    o.data.materials.append(material)
    if parent: parent_keep(o, parent)
    return o

def cyl(name, loc, radius, depth, material, vertices=32, rot=(0,0,0), parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth,
                                        location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    if parent: parent_keep(o, parent)
    return o

def sphere(name, loc, radius, material, scale=(1,1,1), parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc,
                                         segments=32, ring_count=16)
    o = bpy.context.active_object; o.name = name; o.scale = scale
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    if parent: parent_keep(o, parent)
    return o

def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = loc; o.empty_display_size = 0.15
    if parent: parent_keep(o, parent)
    return o

def star(name, center, r_out, r_in, thickness, material, parent=None):
    """Prisma bintang 5 titik utuh di bidang XZ, tebal ke arah Y (logo dada v2)."""
    cx, cy, cz = center
    pts = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(90 + i * 36)  # satu titik bintang ke atas (+Z)
        pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    hy = thickness / 2.0
    verts = [(x, cy - hy, z) for x, z in pts] + [(x, cy + hy, z) for x, z in pts]
    faces = []
    faces.append(tuple(range(9, -1, -1)))          # tutup depan (-Y)
    faces.append(tuple(range(10, 20)))             # tutup belakang (+Y)
    for i in range(10):
        j = (i + 1) % 10
        faces.append((i, j, 10 + j, 10 + i))       # sisi
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(material)
    if parent: parent_keep(o, parent)
    return o

# ---------- lingkungan: baseplate Roblox + studs + awan kotak ----------
box("Baseplate", (0, 0.8, -0.11), (9.0, 7.0, 0.22), BASE_G, bevel=0.02)
for ix in range(-4, 5):
    for iy in range(-2, 5):
        if abs(ix) <= 1 and iy in (-1, 0, 1):
            continue  # area pijakan karakter bersih
        cyl(f"Stud{ix}_{iy}", (ix*0.95, iy*0.95, 0.035), 0.30, 0.07, BASE_D, vertices=24)
# dinding langit jauh
box("DindingLangit", (0, 4.6, 3.0), (14.0, 0.2, 9.0), WALL, bevel=0.0)
# awan kotak ala Roblox
for i, (cx, cz, s) in enumerate([(-2.8, 4.6, 1.0), (2.9, 5.2, 1.25), (0.4, 6.0, 0.8)]):
    box(f"Awan{i}a", (cx, 4.1, cz), (1.7*s, 0.35, 0.55*s), CLOUD, bevel=0.12)
    box(f"Awan{i}b", (cx+0.45*s, 4.1, cz+0.32*s), (1.0*s, 0.35, 0.55*s), CLOUD, bevel=0.12)
# blok dekorasi samping
box("BlokOranye", (-2.45, 1.0, 0.35), (0.7, 0.7, 0.7), ORANGE, bevel=0.05, rot=(0,0,math.radians(18)))
box("BlokMerah", (2.5, 1.2, 0.30), (0.6, 0.6, 0.6), RED, bevel=0.05, rot=(0,0,math.radians(-14)))
sphere("BolaBintang", (2.5, 1.2, 0.85), 0.26, YELLOW)

# ---------- karakter ----------
root = empty("Root", (0, 0, 0))

# kaki v2: paha + betis dengan pivot lutut di z=0.54
legL = empty("PinggulKiri", (-0.30, 0, 1.02), root)
legR = empty("PinggulKanan", (0.30, 0, 1.02), root)
kneeL = empty("LututKiri", (-0.30, 0, 0.54), legL)
kneeR = empty("LututKanan", (0.30, 0, 0.54), legR)
for pivot, knee, sx, nm in [(legL, kneeL, -0.30, "Kiri"), (legR, kneeR, 0.30, "Kanan")]:
    box(f"Paha{nm}", (sx, 0, 0.79), (0.46, 0.52, 0.50), GREEN, bevel=0.045, parent=pivot)
    box(f"Betis{nm}", (sx, 0, 0.32), (0.44, 0.50, 0.46), GREEN, bevel=0.045, parent=knee)
    box(f"Sepatu{nm}", (sx, -0.08, 0.09), (0.50, 0.72, 0.18), BLACK, bevel=0.04, parent=knee)
    box(f"Sole{nm}", (sx, -0.08, 0.015), (0.52, 0.74, 0.05), WHITE, bevel=0.02, parent=knee)

# torso v3 LENTUR: 3 segmen berjenjang (pinggul -> perut -> dada),
# masing-masing pivot sendiri sehingga badan bisa membungkuk, miring
# ke samping, twist, dan melengkung (bukan kotak kaku utuh).
# Segmen sedikit tumpang-tindih agar tidak ada celah saat menekuk.
torso = empty("PinggulPivot", (0, 0, 1.02), root)          # segmen pinggul
box("Pinggul", (0, 0, 1.21), (1.22, 0.62, 0.42), BLUE, bevel=0.06, parent=torso)
box("IkatPinggang", (0, 0, 1.08), (1.24, 0.64, 0.16), BLUE_D, bevel=0.04, parent=torso)
waist = empty("PerutPivot", (0, 0, 1.38), torso)           # segmen perut (pinggang)
box("Perut", (0, 0, 1.54), (1.16, 0.58, 0.38), BLUE, bevel=0.055, parent=waist)
box("GarisPerut", (0, 0, 1.40), (1.18, 0.60, 0.07), BLUE_D, bevel=0.03, parent=waist)
chest = empty("DadaPivot", (0, 0, 1.70), waist)            # segmen dada
box("Dada", (0, 0, 1.93), (1.22, 0.62, 0.52), BLUE, bevel=0.06, parent=chest)
box("GarisDada", (0, 0, 1.72), (1.24, 0.64, 0.07), BLUE_D, bevel=0.03, parent=chest)
box("Kerah", (0, -0.05, 2.14), (0.70, 0.52, 0.14), BLUE_D, bevel=0.04, parent=chest)
# logo dada v2: bintang kuning utuh di atas badge lingkaran putih, tidak tertelan
cyl("LogoBadge", (0, -0.33, 1.95), 0.26, 0.045, WHITE, vertices=40,
    rot=(math.radians(90), 0, 0), parent=chest)
star("LogoBintang", (0, -0.385, 1.95), 0.19, 0.081, 0.055, YELLOW, parent=chest)

# lengan v2: lengan atas + lengan bawah dengan pivot siku di z=1.54
# v3: bahu menempel ke dada agar mengikuti lengkungan badan
armL = empty("BahuKiri", (-0.82, 0, 2.02), chest)   # lengan penonton-kiri
armR = empty("BahuKanan", (0.82, 0, 2.02), chest)   # lengan melambai
elbowL = empty("SikuKiri", (-0.82, 0, 1.54), armL)
elbowR = empty("SikuKanan", (0.82, 0, 1.54), armR)
for pivot, elbow, sx, nm in [(armL, elbowL, -0.82, "Kiri"), (armR, elbowR, 0.82, "Kanan")]:
    box(f"LenganAtas{nm}", (sx, 0, 1.79), (0.40, 0.48, 0.50), SKIN, bevel=0.055, parent=pivot)
    box(f"LenganBaju{nm}", (sx, 0, 1.94), (0.44, 0.52, 0.24), BLUE, bevel=0.05, parent=pivot)
    box(f"LenganBawah{nm}", (sx, 0, 1.29), (0.38, 0.46, 0.52), SKIN, bevel=0.055, parent=elbow)

# kepala: pivot di leher (v3: mengikuti dada yang lentur)
head = empty("LeherPivot", (0, 0, 2.14), chest)
box("Kepala", (0, 0, 2.62), (0.98, 0.88, 0.88), SKIN, bevel=0.11, parent=head)
# wajah di sisi -Y (menghadap kamera)
sphere("MataKiri", (-0.22, -0.45, 2.72), 0.085, BLACK, scale=(1, 0.35, 1.55), parent=head)
sphere("MataKanan", (0.22, -0.45, 2.72), 0.085, BLACK, scale=(1, 0.35, 1.55), parent=head)
sphere("KilauMataKiri", (-0.19, -0.485, 2.78), 0.028, WHITE, scale=(1, 0.3, 1), parent=head)
sphere("KilauMataKanan", (0.25, -0.485, 2.78), 0.028, WHITE, scale=(1, 0.3, 1), parent=head)
# senyum: kurva tabung hitam melengkung
cu = bpy.data.curves.new("Senyum", 'CURVE')
cu.dimensions = '3D'; cu.bevel_depth = 0.032; cu.bevel_resolution = 4
sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
for bp, p in zip(sp.bezier_points,
                 [(-0.24, -0.46, 2.42), (0.0, -0.49, 2.30), (0.24, -0.46, 2.42)]):
    bp.co = p; bp.handle_left_type = 'AUTO'; bp.handle_right_type = 'AUTO'
smile = bpy.data.objects.new("Senyum", cu)
bpy.context.collection.objects.link(smile)
smile.data.materials.append(BLACK)
parent_keep(smile, head)
# pipi v2: pink pekat, lebih besar, lebih menonjol dari muka
sphere("PipiKiri", (-0.37, -0.455, 2.45), 0.115, PINK,
       scale=(1, 0.28, 0.72), parent=head)
sphere("PipiKanan", (0.37, -0.455, 2.45), 0.115, PINK,
       scale=(1, 0.28, 0.72), parent=head)
# topi v2: cap berkubah (dome ellipsoid) + band + brim oval melengkung di depan
cap = empty("TopiPivot", (0.03, 0.02, 3.02), head)
sphere("TopiDome", (0.03, 0.03, 3.04), 1.0, RED, scale=(0.53, 0.48, 0.34), parent=cap)
cyl("TopiBand", (0.03, 0.03, 3.04), 0.52, 0.14, RED_D, vertices=40, parent=cap)
# band dibuat elips mengikuti kepala kotak
bpy.context.active_object.scale = (1.0, 0.92, 1.0)
brim = sphere("BrimTopi", (0.03, -0.62, 3.00), 1.0, RED,
              scale=(0.46, 0.34, 0.055), parent=cap)
brim.rotation_euler = (math.radians(-9), 0, 0)
sphere("KancingTopi", (0.03, 0.03, 3.39), 0.09, WHITE, scale=(1, 1, 0.55), parent=cap)
cap.rotation_euler = (0, math.radians(4), math.radians(-3))

# ---------- cahaya & dunia ----------
def area(name, loc, rot, energy, size, color=(1,1,1)):
    d = bpy.data.lights.new(name, 'AREA')
    d.energy = energy; d.shape = 'DISK'; d.size = size; d.color = color
    d.shadow_soft_size = 0.5
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    return o
area("Key", (-3.5, -4.5, 5.5), (math.radians(55), 0, math.radians(-35)), 520, 3.5)
area("Fill", (4.0, -3.0, 3.0), (math.radians(70), 0, math.radians(50)), 260, 2.5,
     color=(1.0, 0.95, 0.85))
sun_d = bpy.data.lights.new("Sun", 'SUN'); sun_d.energy = 1.35; sun_d.angle = 0.35
sun = bpy.data.objects.new("Sun", sun_d); bpy.context.collection.objects.link(sun)
sun.rotation_euler = (math.radians(48), 0, math.radians(-30))
world = bpy.data.worlds.new("World"); world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.10, 0.45, 0.95, 1.0)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.18
scene.world = world

# ---------- kamera ----------
bpy.ops.object.camera_add(location=(0.0, -7.6, 2.35))
cam = bpy.context.active_object; cam.name = "Kamera"; scene.camera = cam
cam.data.lens = 38
def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
look_at(cam, (0, 0, 1.62))

# ---------- animasi ----------
def key(obj, frame, loc=None, rot_deg=None, scale=None):
    if loc is not None:
        obj.location = loc; obj.keyframe_insert("location", frame=frame)
    if rot_deg is not None:
        obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        obj.keyframe_insert("rotation_euler", frame=frame)
    if scale is not None:
        obj.scale = scale; obj.keyframe_insert("scale", frame=frame)

D = math.degrees
# Root: lompat 2x + berayun menoleh kiri-kanan
for f, z, yaw in [(1,0,0),(25,0,-14),(42,0.62,-6),(58,0,10),(80,0,18),
                  (97,0.62,6),(113,0,-10),(135,0.28,0),(150,0,0)]:
    key(root, f, loc=(0,0,z), rot_deg=(0,0,yaw))
# squash-and-stretch v2: antisipasi jongkok, stretch di udara, squash saat mendarat
for f, s in [(1,(1,1,1)),(25,(1.07,1.07,0.90)),(42,(0.93,0.93,1.10)),
             (58,(1.10,1.10,0.86)),(68,(0.98,0.98,1.03)),(80,(1.07,1.07,0.90)),
             (97,(0.93,0.93,1.10)),(113,(1.10,1.10,0.86)),(123,(0.98,0.98,1.03)),
             (135,(1.04,1.04,0.95)),(150,(1,1,1))]:
    key(root, f, scale=s)
# Lengan kanan melambai: terangkat ke samping-atas, goyang
# rotasi Y negatif mengangkat lengan +X ke atas; rotasi Z memberi ayun lambaian
for f, ry, rz in [(1,-8,0),(20,-150,0),(35,-168,-16),(50,-152,16),
                  (65,-168,-16),(80,-152,16),(95,-168,-16),(110,-152,10),
                  (128,-120,0),(150,-8,0)]:
    key(armR, f, rot_deg=(0, ry, rz))
# Lengan kiri berayun berlawanan (maju-mundur)
for f, rx in [(1,0),(25,-32),(50,28),(75,-32),(100,28),(125,-20),(150,0)]:
    key(armL, f, rot_deg=(rx, 10, 0))
# Siku kanan v2: lengan bawah ikut bergoyang saat melambai (tekukan alami)
for f, ry, rx in [(1,0,0),(20,-18,-8),(35,14,-14),(50,-20,-6),(65,14,-14),
                  (80,-20,-6),(95,14,-14),(110,-14,-8),(128,-6,0),(150,0,0)]:
    key(elbowR, f, rot_deg=(rx, ry, 0))
# Siku kiri v2: tekukan maju mengikuti ayunan lengan
for f, rx in [(1,-6),(25,-38),(50,-10),(75,-38),(100,-10),(125,-26),(150,-6)]:
    key(elbowL, f, rot_deg=(rx, 0, 0))
# Kaki melangkah bergantian
for f, rx in [(1,0),(25,-30),(50,26),(75,-30),(100,26),(125,-16),(150,0)]:
    key(legL, f, rot_deg=(rx,0,0))
    key(legR, f, rot_deg=(-rx,0,0))
# Lutut v2: menekuk ke belakang saat kaki terangkat/mendarat
for f, kl, kr in [(1,4,4),(25,10,38),(42,26,26),(50,38,10),(58,30,30),
                  (75,10,38),(97,26,26),(100,38,10),(113,30,30),
                  (125,14,28),(150,4,4)]:
    key(kneeL, f, rot_deg=(kl,0,0))
    key(kneeR, f, rot_deg=(kr,0,0))
# Badan LENTUR v3: rotasi berjenjang pinggul/perut/dada (rx, ry, rz) derajat.
# rx+ = membungkuk ke depan (ke kamera), rx- = melengkung ke belakang,
# ry+ = miring ke kanan layar, rz = twist/berputar.
# Jumlah ketiga segmen = lengkungan total badan.
def key_badan(f, pinggul, perut, dada):
    key(torso, f, rot_deg=pinggul)
    key(waist, f, rot_deg=perut)
    key(chest, f, rot_deg=dada)
#            frame  pinggul        perut          dada           momen
key_badan(1,   (0, 2, 0),    (0, 3, 0),    (0, 4, 2))    # miring ringan pembuka
key_badan(12,  (2, 5, -3),   (3, 7, -5),   (4, 9, -7))   # goyang menari ke kanan (total miring 21)
key_badan(25,  (10, -2, 3),  (11, -2, 4),  (13, -3, 5))  # jongkok antisipasi: bungkuk total 34
key_badan(42,  (-5, -2, -4), (-6, -3, -5), (-7, -3, -6)) # puncak lompat: melengkung ke belakang -18 + twist
key_badan(58,  (11, 3, 2),   (12, 4, 3),   (14, 5, 4))   # mendarat: bungkuk dalam total 37
key_badan(70,  (2, -6, 5),   (3, -8, 6),   (4, -10, 8))  # rebound menari miring kiri -24 + twist
key_badan(80,  (9, 2, -3),   (10, 3, -4),  (12, 3, -5))  # jongkok lagi: bungkuk 31
key_badan(97,  (-6, 3, 4),   (-7, 4, 5),   (-8, 4, 6))   # puncak lompat 2: lengkung belakang -21
key_badan(113, (11, -3, -2), (12, -4, -3), (14, -5, -4)) # mendarat 2: bungkuk 37 miring kiri
key_badan(125, (-3, 6, -5),  (-4, 8, -6),  (-4, 9, -8))  # goyang menari kanan + sedikit lengkung belakang
key_badan(138, (-4, -2, 3),  (-5, -3, 4),  (-6, -3, 5))  # lompat kecil: lengkung belakang -15
key_badan(150, (0, 0, 0),    (0, 0, 0),    (0, 0, 0))    # kembali tegak
# Kepala menoleh + miring ceria; rx melawan bungkuk badan agar wajah tetap terlihat
for f, rx, rz, ry in [(1,-2,0,0),(12,-4,-9,-14),(25,-16,-6,-18),(42,8,8,14),
                      (58,-18,6,16),(70,-4,9,18),(80,-14,-8,-14),(97,9,-7,-16),
                      (113,-18,-6,-12),(125,5,-9,14),(138,6,5,8),(150,0,0,0)]:
    key(head, f, rot_deg=(rx, ry, rz))
# Kamera dolly halus mendekat lalu mundur sedikit
cam.keyframe_insert("location", frame=1)
cam.keyframe_insert("rotation_euler", frame=1)
cam.location = (0.55, -6.4, 2.15); look_at(cam, (0, 0, 1.66))
cam.keyframe_insert("location", frame=80)
cam.keyframe_insert("rotation_euler", frame=80)
cam.location = (0.0, -7.0, 2.30); look_at(cam, (0, 0, 1.62))
cam.keyframe_insert("location", frame=150)
cam.keyframe_insert("rotation_euler", frame=150)

# easing halus semua fcurve
for ob in bpy.data.objects:
    if ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.handle_left_type = 'AUTO'; kp.handle_right_type = 'AUTO'

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, "karakter_roblox.blend"))
print("SCENE ROBLOX OK — objek:", len(bpy.data.objects))
