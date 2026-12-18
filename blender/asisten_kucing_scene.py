# ASET KARAKTER: Asisten Kucing gaya blocky Roblox — dibangun lewat kode Blender.
# Terpisah dari karakter utama; bisa dipakai ulang / digabung nanti sebagai
# asisten yang mengikuti karakter utama (lihat README.md di folder ini).
# Kucing oranye: badan+ kepala kotak, telinga segitiga, ekor 3 segmen
# bergoyang, kumis, kalung biru + bintang kuning (sekeluarga dgn logo
# karakter utama). Sampel: jalan santai kecil -> berhenti menoleh &
# mengangkat kaki depan -> lompat kecil -> jalan lagi sambil berbelok.
# Render: Eevee, 1080x1920, 30 fps, frame 1..210 (7 detik), tanpa suara.
import bpy, math, os
from mathutils import Vector

BASE = os.environ.get("ROBLOX_BASE", "/home/hatch/workspace/render-roblox-3d/aset-kucing")
os.makedirs(BASE, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 210
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.eevee.taa_render_samples = 16
scene.eevee.use_soft_shadows = True
scene.eevee.shadow_cube_size = '1024'
scene.eevee.use_gtao = False
scene.view_settings.view_transform = 'Standard'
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

ORANGE  = mat("KucingOranye", (0.98, 0.32, 0.02))
ORANGE_D= mat("KucingGaris",  (0.72, 0.16, 0.01))
CREAM   = mat("KucingKrim",   (1.0, 0.88, 0.70))
PINK    = mat("HidungPink",   (1.0, 0.20, 0.32), 0.5, emission=(1.0,0.2,0.3), strength=0.12)
BLACK   = mat("Hitam",        (0.01, 0.01, 0.015), 0.45)
WHITE   = mat("Putih",        (0.95, 0.95, 0.95))
BLUE    = mat("KalungBiru",   (0.0, 0.12, 0.95))
YELLOW  = mat("Bintang",      (1.0, 0.65, 0.0), 0.4, emission=(1.0,0.6,0.0), strength=0.35)
BASE_G  = mat("Baseplate",    (0.05, 0.62, 0.10), 0.8)
BASE_D  = mat("StudHijau",    (0.03, 0.50, 0.08), 0.8)
CLOUD   = mat("AwanPutih",    (1.0, 1.0, 1.0), 0.9)
GREEN_EYE = mat("MataHijau",  (0.0, 0.35, 0.08), 0.35)

def parent_keep(child, parent):
    bpy.context.view_layer.update()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()

def box(name, loc, dims, material, bevel=0.03, parent=None, rot=(0,0,0)):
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

def cyl(name, loc, radius, depth, material, vertices=24, rot=(0,0,0), parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth,
                                        location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    if parent: parent_keep(o, parent)
    return o

def sphere(name, loc, radius, material, scale=(1,1,1), parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc,
                                         segments=28, ring_count=14)
    o = bpy.context.active_object; o.name = name; o.scale = scale
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    if parent: parent_keep(o, parent)
    return o

def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = loc; o.empty_display_size = 0.12
    if parent: parent_keep(o, parent)
    return o

def tri_prism(name, center, w, h, thick, material, parent=None):
    """Prisma segitiga (telinga): alas di bawah, puncak di atas, tebal arah Y."""
    cx, cy, cz = center
    pts = [(cx - w/2, cz), (cx + w/2, cz), (cx, cz + h)]
    hy = thick / 2.0
    verts = [(x, cy - hy, z) for x, z in pts] + [(x, cy + hy, z) for x, z in pts]
    faces = [(2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.data.materials.append(material)
    if parent: parent_keep(o, parent)
    return o

def star(name, center, r_out, r_in, thickness, material, parent=None):
    cx, cy, cz = center; pts = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(90 + i * 36)
        pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    hy = thickness / 2.0
    verts = [(x, cy - hy, z) for x, z in pts] + [(x, cy + hy, z) for x, z in pts]
    faces = [tuple(range(9, -1, -1)), tuple(range(10, 20))]
    for i in range(10):
        j = (i + 1) % 10; faces.append((i, j, 10 + j, 10 + i))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.data.materials.append(material)
    if parent: parent_keep(o, parent)
    return o

# ---------- lingkungan (sekeluarga dgn scene karakter utama) ----------
box("TanahLuar", (0, 0, -0.38), (60.0, 60.0, 0.3), BASE_D, bevel=0.0)
box("Baseplate", (0, 0, -0.11), (11.0, 9.0, 0.22), BASE_G, bevel=0.02)
for ix in range(-4, 5):
    for iy in range(-3, 4):
        sx, sy = ix * 1.15, iy * 1.15
        if math.hypot(sx, sy - 0.2) < 2.6:
            continue
        cyl(f"Stud{ix}_{iy}", (sx, sy, 0.035), 0.30, 0.07, BASE_D, vertices=20)
TILE_A = mat("UbinJalurA", (0.92, 0.85, 0.62), 0.8)
TILE_B = mat("UbinJalurB", (0.95, 0.62, 0.08), 0.8)
# jalur ubin melengkung kecil tempat kucing berjalan
for i in range(13):
    t = i / 12.0
    tx = -2.4 + 4.8 * t
    ty = 1.5 - 2.6 * t + 0.55 * math.sin(t * math.pi)
    box(f"Ubin{i}", (tx, ty, 0.0), (0.85, 0.85, 0.05),
        TILE_A if i % 2 == 0 else TILE_B, bevel=0.03, rot=(0, 0, math.radians(-28)))
TRUNK = mat("Batang", (0.30, 0.13, 0.03), 0.85)
LEAF  = mat("Daun", (0.02, 0.42, 0.06), 0.85)
LEAF2 = mat("Daun2", (0.05, 0.55, 0.08), 0.85)
for i, (tx, ty, ts) in enumerate([(-9.5, -5.0, 1.9), (9.5, -6.0, 2.1),
                                  (-10.5, 6.0, 1.8), (10.5, 7.0, 2.0), (0.5, 11.5, 2.2)]):
    cyl(f"Batang{i}", (tx, ty, 0.55 * ts), 0.17 * ts, 1.1 * ts, TRUNK, vertices=12)
    box(f"Daun{i}a", (tx, ty, 1.55 * ts), (1.25*ts, 1.25*ts, 1.0*ts), LEAF,
        bevel=0.14, rot=(0, 0, math.radians(12 * i)))
    box(f"Daun{i}b", (tx + 0.3*ts, ty, 2.15 * ts), (0.85*ts, 0.85*ts, 0.75*ts),
        LEAF2, bevel=0.12, rot=(0, 0, math.radians(-18 * i)))
for i, (cx, cy, cz, s_) in enumerate([(-7.5, 6.5, 6.2, 1.1), (6.5, 7.5, 7.0, 1.3),
                                      (-8.5, -5.5, 6.6, 1.2), (8.0, -6.0, 7.4, 1.0)]):
    box(f"Awan{i}a", (cx, cy, cz), (1.9*s_, 0.5, 0.6*s_), CLOUD, bevel=0.14)
    box(f"Awan{i}b", (cx+0.5*s_, cy, cz+0.36*s_), (1.1*s_, 0.5, 0.6*s_), CLOUD, bevel=0.14)
# bola mainan kecil (properti asisten)
sphere("BolaMainan", (1.9, 1.7, 0.24), 0.24, mat("BolaMerah", (0.85, 0.05, 0.08)))
box("BlokBiru", (-2.0, -2.4, 0.30), (0.6, 0.6, 0.6), BLUE, bevel=0.05, rot=(0,0,math.radians(20)))

# ---------- KUCING (wajah menghadap -Y seperti karakter utama) ----------
root = empty("KucingRoot", (0, 0, 0))
body_p = empty("KucingBadanPivot", (0, 0, 0.62), root)

# badan kotak horizontal + perut krim + garis punggung
box("KucingBadan", (0, 0.08, 0.66), (0.78, 1.25, 0.72), ORANGE, bevel=0.09, parent=body_p)
box("KucingPerut", (0, 0.02, 0.38), (0.62, 1.05, 0.30), CREAM, bevel=0.08, parent=body_p)
for i, yy in enumerate([-0.28, 0.08, 0.44]):
    box(f"KucingGaris{i}", (0, yy, 1.015), (0.68, 0.15, 0.05), ORANGE_D, bevel=0.02, parent=body_p)

# 4 kaki kotak kecil dgn pivot di pangkal
legs = {}
for nm, lx, ly in [("DepanKiri", -0.26, -0.42), ("DepanKanan", 0.26, -0.42),
                   ("BelakangKiri", -0.26, 0.52), ("BelakangKanan", 0.26, 0.52)]:
    piv = empty(f"Kaki{nm}Pivot", (lx, ly, 0.48), root)
    box(f"Kaki{nm}", (lx, ly, 0.26), (0.24, 0.26, 0.46), ORANGE, bevel=0.045, parent=piv)
    box(f"Telapak{nm}", (lx, ly - 0.04, 0.06), (0.27, 0.36, 0.13), CREAM, bevel=0.035, parent=piv)
    legs[nm] = piv

# ekor 3 segmen berantai, melengkung ke atas — MENYATU UTUH (v2, perbaikan
# keluhan Niqqi "Ekornya putus"): tiap segmen DIPANJANGKAN sampai tumpang
# tindih jauh melewati pivot sambungan, plus bola sendi di tiap pivot
# (berpusat tepat di pivot, jadi tidak bergeser saat ekor bergoyang).
# Di v1 segmen pertama miring ke arah salah (rot X negatif: ujung belakang
# turun menjauhi segmen kedua) dan ujung-ujung segmen hanya bertemu di
# titik pivot, sehingga celah terbuka saat ekor menekuk.
sphere("EkorPangkal", (0, 0.66, 0.80), 0.17, ORANGE, parent=body_p)
tail1 = empty("Ekor1Pivot", (0, 0.68, 0.80), body_p)
# dari dalam badan (0, 0.62, 0.78) naik ke belakang sampai melewati
# Ekor2Pivot (0, 1.04, 1.12): rot X positif mengangkat ujung +Y ke atas
box("Ekor1", (0, 0.83, 0.95), (0.22, 0.64, 0.22), ORANGE, bevel=0.05, parent=tail1,
    rot=(math.radians(39), 0, 0))
tail2 = empty("Ekor2Pivot", (0, 1.04, 1.12), tail1)
sphere("EkorSendi2", (0, 1.04, 1.12), 0.15, ORANGE, parent=tail2)
# segmen tegak memanjang dari z=1.02 (di bawah pivot, menelan ujung
# Ekor1) sampai z=1.62 (melewati Ekor3Pivot di z=1.54)
box("Ekor2", (0, 1.06, 1.32), (0.20, 0.22, 0.60), ORANGE, bevel=0.05, parent=tail2)
box("EkorGaris", (0, 1.06, 1.40), (0.22, 0.24, 0.12), ORANGE_D, bevel=0.03, parent=tail2)
tail3 = empty("Ekor3Pivot", (0, 1.06, 1.54), tail2)
sphere("EkorSendi3", (0, 1.06, 1.54), 0.135, CREAM, parent=tail3)
# ujung krim memanjang turun sampai z~1.42 (menelan puncak Ekor2),
# miring sedikit ke depan di puncaknya; bukan kubus terpisah lagi
box("EkorUjung", (0, 1.01, 1.66), (0.20, 0.22, 0.52), CREAM, bevel=0.06, parent=tail3,
    rot=(math.radians(14), 0, 0))

# kepala kotak besar + telinga segitiga + wajah
head = empty("KucingLeherPivot", (0, -0.62, 0.78), body_p)
box("KucingKepala", (0, -0.78, 1.02), (0.92, 0.78, 0.80), ORANGE, bevel=0.10, parent=head)
for sx, nm in [(-0.30, "Kiri"), (0.30, "Kanan")]:
    tri_prism(f"Telinga{nm}", (sx, -0.72, 1.36), 0.36, 0.40, 0.16, ORANGE, parent=head)
    tri_prism(f"TelingaDalam{nm}", (sx, -0.80, 1.40), 0.20, 0.24, 0.05, PINK, parent=head)
# garis dahi
for i, xx in enumerate([-0.18, 0.0, 0.18]):
    box(f"GarisDahi{i}", (xx, -1.13, 1.34), (0.09, 0.10, 0.22), ORANGE_D, bevel=0.02, parent=head)
# moncong krim, hidung pink segitiga kecil, mulut kotak kecil
box("Moncong", (0, -1.16, 0.88), (0.52, 0.16, 0.36), CREAM, bevel=0.06, parent=head)
tri_prism("Hidung", (0, -1.26, 0.94), 0.18, 0.13, 0.06, PINK, parent=head)
box("MulutKucing", (0, -1.25, 0.80), (0.16, 0.04, 0.045), BLACK, bevel=0.008, parent=head)
# mata besar hijau + kilau
for sx, nm in [(-0.23, "Kiri"), (0.23, "Kanan")]:
    sphere(f"Mata{nm}", (sx, -1.16, 1.12), 0.105, GREEN_EYE, scale=(1, 0.35, 1.35), parent=head)
    sphere(f"Pupil{nm}", (sx, -1.19, 1.12), 0.055, BLACK, scale=(0.55, 0.3, 1.5), parent=head)
    sphere(f"Kilau{nm}", (sx + 0.035, -1.205, 1.19), 0.030, WHITE, scale=(1, 0.3, 1), parent=head)
    sphere(f"Pipi{nm}", (sx * 1.65, -1.15, 0.92), 0.10, PINK, scale=(1, 0.28, 0.7), parent=head)
# kumis: silinder tipis miring keluar
for side in (-1, 1):
    for i, dz in enumerate([0.06, 0.0, -0.06]):
        cyl(f"Kumis{side}_{i}", (side * 0.48, -1.22, 0.90 + dz), 0.012, 0.42, WHITE,
            vertices=8, rot=(math.radians(90), 0, math.radians(side * (78 - i * 9))), parent=head)
# kalung biru + bintang kuning (identitas asisten, sekeluarga logo utama)
cyl("Kalung", (0, -0.58, 0.72), 0.32, 0.11, BLUE, vertices=28,
    rot=(math.radians(72), 0, 0), parent=body_p)
star("BintangKalung", (0, -0.86, 0.56), 0.12, 0.055, 0.045, YELLOW, parent=body_p)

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
area("FillBelakang", (3.5, 6.5, 5.0), (math.radians(55), 0, math.radians(150)), 480, 4.0)
sun_d = bpy.data.lights.new("Sun", 'SUN'); sun_d.energy = 1.35; sun_d.angle = 0.35
sun = bpy.data.objects.new("Sun", sun_d); bpy.context.collection.objects.link(sun)
sun.rotation_euler = (math.radians(48), 0, math.radians(-30))
world = bpy.data.worlds.new("World"); world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.22, 0.55, 1.0, 1.0)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.5
scene.world = world

bpy.ops.object.camera_add(location=(0.0, -6.0, 2.0))
cam = bpy.context.active_object; cam.name = "Kamera"; scene.camera = cam
cam.data.lens = 40
def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

# ---------- animasi sampel kucing sendirian (210 frame / 7 detik) ----------
def key(obj, frame, loc=None, rot_deg=None, scale=None):
    if loc is not None:
        obj.location = loc; obj.keyframe_insert("location", frame=frame)
    if rot_deg is not None:
        obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        obj.keyframe_insert("rotation_euler", frame=frame)
    if scale is not None:
        obj.scale = scale; obj.keyframe_insert("scale", frame=frame)

def smoothstep(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def seg(f, a, b):
    return smoothstep((f - a) / (b - a))

FRAMES = 210
for f in range(1, FRAMES + 1):
    # posisi: jalan (1-85) -> berhenti (85-130) -> lompat (130-158) -> jalan berbelok (158-210)
    if f <= 85:
        u = seg(f, 1, 85); px = -2.1 + 2.0 * u; py = 1.35 - 1.15 * u; yaw = 60  # wajah -Y diputar menghadap arah jalan
        walk_amp = math.sin(math.pi * min(1.0, f / 85.0)) ** 0.5
        hop = 0.0
    elif f <= 130:
        px, py, yaw = -0.1, 0.2, 60 - 38 * seg(f, 88, 108)  # berputar menghadap kamera
        walk_amp = 0.0; hop = 0.0
    elif f <= 158:
        t = (f - 130) / 28.0
        px = -0.1 + 0.55 * t; py = 0.2 - 0.35 * t; yaw = 22 + 18 * t
        walk_amp = 0.0; hop = 0.55 * math.sin(t * math.pi)
    else:
        u = seg(f, 158, 210); px = 0.45 + 1.75 * u; py = -0.15 - 0.85 * u
        yaw = 40 + 24 * seg(f, 158, 185); walk_amp = math.sin(math.pi * min(1.0, (f - 158) / 52.0)) ** 0.5
        hop = 0.0
    phase = f / 30.0 * 2 * math.pi * 1.15  # tempo langkah kecil santai
    bob = 0.02 * walk_amp * (0.5 - 0.5 * math.cos(2 * phase))
    key(root, f, loc=(px, py, bob + hop), rot_deg=(0, 0, yaw))
    # badan: goyang jalan / condong saat lompat
    pitch = 3.0 * walk_amp * math.sin(phase) - (14 * math.sin((f - 130) / 28.0 * math.pi) if 130 < f <= 158 else 0)
    key(body_p, f, rot_deg=(pitch, 2.0 * walk_amp * math.sin(phase), 0))
    # kaki: pasangan diagonal bergantian; kaki depan kanan terangkat saat berhenti
    raise_paw = seg(f, 95, 108) * (1 - seg(f, 120, 130))
    for nm, off in [("DepanKiri", 0), ("BelakangKanan", 0),
                    ("DepanKanan", math.pi), ("BelakangKiri", math.pi)]:
        swing = 26 * walk_amp * math.sin(phase + off)
        if nm == "DepanKanan":
            swing += -62 * raise_paw + 10 * raise_paw * math.sin(f * 0.55)  # melambai kecil
        if 130 < f <= 158:
            swing = -30 if "Depan" in nm else 34  # kaki menekuk saat lompat
        key(legs[nm], f, rot_deg=(swing, 0, 0))
    # kepala: menoleh + miring penasaran saat berhenti
    tilt = 13 * seg(f, 92, 106) * (1 - seg(f, 118, 130))
    key(head, f, rot_deg=(-3 + 2.5 * walk_amp * math.sin(2 * phase), tilt,
                          8 * math.sin(f / FRAMES * 2 * math.pi * 1.2)))
    # ekor bergoyang selalu, lebih semangat saat berhenti/lompat.
    # Amplitudo dikurangi dari v1 (16+14) supaya tekukan antar segmen
    # tidak membuka celah di sambungan; goyangannya tetap jelas terlihat.
    wag = 11 + 8 * raise_paw
    key(tail1, f, rot_deg=(0, 0, wag * math.sin(f * 0.28)))
    key(tail2, f, rot_deg=(0, 0, wag * 0.7 * math.sin(f * 0.28 - 0.7)))
    key(tail3, f, rot_deg=(0, 0, wag * 0.55 * math.sin(f * 0.28 - 1.4)))
    # kamera: tracking depan-samping -> arc ke depan saat berhenti -> arc samping
    if f <= 85:
        beta, dist, h = -32, 5.3, 1.85
    elif f <= 130:
        t = seg(f, 85, 112); beta, dist, h = -32 + 30 * t, 5.3 - 0.5 * t, 1.85 - 0.2 * t
    elif f <= 158:
        beta, dist, h = -2, 4.8, 1.65
    else:
        t = seg(f, 158, 210); beta, dist, h = -2 + 42 * t, 4.8 + 0.7 * t, 1.65 + 0.6 * t
    heading = math.radians(yaw - 90)  # wajah model -Y
    alpha = heading + math.radians(beta) + math.radians(90)
    # beta 0 = kamera tepat di depan wajah kucing
    fx, fy = math.sin(math.radians(yaw)), -math.cos(math.radians(yaw))
    # vektor depan (fx,fy); putar sebesar beta untuk posisi kamera
    cb, sb = math.cos(math.radians(beta)), math.sin(math.radians(beta))
    cx = px + dist * (fx * cb - fy * sb)
    cy = py + dist * (fx * sb + fy * cb)
    cam.location = (cx, cy, h)
    look_at(cam, (px, py, 0.78))
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)

for ob in bpy.data.objects:
    if ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, "asisten_kucing.blend"))
print("SCENE KUCING OK — objek:", len(bpy.data.objects))
