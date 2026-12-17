# Karakter BARU gaya Roblox (blocky) — dibangun lewat kode Blender Python.
# Animasi 5 detik: lompat, melambai, menoleh/berayun, kaki melangkah.
# v6: garis lekukan senyum hitam DIHAPUS (mulut tertutup = kotak pipih lurus,
# tanpa lekukan), topi cap merah DIHAPUS diganti rambut keribo/afro hitam
# dari gumpalan bola-bola kecil. Mulut bicara tetap KOTAK seperti v5, tanpa suara.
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
MOUTH  = mat("MulutDalam",  (0.07, 0.008, 0.015), 0.7)   # v4: rongga mulut gelap
TONGUE = mat("Lidah",       (0.85, 0.13, 0.22), 0.5)     # v4: lidah merah muda
HAIR   = mat("RambutKeribo", (0.018, 0.018, 0.022), 0.9)  # v6: hitam pekat, kasar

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

# torso
torso = empty("TorsoPivot", (0, 0, 1.02), root)
box("Torso", (0, 0, 1.58), (1.22, 0.62, 1.12), BLUE, bevel=0.06, parent=torso)
box("IkatPinggang", (0, 0, 1.08), (1.24, 0.64, 0.16), BLUE_D, bevel=0.04, parent=torso)
box("Kerah", (0, -0.05, 2.10), (0.70, 0.52, 0.14), BLUE_D, bevel=0.04, parent=torso)
# logo dada v2: bintang kuning utuh di atas badge lingkaran putih, tidak tertelan
cyl("LogoBadge", (0, -0.33, 1.66), 0.27, 0.045, WHITE, vertices=40,
    rot=(math.radians(90), 0, 0), parent=torso)
star("LogoBintang", (0, -0.385, 1.66), 0.20, 0.085, 0.055, YELLOW, parent=torso)

# lengan v2: lengan atas + lengan bawah dengan pivot siku di z=1.54
armL = empty("BahuKiri", (-0.82, 0, 2.02), torso)   # lengan penonton-kiri
armR = empty("BahuKanan", (0.82, 0, 2.02), torso)   # lengan melambai
elbowL = empty("SikuKiri", (-0.82, 0, 1.54), armL)
elbowR = empty("SikuKanan", (0.82, 0, 1.54), armR)
for pivot, elbow, sx, nm in [(armL, elbowL, -0.82, "Kiri"), (armR, elbowR, 0.82, "Kanan")]:
    box(f"LenganAtas{nm}", (sx, 0, 1.79), (0.40, 0.48, 0.50), SKIN, bevel=0.055, parent=pivot)
    box(f"LenganBaju{nm}", (sx, 0, 1.94), (0.44, 0.52, 0.24), BLUE, bevel=0.05, parent=pivot)
    box(f"LenganBawah{nm}", (sx, 0, 1.29), (0.38, 0.46, 0.52), SKIN, bevel=0.055, parent=elbow)

# kepala: pivot di leher
head = empty("LeherPivot", (0, 0, 2.14), torso)
box("Kepala", (0, 0, 2.62), (0.98, 0.88, 0.88), SKIN, bevel=0.11, parent=head)
# wajah di sisi -Y (menghadap kamera)
sphere("MataKiri", (-0.22, -0.45, 2.72), 0.085, BLACK, scale=(1, 0.35, 1.55), parent=head)
sphere("MataKanan", (0.22, -0.45, 2.72), 0.085, BLACK, scale=(1, 0.35, 1.55), parent=head)
sphere("KilauMataKiri", (-0.19, -0.485, 2.78), 0.028, WHITE, scale=(1, 0.3, 1), parent=head)
sphere("KilauMataKanan", (0.25, -0.485, 2.78), 0.028, WHITE, scale=(1, 0.3, 1), parent=head)
# v6: garis lekukan senyum hitam DIHAPUS atas permintaan Niqqi.
# Mulut tertutup = kotak pipih lurus gelap (penanda mulut rapat),
# TANPA lekukan melengkung. Mengecil/hilang saat mulut kotak terbuka.
mouth_closed = box("MulutKotakTertutup", (0, -0.455, 2.36), (0.24, 0.05, 0.045),
                   MOUTH, bevel=0.008, parent=head)
