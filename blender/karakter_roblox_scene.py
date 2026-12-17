# Karakter BARU gaya Roblox (blocky) — dibangun lewat kode Blender Python.
# v9: JALAN LEBIH PELAN LAGI dari v8 (14 detik/420 frame, ayunan kaki 24->17, lengan 18->12, bobbing lebih lembut, kamera ikut pelan).
# v8: JALAN SANTAI — durasi diperpanjang 8 -> 11 detik (330 frame) untuk jalur
# yang sama, langkah lebih pendek/pelan, ayunan kaki-lengan lebih kecil,
# bobbing lembut, badan hampir tegak. Ayunan kamera terakhir diperlambat
# (arc kembali ke depan disebar ~85 frame, bukan ~32 frame seperti v7).
# v7: karakter BERJALAN melintasi baseplate, berbelok 2x, kamera MENGIKUTI
# dan berganti sudut setiap belokan (depan-samping -> samping -> belakang-
# samping -> depan lagi). Durasi 8 detik (240 frame).
# v6: garis lekukan senyum hitam DIHAPUS (mulut tertutup = kotak pipih lurus,
# tanpa lekukan), topi cap merah DIHAPUS diganti rambut keribo/afro hitam
# dari gumpalan bola-bola kecil. Mulut bicara tetap KOTAK seperti v5, tanpa suara.
# Render: Eevee, 1080x1920, 30 fps, frame 1..420.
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
scene.frame_end = 420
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


# ---------- jalur jalan v7 (Catmull-Rom lewat titik-titik belok) ----------
PATH_PTS = [(-3.6, 3.4), (-3.6, 1.2), (-2.9, -0.9), (-0.4, -1.7),
            (2.0, -1.7), (3.5, -0.6), (3.5, 1.6), (2.9, 3.6)]
def _catmull(p0, p1, p2, p3, t):
    return tuple(0.5 * ((2 * p1[i]) + (-p0[i] + p2[i]) * t
                        + (2 * p0[i] - 5 * p1[i] + 4 * p2[i] - p3[i]) * t * t
                        + (-p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i]) * t ** 3)
                 for i in range(2))
_ext = [PATH_PTS[0]] + PATH_PTS + [PATH_PTS[-1]]
_dense = []
for _i in range(len(PATH_PTS) - 1):
    for _j in range(80):
        _dense.append(_catmull(_ext[_i], _ext[_i+1], _ext[_i+2], _ext[_i+3], _j / 80))
_dense.append(PATH_PTS[-1])
_cum = [0.0]
for _a, _b in zip(_dense, _dense[1:]):
    _cum.append(_cum[-1] + math.hypot(_b[0] - _a[0], _b[1] - _a[1]))
PATH_LEN = _cum[-1]
def path_at(u):
    """Posisi + arah hadap (heading rad) pada kemajuan u=0..1, kecepatan tetap."""
    d = max(0.0, min(1.0, u)) * PATH_LEN
    lo, hi = 0, len(_cum) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if _cum[mid] < d: lo = mid + 1
        else: hi = mid
    k = max(1, lo)
    seg = _cum[k] - _cum[k-1] or 1.0
    t = (d - _cum[k-1]) / seg
    x = _dense[k-1][0] + (_dense[k][0] - _dense[k-1][0]) * t
    y = _dense[k-1][1] + (_dense[k][1] - _dense[k-1][1]) * t
    a = _dense[max(0, k-4)]; b = _dense[min(len(_dense)-1, k+3)]
    return (x, y), math.atan2(b[1] - a[1], b[0] - a[0])