# v5 mulut bicara KOTAK: kotak rongga gelap + lidah kotak kecil di dasarnya,
# diskalakan buka-tutup. Bevel sangat kecil agar sudutnya tetap terbaca kotak
# khas blocky Roblox, bukan oval. Awalnya nyaris tak terlihat (skala ~0).
mouth_open = box("MulutKotakTerbuka", (0, -0.455, 2.36), (0.32, 0.06, 0.32),
                 MOUTH, bevel=0.012, parent=head)
mouth_open.scale = (0.001, 0.001, 0.001)
tongue = box("LidahKotak", (0, -0.485, 2.25), (0.20, 0.045, 0.09),
             TONGUE, bevel=0.010, parent=head)
tongue.scale = (0.001, 0.001, 0.001)
# pipi v2: pink pekat, lebih besar, lebih menonjol dari muka
sphere("PipiKiri", (-0.37, -0.455, 2.45), 0.115, PINK,
       scale=(1, 0.28, 0.72), parent=head)
sphere("PipiKanan", (0.37, -0.455, 2.45), 0.115, PINK,
       scale=(1, 0.28, 0.72), parent=head)
# v6: topi cap DIHAPUS, diganti RAMBUT KERIBO HITAM (afro/keriting).
# Massa dasar ellipsoid hitam menutup celah, lalu ~110 bola kecil hitam
# mengelompok di permukaan atas/samping kepala = tekstur keriting afro.
# Tepi depan dijaga di atas mata (mata z=2.72), tidak menutupi wajah.
hair = empty("RambutKeriboPivot", (0, 0.03, 3.00), head)
sphere("RambutDasar", (0, 0.03, 3.02), 1.0, HAIR, scale=(0.52, 0.46, 0.35), parent=hair)
import random
random.seed(17)
HC = (0.0, 0.03, 3.00)          # pusat gumpalan rambut
HR = (0.55, 0.49, 0.39)         # jari-jari ellipsoid rambut
N_CURLS = 120
for i in range(N_CURLS):
    # sebaran fibonacci di belahan atas ellipsoid
    t = (i + 0.5) / N_CURLS
    cos_theta = 1.0 - t * 1.55          # theta: 0 (atas) s.d. ~117 derajat
    cos_theta = max(-0.45, cos_theta)
    sin_theta = math.sqrt(max(0.0, 1.0 - cos_theta * cos_theta))
    phi = i * 2.399963                  # sudut emas
    dx, dy, dz = sin_theta * math.cos(phi), sin_theta * math.sin(phi), cos_theta
    # depan wajah (-Y): batasi turunnya rambut agar di atas mata
    if dy < -0.35 and dz < 0.28:
        dz = 0.28 + random.uniform(0.0, 0.12)
        s = math.sqrt(max(0.0, 1.0 - dz * dz))
        n = math.hypot(dx, dy) or 1.0
        dx, dy = dx / n * s, dy / n * s
    jitter = random.uniform(0.92, 1.08)
    px = HC[0] + dx * HR[0] * jitter
    py = HC[1] + dy * HR[1] * jitter
    pz = HC[2] + dz * HR[2] * jitter
    r = random.uniform(0.13, 0.20)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(px, py, pz),
                                         segments=14, ring_count=8)
    curl = bpy.context.active_object
    curl.name = f"Keribo{i:03d}"
    curl.scale = (random.uniform(0.85, 1.15), random.uniform(0.85, 1.15),
                  random.uniform(0.85, 1.15))
    curl.data.materials.append(HAIR)
    bpy.ops.object.shade_smooth()
    parent_keep(curl, hair)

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
# v3 PADAT: squash-and-stretch dikurangi drastis (maks ~1,5%).
# Niqqi mengeluh badan v2 terlihat lentur/lembek seperti karet.
# Torso kotak tetap utuh & kokoh khas Roblox; hanya sisa sangat tipis
# agar pendaratan tidak terasa mati, tanpa badan berubah bentuk.
for f, s in [(1,(1,1,1)),(25,(1.012,1.012,0.985)),(42,(0.99,0.99,1.015)),
             (58,(1.015,1.015,0.98)),(68,(1,1,1)),(80,(1.012,1.012,0.985)),
             (97,(0.99,0.99,1.015)),(113,(1.015,1.015,0.98)),(123,(1,1,1)),
             (135,(1.008,1.008,0.99)),(150,(1,1,1))]:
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
# Kepala menoleh + miring ceria
for f, rz, ry in [(1,0,0),(30,-9,-18),(60,8,16),(90,-9,-16),(120,7,12),(150,0,0)]:
    key(head, f, rot_deg=(0, ry, rz))