# ---------- lingkungan: baseplate besar + jalur jalan + pohon blok ----------
box("TanahLuar", (0, 0.9, -0.38), (60.0, 60.0, 0.3), BASE_D, bevel=0.0)
box("Baseplate", (0, 0.9, -0.11), (12.5, 10.5, 0.22), BASE_G, bevel=0.02)
_path_samples = [path_at(i / 120)[0] for i in range(121)]
for ix in range(-5, 6):
    for iy in range(-4, 6):
        sx, sy = ix * 1.15, 0.9 + iy * 1.15
        if any(math.hypot(sx - px, sy - py) < 1.0 for px, py in _path_samples):
            continue  # jalur jalan bersih dari stud
        cyl(f"Stud{ix}_{iy}", (sx, sy, 0.035), 0.30, 0.07, BASE_D, vertices=20)
# ubin jalur jalan mengikuti belokan (penanda visual rute)
TILE_A = mat("UbinJalurA", (0.92, 0.85, 0.62), 0.8)
TILE_B = mat("UbinJalurB", (0.95, 0.62, 0.08), 0.8)
_ntile = int(PATH_LEN / 0.78)
for i in range(_ntile + 1):
    (tx, ty), th = path_at(i / _ntile)
    box(f"Ubin{i}", (tx, ty, 0.0), (0.98, 0.98, 0.05),
        TILE_A if i % 2 == 0 else TILE_B, bevel=0.03, rot=(0, 0, th))
# pohon blok ala Roblox di sekeliling (paralaks saat kamera bergerak)
TRUNK = mat("Batang", (0.30, 0.13, 0.03), 0.85)
LEAF  = mat("Daun", (0.02, 0.42, 0.06), 0.85)
LEAF2 = mat("Daun2", (0.05, 0.55, 0.08), 0.85)
# pohon jauh di latar (radius >9) agar tidak pernah menutupi kamera yang mengorbit
for i, (tx, ty, ts) in enumerate([(-9.5, -5.0, 1.9), (9.5, -6.0, 2.1),
                                  (-10.5, 6.0, 1.8), (10.5, 7.0, 2.0),
                                  (0.5, 11.5, 2.2), (-11.5, 0.5, 1.7),
                                  (11.5, 1.0, 1.8), (-4.0, -10.5, 1.9)]):
    cyl(f"Batang{i}", (tx, ty, 0.55 * ts), 0.17 * ts, 1.1 * ts, TRUNK, vertices=12)
    box(f"Daun{i}a", (tx, ty, 1.55 * ts), (1.25*ts, 1.25*ts, 1.0*ts), LEAF,
        bevel=0.14, rot=(0, 0, math.radians(12 * i)))
    box(f"Daun{i}b", (tx + 0.3*ts, ty, 2.15 * ts), (0.85*ts, 0.85*ts, 0.75*ts),
        LEAF2, bevel=0.12, rot=(0, 0, math.radians(-18 * i)))
# blok dekorasi warna-warni jauh dari jalur
box("BlokOranye", (-1.6, 3.9, 0.35), (0.7, 0.7, 0.7), ORANGE, bevel=0.05, rot=(0,0,math.radians(18)))
box("BlokMerah", (1.4, 0.4, 0.30), (0.6, 0.6, 0.6), RED, bevel=0.05, rot=(0,0,math.radians(-14)))
sphere("BolaBintang", (1.4, 0.4, 0.85), 0.26, YELLOW)
box("BlokBiru", (-1.2, -3.6, 0.30), (0.6, 0.6, 0.6), BLUE, bevel=0.05, rot=(0,0,math.radians(25)))
# awan kotak mengelilingi langit (terlihat dari sudut kamera mana pun)
for i, (cx, cy, cz, s_) in enumerate([(-7.5, 6.5, 6.2, 1.1), (6.5, 7.5, 7.0, 1.3),
                                      (0.5, 9.0, 7.8, 0.9), (-8.5, -5.5, 6.6, 1.2),
                                      (8.0, -6.0, 7.4, 1.0), (1.0, -9.0, 6.4, 1.25)]):
    box(f"Awan{i}a", (cx, cy, cz), (1.9*s_, 0.5, 0.6*s_), CLOUD, bevel=0.14)
    box(f"Awan{i}b", (cx+0.5*s_, cy, cz+0.36*s_), (1.1*s_, 0.5, 0.6*s_), CLOUD, bevel=0.14)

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
# cahaya pengisi dari sisi berlawanan: kamera mengorbit, wajah tidak boleh gelap
area("FillBelakang", (3.5, 6.5, 5.0), (math.radians(55), 0, math.radians(150)), 480, 4.0)
area("FillSamping", (7.0, -1.0, 4.0), (math.radians(65), 0, math.radians(95)), 320, 3.0)
sun_d = bpy.data.lights.new("Sun", 'SUN'); sun_d.energy = 1.35; sun_d.angle = 0.35
sun = bpy.data.objects.new("Sun", sun_d); bpy.context.collection.objects.link(sun)
sun.rotation_euler = (math.radians(48), 0, math.radians(-30))
world = bpy.data.worlds.new("World"); world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.22, 0.55, 1.0, 1.0)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.5
scene.world = world

# ---------- kamera ----------
bpy.ops.object.camera_add(location=(0.0, -7.6, 2.35))
cam = bpy.context.active_object; cam.name = "Kamera"; scene.camera = cam
cam.data.lens = 38
def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
look_at(cam, (0, 0, 1.62))

# ---------- animasi v8: JALAN SANTAI + kamera mengikuti belokan ----------
def key(obj, frame, loc=None, rot_deg=None, scale=None):
    if loc is not None:
        obj.location = loc; obj.keyframe_insert("location", frame=frame)
    if rot_deg is not None:
        obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        obj.keyframe_insert("rotation_euler", frame=frame)
    if scale is not None:
        obj.scale = scale; obj.keyframe_insert("scale", frame=frame)

FRAMES = 420
def smoothstep(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def interp_keys(keys, f):
    """Interpolasi smoothstep antar key (frame, nilai...) -> tuple nilai."""
    if f <= keys[0][0]: return keys[0][1:]
    if f >= keys[-1][0]: return keys[-1][1:]
    for (f0, *v0), (f1, *v1) in zip(keys, keys[1:]):
        if f0 <= f <= f1:
            t = smoothstep((f - f0) / (f1 - f0))
            return tuple(a + (b - a) * t for a, b in zip(v0, v1))

# Kamera mengikuti: beta = sudut kamera relatif arah jalan karakter.
# beta ~0 = kamera di depan (wajah terlihat), 90 = samping, 180 = belakang.
# Setiap belokan, beta/jarak/tinggi berubah ke sudut BARU yang berbeda
# (tidak ada gerakan kamera yang berulang sama persis):
# Nama gerakan kamera per bagian (v8, semua sambil mengikuti karakter):
#   f1-55    TRACKING SHOT depan-samping rendah (beta -35)
#   f55-135  ARC/ORBIT SHOT ke samping + CRANE UP (naik) + DOLLY IN (mendekat)
#   f135-185 TRACKING SHOT samping tinggi (beta 45)
#   f185-245 ARC/ORBIT SHOT ke belakang-samping + DOLLY OUT + CRANE DOWN
#   f245-330 ARC/ORBIT SHOT lambat kembali ke depan-samping + DOLLY IN
#            + CRANE DOWN ke rendah. Ayunan terakhir ini di v7 hanya ~32 frame
#            (terasa berputar menyusul); di v8 disebar 85 frame dan sudut
#            akhirnya dikurangi (beta 28, bukan 15) agar santai.
CAM_KEYS = [(1, -35, 6.3, 2.1), (70, -35, 6.1, 2.3), (172, 45, 5.5, 3.3),
            (235, 45, 5.7, 3.1), (312, 118, 6.9, 2.7), (420, 28, 5.8, 1.9)]

# Mulut kotak bicara sesekali saat berjalan (tanpa suara), dua jendela bicara
def mouth_open_amount(f):
    for a, b in [(46, 160), (262, 374)]:
        if a <= f <= b:
            env = smoothstep((f - a) / 6) * smoothstep((b - f) / 6)
            v = abs(math.sin(f * 0.52) + 0.45 * math.sin(f * 1.27 + 1.3)) / 1.45
            return env * (0.12 + 0.85 * v)
    return 0.0

for f in range(1, FRAMES + 1):
    u = (f - 1) / (FRAMES - 1)
    (px, py), heading = path_at(u)
    dist_travelled = u * PATH_LEN
    phase = dist_travelled / 1.38  # v9 langkah lebih pendek * 2 * math.pi  # v8: langkah lebih pendek, 1 siklus = 2 langkah
    # root: posisi di jalur, yaw menghadap arah jalan (wajah model = -Y),
    # bobbing kecil 2x per siklus. Badan PADAT: tanpa squash sama sekali.
    yaw = math.degrees(math.atan2(math.cos(heading), -math.sin(heading)))
    bob = 0.015 + 0.016 * (0.5 - 0.5 * math.cos(2 * phase))  # v8: bobbing lembut
    key(root, f, loc=(px, py, bob), rot_deg=(0, 0, yaw))
    # kaki melangkah bergantian; lutut menekuk saat kaki mengayun ke depan
    sL, sR = math.sin(phase), math.sin(phase + math.pi)
    key(legL, f, rot_deg=(17 * sL, 0, 0))  # v9: ayunan kaki makin kecil
    key(legR, f, rot_deg=(17 * sR, 0, 0))
    key(kneeL, f, rot_deg=(4 + 15 * max(0.0, -math.cos(phase)), 0, 0))
    key(kneeR, f, rot_deg=(4 + 15 * max(0.0, math.cos(phase)), 0, 0))
    # lengan berayun BERLAWANAN arah kaki sisi yang sama, siku sedikit menekuk
    key(armL, f, rot_deg=(12 * sR, 9, 0))  # v9: ayunan lengan makin rileks
    key(armR, f, rot_deg=(12 * sL, -9, 0))
    key(elbowL, f, rot_deg=(-10 - 6 * max(0.0, sR), 0, 0))
    key(elbowR, f, rot_deg=(-10 - 6 * max(0.0, sL), 0, 0))
    # torso: condong ke depan sedikit, bergoyang + berputar mengikuti langkah
    key(torso, f, rot_deg=(1.8, 1.8 * math.sin(phase), 2.5 * math.sin(phase)))  # v8: hampir tegak
    # kepala: stabil menatap arah jalan, goyangan kecil + sesekali menoleh
    key(head, f, rot_deg=(-1.5, 1.5 * math.sin(2 * phase),
                          9 * math.sin(f / FRAMES * 2 * math.pi * 1.5)))
    # mulut kotak
    op = mouth_open_amount(f)
    if op <= 0.01:
        ms = ts = (0.001, 0.001, 0.001); tongue_z = 2.36
    else:
        ms = (0.55 + 0.45 * op, 1.0, 0.12 + 0.88 * op)
        ts = (0.55 + 0.45 * op, 1.0, 0.30 + 0.70 * op)
        tongue_z = 2.36 - (0.32 * ms[2]) / 2.0 + (0.09 * ts[2]) / 2.0 + 0.008
    key(mouth_open, f, scale=ms)
    key(tongue, f, loc=(0, -0.485, tongue_z), scale=ts)
    cs = max(0.001, 1.0 - 2.2 * op)
    key(mouth_closed, f, scale=(cs, 1.0, cs))
    # kamera mengikuti karakter; sudutnya berubah setiap belokan
    beta, cam_dist, cam_h = interp_keys(CAM_KEYS, f)
    alpha = heading + math.radians(beta)
    cam.location = (px + cam_dist * math.cos(alpha),
                    py + cam_dist * math.sin(alpha), cam_h)
    look_at(cam, (px, py, 1.58))
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)

# keyframe per frame -> interpolasi linear agar jalur persis seperti dihitung
for ob in bpy.data.objects:
    if ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, "karakter_roblox.blend"))
print("SCENE ROBLOX OK — objek:", len(bpy.data.objects))