# Torso ikut bergoyang
for f, rz in [(1,0),(37,4),(75,-4),(112,4),(150,0)]:
    key(torso, f, rot_deg=(0,0,rz))
# Kamera dolly halus mendekat lalu mundur sedikit
cam.keyframe_insert("location", frame=1)
cam.keyframe_insert("rotation_euler", frame=1)
cam.location = (0.55, -6.4, 2.15); look_at(cam, (0, 0, 1.66))
cam.keyframe_insert("location", frame=80)
cam.keyframe_insert("rotation_euler", frame=80)
cam.location = (0.0, -7.0, 2.30); look_at(cam, (0, 0, 1.62))
cam.keyframe_insert("location", frame=150)
cam.keyframe_insert("rotation_euler", frame=150)

# v4 MULUT BICARA (tanpa suara): openness 0 = senyum diam, 1 = terbuka lebar.
# Dua "kalimat" dengan jeda senyum di antaranya; bukaan bervariasi lebar/kecil
# dan tidak beraturan seperti ritme bicara, bukan metronom.
# Frame 1-14 senyum, 17-69 bicara, 73-84 jeda senyum, 88-128 bicara,
# 132-150 senyum penutup — supaya Niqqi bisa membandingkan diam vs bicara.
MOUTH_KEYS = [
    (1, 0.0), (14, 0.0),
    (17, 0.85), (21, 0.25), (25, 0.65), (29, 0.10), (33, 1.00),
    (37, 0.35), (41, 0.70), (45, 0.15), (49, 0.90), (53, 0.30),
    (57, 0.60), (61, 0.20), (65, 0.50), (69, 0.05), (73, 0.0),
    (84, 0.0),
    (88, 0.75), (92, 0.20), (96, 1.00), (100, 0.40), (104, 0.65),
    (108, 0.10), (112, 0.90), (116, 0.30), (120, 0.55), (124, 0.15),
    (128, 0.35), (132, 0.0), (150, 0.0),
]
for f, op in MOUTH_KEYS:
    if op <= 0.0:
        ms = (0.001, 0.001, 0.001)
        ts = (0.001, 0.001, 0.001)
        tongue_z = 2.36
    else:
        # v5 KOTAK: mulut dasar 0.32x0.32; terbuka penuh = kotak bujur sangkar,
        # bukaan kecil = persegi panjang pipih. Tinggi paling berubah.
        ms = (0.55 + 0.45 * op, 1.0, 0.12 + 0.88 * op)
        ts = (0.55 + 0.45 * op, 1.0, 0.30 + 0.70 * op)
        # lidah kotak menempel di dasar mulut mengikuti tinggi bukaan
        tongue_z = 2.36 - (0.32 * ms[2]) / 2.0 + (0.09 * ts[2]) / 2.0 + 0.008
    key(mouth_open, f, scale=ms)
    key(tongue, f, loc=(0, -0.485, tongue_z), scale=ts)
    # v6: mulut tertutup kotak pipih terlihat saat diam, hilang saat terbuka
    # (pengganti garis lekukan senyum yang dihapus)
    cs = max(0.001, 1.0 - 2.2 * op)
    key(mouth_closed, f, scale=(cs, 1.0, cs))

# easing halus semua fcurve
for ob in bpy.data.objects:
    if ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.handle_left_type = 'AUTO'; kp.handle_right_type = 'AUTO'

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, "karakter_roblox.blend"))
print("SCENE ROBLOX OK — objek:", len(bpy.data.objects))
