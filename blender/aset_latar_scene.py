# ASET LATAR + KARAKTER TAMBAHAN gaya blocky Roblox (kode Blender).
# Diminta Niqqi: latar pagi/siang/sore/malam, awan, matahari, bulan,
# bintang, rumput, pohon, karakter wanita, hantu, rumah.
# Terpisah dari karakter utama + asisten kucing; aset siap dipakai ulang
# (lihat README.md). Timeline contoh:
#   frame 1 pagi | 2 siang | 3 sore | 4 malam | 5 rumah+rumput+pohon
#   frame 6 karakter wanita | 7 hantu | 10..159 video sampel 5 detik
#   (wanita jalan santai, hantu melayang mengikuti; tanpa suara)
# Render Eevee 1080x1920. Wajah karakter menghadap -Y (sama dgn aset lain).
import bpy, math, os, random
from mathutils import Vector

BASE = os.environ.get("ROBLOX_BASE", "/home/hatch/workspace/render-roblox-3d/aset-latar")
os.makedirs(BASE, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 159
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.eevee.taa_render_samples = 16
scene.eevee.use_soft_shadows = True
scene.eevee.shadow_cube_size = '1024'
scene.eevee.use_gtao = False
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'

def mat(name, color, roughness=0.6, emission=None, strength=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = roughness
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1.0)
        b.inputs["Emission Strength"].default_value = strength
    return m

# --- palet sekeluarga aset Roblox yang sudah ada (warna pekat) ---
GRASS   = mat("Rumput",       (0.04, 0.58, 0.09), 0.85)
GRASS_D = mat("RumputGelap",  (0.02, 0.42, 0.06), 0.85)
GRASS_L = mat("RumputTerang", (0.10, 0.72, 0.12), 0.85)
TRUNK   = mat("BatangPohon",  (0.30, 0.13, 0.03), 0.85)
LEAF    = mat("DaunPohon",    (0.02, 0.45, 0.07), 0.85)
LEAF2   = mat("DaunPohon2",   (0.06, 0.60, 0.10), 0.85)
CLOUD   = mat("Awan",         (1.0, 1.0, 1.0), 0.95)
SUN_M   = mat("Matahari",     (1.0, 0.72, 0.0), 0.4, emission=(1.0, 0.62, 0.0), strength=1.6)
MOON_M  = mat("Bulan",        (0.98, 0.94, 0.78), 0.5, emission=(0.95, 0.90, 0.70), strength=0.55)
MOON_SH = mat("BulanBayang",  (0.015, 0.03, 0.10), 1.0, emission=(0.008, 0.02, 0.07), strength=1.0)
STAR_M  = mat("Bintang",      (1.0, 0.85, 0.25), 0.4, emission=(1.0, 0.80, 0.20), strength=1.4)
WALL    = mat("DindingRumah", (1.0, 0.82, 0.50), 0.8)
ROOF    = mat("AtapRumah",    (0.78, 0.10, 0.06), 0.7)
WOOD    = mat("KayuPintu",    (0.42, 0.20, 0.06), 0.8)
WHITE   = mat("Putih",        (0.96, 0.96, 0.96), 0.6)
WIN_DAY = mat("JendelaSiang", (0.25, 0.65, 1.0), 0.25)
WIN_NIGHT = mat("JendelaMalam", (1.0, 0.72, 0.15), 0.4, emission=(1.0, 0.65, 0.10), strength=1.2)
STONE   = mat("BatuJalan",    (0.82, 0.78, 0.68), 0.9)
SKIN    = mat("KulitWanita",  (1.0, 0.68, 0.22), 0.55)   # kuning khas Roblox
HAIR    = mat("RambutWanita", (0.30, 0.12, 0.03), 0.7)
DRESS   = mat("GaunPink",     (0.96, 0.22, 0.42), 0.6)
DRESS_D = mat("GaunPinkGelap",(0.72, 0.08, 0.34), 0.6)
BLACK   = mat("Hitam",        (0.01, 0.01, 0.015), 0.45)
LIPS    = mat("BibirPink",    (0.92, 0.15, 0.35), 0.5)
CHEEK   = mat("PipiPink",     (1.0, 0.45, 0.55), 0.6)
GHOST_M = mat("HantuPutih",   (0.94, 0.96, 1.0), 0.5, emission=(0.75, 0.85, 1.0), strength=0.18)
SHOE    = mat("SepatuMerah",  (0.80, 0.05, 0.10), 0.55)
FLOWER  = [mat("BungaPink", (1.0, 0.30, 0.55), 0.6),
           mat("BungaKuning", (1.0, 0.80, 0.05), 0.6),
           mat("BungaUngu", (0.55, 0.25, 0.95), 0.6)]

CURRENT = []   # objek yang sedang dibangun (untuk pengelompokan visibilitas)
def _reg(o):
    CURRENT.append(o); return o

def parent_keep(child, parent):
    bpy.context.view_layer.update()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()

def box(name, loc, dims, material, bevel=0.035, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        mod = o.modifiers.new("Bevel", 'BEVEL')
        mod.width = bevel; mod.segments = 3; mod.limit_method = 'ANGLE'
    o.data.materials.append(material)
    if parent: parent_keep(o, parent)
    return _reg(o)

def cyl(name, loc, radius, depth, material, vertices=24, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth,
                                        location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    if parent: parent_keep(o, parent)
    return _reg(o)

def sphere(name, loc, radius, material, scale=(1, 1, 1), parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc,
                                         segments=28, ring_count=14)
    o = bpy.context.active_object; o.name = name; o.scale = scale
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    if parent: parent_keep(o, parent)
    return _reg(o)

def cone(name, loc, r1, r2, depth, material, vertices=14, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=r1, radius2=r2,
                                    depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    if parent: parent_keep(o, parent)
    return _reg(o)

def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = loc; o.empty_display_size = 0.12
    if parent: parent_keep(o, parent)
    return _reg(o)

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
    return _reg(o)

def frustum(name, center, w_bot, w_top, depth_bot, depth_top, h, material, parent=None):
    """Kotak meruncing (rok gaun): alas lebar, atas sempit."""
    cx, cy, cz = center
    wb, wt, db, dt = w_bot/2, w_top/2, depth_bot/2, depth_top/2
    verts = [(cx-wb, cy-db, cz), (cx+wb, cy-db, cz), (cx+wb, cy+db, cz), (cx-wb, cy+db, cz),
             (cx-wt, cy-dt, cz+h), (cx+wt, cy-dt, cz+h), (cx+wt, cy+dt, cz+h), (cx-wt, cy+dt, cz+h)]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.data.materials.append(material)
    if parent: parent_keep(o, parent)
    return _reg(o)

def roof_prism(name, center, w, d, h, material, parent=None):
    """Atap pelana: bubungan memanjang arah X, alas di z=center."""
    cx, cy, cz = center; hw, hd = w/2, d/2
    verts = [(cx-hw, cy-hd, cz), (cx+hw, cy-hd, cz), (cx+hw, cy+hd, cz), (cx-hw, cy+hd, cz),
             (cx-hw, cy, cz+h), (cx+hw, cy, cz+h)]
    faces = [(0, 1, 5, 4), (3, 5, 2), (3, 4, 5), (2, 5, 1), (0, 4, 3), (0, 3, 2, 1)]
    # perbaiki wajah ujung segitiga kiri/kanan:
    faces = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.data.materials.append(material)
    if parent: parent_keep(o, parent)
    return _reg(o)

# ================= PEMBANGUN ASET (bisa dipakai ulang) =================
def build_awan(name, loc, s=1.0, parent=None):
    x, y, z = loc
    sphere(name+"a", (x, y, z), 0.62*s, CLOUD, scale=(1.7, 0.55, 0.72), parent=parent)
    sphere(name+"b", (x+0.55*s, y, z+0.34*s), 0.52*s, CLOUD, scale=(1.25, 0.55, 0.80), parent=parent)
    sphere(name+"c", (x-0.68*s, y, z+0.26*s), 0.46*s, CLOUD, scale=(1.2, 0.55, 0.78), parent=parent)

def build_matahari(loc=(3.6, 8.5, 6.4), r=0.85):
    root = empty("MatahariRoot", loc)
    sphere("MatahariBola", loc, r, SUN_M, parent=root)
    for i in range(8):
        a = math.radians(i * 45)
        rx, rz = loc[0] + (r+0.42)*math.cos(a), loc[2] + (r+0.42)*math.sin(a)
        box(f"Sinar{i}", (rx, loc[1], rz), (0.62, 0.16, 0.20), SUN_M,
            bevel=0.06, parent=root, rot=(0, -a, 0))
    return root

def build_bulan(loc=(3.7, 8.5, 6.2), r=0.78):
    root = empty("BulanRoot", loc)
    sphere("BulanBola", loc, r, MOON_M, parent=root)
    # bola bayang sewarna langit malam -> bentuk sabit
    sphere("BulanBayangBola", (loc[0]-0.42, loc[1]-0.18, loc[2]+0.16), r*0.88, MOON_SH, parent=root)
    return root

def build_bintang(n=42, seed=7):
    rnd = random.Random(seed)
    for i in range(n):
        x = rnd.uniform(-7.5, 7.5); z = rnd.uniform(3.6, 8.6)
        if math.hypot(x-3.7, z-6.2) < 1.5:   # jangan menimpa bulan
            x -= 2.5
        star(f"Bintang{i}", (x, 9.0, z), rnd.uniform(0.10, 0.20), 0.05, 0.05, STAR_M)

def build_pohon(name, loc, s=1.0):
    x, y, z = loc
    cyl(name+"Batang", (x, y, z+0.75*s), 0.20*s, 1.5*s, TRUNK, vertices=12)
    box(name+"DaunA", (x, y, z+2.05*s), (1.55*s, 1.55*s, 1.25*s), LEAF, bevel=0.22*s,
        rot=(0, 0, math.radians(10)))
    box(name+"DaunB", (x+0.35*s, y, z+2.85*s), (1.05*s, 1.05*s, 0.95*s), LEAF2, bevel=0.20*s,
        rot=(0, 0, math.radians(-14)))
    for i, (ax, az) in enumerate([(-0.55, 1.85), (0.60, 2.25), (-0.15, 2.55)]):
        sphere(f"{name}Apel{i}", (x+ax*s, y-0.72*s, z+az*s), 0.13*s, SHOE)

def build_rumput(n=110, seed=11):
    rnd = random.Random(seed)
    for i in range(n):
        x = rnd.uniform(-7.6, 7.6); y = rnd.uniform(-4.6, 5.6)
        if abs(x) < 0.75 and y < 2.2:      # jalur batu ke rumah
            continue
        if abs(x) < 2.6 and 1.6 < y < 5.2: # tapak rumah
            continue
        h = rnd.uniform(0.15, 0.30)
        cone(f"Rumput{i}", (x, y, h/2), 0.14, 0.02, h,
             GRASS_L if i % 3 else GRASS_D, vertices=8)
    for i in range(16):  # bunga kecil
        x = rnd.uniform(-7.0, 7.0); y = rnd.uniform(-4.2, 4.6)
        if abs(x) < 0.8 and y < 2.2:
            continue
        cyl(f"Tangkai{i}", (x, y, 0.14), 0.025, 0.28, GRASS_D, vertices=8)
        sphere(f"Bunga{i}", (x, y, 0.34), 0.10, FLOWER[i % 3])

def build_rumah(loc=(0.0, 3.4, 0.0)):
    x, y, z = loc
    box("RumahDinding", (x, y, z+1.25), (4.4, 3.0, 2.5), WALL, bevel=0.05)
    roof_prism("RumahAtap", (x, y, z+2.5), 5.2, 3.9, 1.55, ROOF)
    box("RumahCerobong", (x+1.45, y+0.35, z+3.95), (0.55, 0.55, 1.1), STONE, bevel=0.04)
    # pintu depan (-Y) + kenop + tangga
    box("RumahPintu", (x, y-1.52, z+0.85), (0.95, 0.10, 1.7), WOOD, bevel=0.03)
    sphere("RumahKenop", (x+0.32, y-1.60, z+0.85), 0.07, STAR_M)
    box("RumahTangga", (x, y-1.85, z+0.09), (1.4, 0.65, 0.18), STONE, bevel=0.03)
    # jendela: rangka putih + kaca siang / kaca malam menyala (ditukar visibilitas)
    for i, wx in enumerate([-1.45, 1.45]):
        box(f"JendelaRangka{i}", (x+wx, y-1.52, z+1.55), (1.05, 0.10, 1.05), WHITE, bevel=0.03)
        box(f"JendelaKacaSiang{i}", (x+wx, y-1.56, z+1.55), (0.88, 0.08, 0.88), WIN_DAY, bevel=0.02)
        box(f"JendelaKacaMalam{i}", (x+wx, y-1.58, z+1.55), (0.88, 0.08, 0.88), WIN_NIGHT, bevel=0.02)
        box(f"JendelaPalangV{i}", (x+wx, y-1.62, z+1.55), (0.09, 0.06, 0.88), WHITE, bevel=0.01)
        box(f"JendelaPalangH{i}", (x+wx, y-1.62, z+1.55), (0.88, 0.06, 0.09), WHITE, bevel=0.01)
    # jalur batu ke pintu + pagar kecil
    for i in range(5):
        box(f"JalurBatu{i}", (x + (0.18 if i % 2 else -0.18), y-2.6-i*0.85, z+0.035),
            (0.95, 0.68, 0.07), STONE, bevel=0.05)
    for i, fx in enumerate([-3.4, -2.7, -2.0, 2.0, 2.7, 3.4]):
        box(f"Pagar{i}", (x+fx, y-2.35, z+0.42), (0.14, 0.14, 0.84), WHITE, bevel=0.02)
    box("PagarPalangKiri", (x-2.7, y-2.35, z+0.55), (1.7, 0.09, 0.14), WHITE, bevel=0.02)
    box("PagarPalangKanan", (x+2.7, y-2.35, z+0.55), (1.7, 0.09, 0.14), WHITE, bevel=0.02)

def build_wanita(loc=(0.0, -1.0, 0.0)):
    """Karakter wanita blocky: rambut cokelat panjang, gaun pink.
    Pivot: WanitaRoot, WanitaBadanPivot, LenganKiri/KananPivot,
    KakiKiri/KananPivot, WanitaKepalaPivot. Tinggi ~2,75."""
    x, y, z = loc
    root = empty("WanitaRoot", loc)
    body = empty("WanitaBadanPivot", (x, y, z+1.15), parent=root)
    # kaki + sepatu (pivot di pinggul)
    legs = {}
    for side, sx in [("Kiri", -0.24), ("Kanan", 0.24)]:
        piv = empty(f"Kaki{side}Pivot", (x+sx, y, z+1.02), parent=root)
        box(f"Kaki{side}", (x+sx, y, z+0.52), (0.34, 0.38, 1.0), SKIN, bevel=0.05, parent=piv)
        box(f"Sepatu{side}", (x+sx, y-0.07, z+0.09), (0.38, 0.55, 0.18), SHOE, bevel=0.05, parent=piv)
        legs[side] = piv
    # rok gaun meruncing + badan gaun + ikat pinggang
    frustum("WanitaRok", (x, y, z+0.92), 1.30, 0.78, 0.95, 0.60, 0.62, DRESS_D, parent=body)
    box("WanitaBadan", (x, y, z+1.82), (0.92, 0.58, 0.72), DRESS, bevel=0.07, parent=body)
    box("WanitaIkatPinggang", (x, y, z+1.50), (0.96, 0.62, 0.16), WHITE, bevel=0.04, parent=body)
    star("WanitaBros", (x, y-0.33, z+1.95), 0.15, 0.07, 0.06, STAR_M, parent=body)
    # lengan (pivot di bahu): lengan baju pink + lengan kulit
    arms = {}
    for side, sx in [("Kiri", -0.70), ("Kanan", 0.70)]:
        piv = empty(f"Lengan{side}Pivot", (x+sx, y, z+2.08), parent=body)
        box(f"LenganBaju{side}", (x+sx, y, z+1.92), (0.34, 0.38, 0.42), DRESS, bevel=0.06, parent=piv)
        box(f"Lengan{side}", (x+sx, y, z+1.42), (0.30, 0.34, 0.72), SKIN, bevel=0.05, parent=piv)
        arms[side] = piv
    # kepala kotak + wajah + rambut panjang
    head = empty("WanitaKepalaPivot", (x, y, z+2.18), parent=body)
    box("WanitaKepala", (x, y, z+2.52), (0.78, 0.72, 0.72), SKIN, bevel=0.09, parent=head)
    for side, sx in [("Kiri", -0.18), ("Kanan", 0.18)]:
        sphere(f"WanitaMata{side}", (x+sx, y-0.37, z+2.60), 0.075, BLACK, scale=(1, 0.45, 1.35), parent=head)
        sphere(f"WanitaKilauMata{side}", (x+sx+0.03, y-0.41, z+2.65), 0.028, WHITE, parent=head)
        box(f"WanitaBuluMata{side}", (x+sx*1.25, y-0.38, z+2.71), (0.16, 0.04, 0.045), BLACK,
            bevel=0.01, parent=head, rot=(0, 0, math.radians(-18 if sx < 0 else 18)))
        sphere(f"WanitaPipi{side}", (x+sx*1.85, y-0.36, z+2.42), 0.09, CHEEK, scale=(1, 0.4, 0.8), parent=head)
    box("WanitaBibir", (x, y-0.38, z+2.36), (0.30, 0.05, 0.11), LIPS, bevel=0.04, parent=head)
    # rambut: atas + poni + belakang panjang + sisi panjang + jepit bintang
    box("RambutAtas", (x, y+0.03, z+2.92), (0.90, 0.84, 0.30), HAIR, bevel=0.10, parent=head)
    box("RambutPoni", (x, y-0.36, z+2.82), (0.84, 0.14, 0.30), HAIR, bevel=0.06, parent=head)
    box("RambutBelakang", (x, y+0.40, z+2.05), (0.90, 0.22, 1.55), HAIR, bevel=0.09, parent=head)
    for side, sx in [("Kiri", -0.47), ("Kanan", 0.47)]:
        box(f"RambutSisi{side}", (x+sx, y-0.05, z+2.25), (0.20, 0.62, 1.25), HAIR, bevel=0.08, parent=head)
    star("WanitaJepitRambut", (x+0.34, y-0.42, z+2.94), 0.13, 0.06, 0.05, STAR_M, parent=head)
    return root, body, head, arms, legs

def build_hantu(loc=(0.0, -0.6, 0.75)):
    """Hantu blocky lucu: putih melayang, bawah bergelombang, pipi pink.
    Pivot: HantuRoot (melayang), HantuLenganKiri/KananPivot."""
    x, y, z = loc
    root = empty("HantuRoot", loc)
    sphere("HantuKepala", (x, y, z+1.05), 0.62, GHOST_M, scale=(1.0, 0.92, 1.05), parent=root)
    cyl("HantuBadan", (x, y, z+0.55), 0.60, 0.95, GHOST_M, vertices=24, parent=root)
    for i, sx in enumerate([-0.44, -0.22, 0.0, 0.22, 0.44]):  # ujung bawah bergelombang
        sphere(f"HantuGelombang{i}", (x+sx, y, z+0.10 - (0.10 if i % 2 else 0.0)),
               0.20, GHOST_M, scale=(1, 1, 1.25), parent=root)
    cone("HantuEkor", (x, y+0.10, z-0.12), 0.30, 0.02, 0.55, GHOST_M,
         vertices=16, rot=(math.pi, 0, 0), parent=root)
    for side, sx in [("Kiri", -0.22), ("Kanan", 0.22)]:
        sphere(f"HantuMata{side}", (x+sx, y-0.54, z+1.18), 0.10, BLACK, scale=(1, 0.45, 1.45), parent=root)
        sphere(f"HantuKilauMata{side}", (x+sx+0.035, y-0.59, z+1.25), 0.035, WHITE, parent=root)
        sphere(f"HantuPipi{side}", (x+sx*1.9, y-0.50, z+0.98), 0.11, CHEEK, scale=(1, 0.4, 0.8), parent=root)
    sphere("HantuMulut", (x, y-0.57, z+0.94), 0.11, BLACK, scale=(0.85, 0.4, 1.15), parent=root)
    arms = {}
    for side, sx in [("Kiri", -0.62), ("Kanan", 0.62)]:
        piv = empty(f"HantuLengan{side}Pivot", (x+sx, y, z+0.85), parent=root)
        sphere(f"HantuLengan{side}", (x+sx*1.25, y-0.05, z+0.72), 0.20, GHOST_M,
               scale=(1.35, 0.9, 0.9), parent=piv)
        arms[side] = piv
    star("HantuBrosBintang", (x+0.30, y-0.52, z+1.52), 0.12, 0.055, 0.05, STAR_M, parent=root)
    return root, arms

# ================= SUSUN LATAR CONTOH =================
groups = {}
def build_group(name, fn, *a, **kw):
    global CURRENT
    CURRENT = []
    out = fn(*a, **kw)
    groups[name] = list(CURRENT)
    return out

# tanah rumput + bukit latar
CURRENT = []
box("TanahLuar", (0, 4, -0.42), (70, 60, 0.3), GRASS_D, bevel=0.0)
box("BaseplateRumput", (0, 0.4, -0.13), (16.5, 12.5, 0.26), GRASS, bevel=0.04)
for i, (hx, hs) in enumerate([(-7.5, 3.2), (0.0, 4.0), (7.5, 3.4)]):
    sphere(f"Bukit{i}", (hx, 9.5, -0.6), hs, GRASS_D, scale=(1.25, 0.55, 0.52))
groups["tanah"] = list(CURRENT)

build_group("rumput", build_rumput)
CURRENT = []
build_pohon("PohonKiri", (-4.1, 2.4, 0), 1.15)
build_pohon("PohonKanan", (4.3, 2.0, 0), 1.3)
build_pohon("PohonKecil", (-5.2, -1.8, 0), 0.8)
build_pohon("PohonKecil2", (5.4, -2.2, 0), 0.9)
groups["pohon"] = list(CURRENT)
build_group("rumah", build_rumah)
CURRENT = []
build_awan("Awan1", (-4.6, 8.0, 6.6), 1.15)
build_awan("Awan2", (0.4, 8.6, 7.6), 0.9)
build_awan("Awan3", (5.6, 8.0, 5.6), 0.8)
build_awan("Awan4", (-6.8, 8.4, 4.9), 0.7)
groups["awan"] = list(CURRENT)
sun_root = build_group("matahari", build_matahari)
moon_root = build_group("bulan", build_bulan)
build_group("bintang", build_bintang)
wanita = build_group("wanita", build_wanita)
hantu = build_group("hantu", build_hantu)
W_ROOT, W_BODY, W_HEAD, W_ARMS, W_LEGS = wanita
H_ROOT, H_ARMS = hantu
win_day = [o for o in groups["rumah"] if "KacaSiang" in o.name]
win_night = [o for o in groups["rumah"] if "KacaMalam" in o.name]

# --- cahaya + dunia (preset waktu) ---
world = bpy.data.worlds.new("World"); world.use_nodes = True
scene.world = world
BG = world.node_tree.nodes["Background"]
sun_d = bpy.data.lights.new("CahayaMatahari", 'SUN')
sun_d.energy = 2.2; sun_d.angle = 0.35
sun_light = bpy.data.objects.new("CahayaMatahari", sun_d)
bpy.context.collection.objects.link(sun_light)
fill_d = bpy.data.lights.new("CahayaPengisi", 'AREA')
fill_d.energy = 260; fill_d.shape = 'DISK'; fill_d.size = 7
fill = bpy.data.objects.new("CahayaPengisi", fill_d)
bpy.context.collection.objects.link(fill)
fill.location = (0, -9, 6); fill.rotation_euler = (math.radians(62), 0, 0)

# preset: langit, kekuatan langit, energi+warna cahaya, warna awan,
# posisi matahari, grup yang tampil
WAKTU = {
 "pagi":  dict(sky=(0.95, 0.60, 0.52), sky_str=0.55, energy=1.7, lcol=(1.0, 0.75, 0.50),
               cloud=(1.0, 0.88, 0.85), sun_pos=(-3.3, 8.5, 4.7), sun_r=1.0,
               show=["matahari", "awan"], night=False),
 "siang": dict(sky=(0.20, 0.55, 1.0), sky_str=0.55, energy=2.4, lcol=(1.0, 0.97, 0.90),
               cloud=(1.0, 1.0, 1.0), sun_pos=(3.6, 8.5, 6.9), sun_r=0.9,
               show=["matahari", "awan"], night=False),
 "sore":  dict(sky=(0.88, 0.30, 0.09), sky_str=0.50, energy=1.5, lcol=(1.0, 0.55, 0.28),
               cloud=(1.0, 0.66, 0.58), sun_pos=(-3.3, 8.5, 4.1), sun_r=1.2,
               show=["matahari", "awan"], night=False),
 "malam": dict(sky=(0.015, 0.03, 0.10), sky_str=0.85, energy=0.55, lcol=(0.55, 0.70, 1.0),
               cloud=(0.30, 0.36, 0.55), sun_pos=(3.6, 8.5, 6.9), sun_r=0.9,
               show=["bulan", "bintang", "awan"], night=True),
}

def set_visible(objs, vis, frame):
    for o in objs:
        o.hide_render = not vis
        o.keyframe_insert("hide_render", frame=frame)

def apply_waktu(name, frame):
    p = WAKTU[name]
    BG.inputs[0].default_value = (*p["sky"], 1.0)
    BG.inputs[0].keyframe_insert("default_value", frame=frame)
    BG.inputs[1].default_value = p["sky_str"]
    BG.inputs[1].keyframe_insert("default_value", frame=frame)
    sun_d.energy = p["energy"]; sun_d.color = p["lcol"]
    sun_d.keyframe_insert("energy", frame=frame)
    sun_d.keyframe_insert("color", frame=frame)
    cloud_bsdf = CLOUD.node_tree.nodes["Principled BSDF"]
    cloud_bsdf.inputs["Base Color"].default_value = (*p["cloud"], 1.0)
    cloud_bsdf.inputs["Base Color"].keyframe_insert("default_value", frame=frame)
    sun_root.location = p["sun_pos"]
    s = p["sun_r"] / 0.85
    sun_root.scale = (s, s, s)
    sun_root.keyframe_insert("location", frame=frame)
    sun_root.keyframe_insert("scale", frame=frame)
    for g in ["matahari", "bulan", "bintang", "awan"]:
        set_visible(groups[g], g in p["show"], frame)
    set_visible(win_day, not p["night"], frame)
    set_visible(win_night, p["night"], frame)

# --- kamera ---
bpy.ops.object.camera_add(location=(0, -12.5, 4.2))
cam = bpy.context.active_object; cam.name = "Kamera"; scene.camera = cam
cam.data.lens = 34
def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
def cam_key(frame, loc, target):
    cam.location = loc; look_at(cam, target)
    cam.keyframe_insert("location", frame=frame)
    cam.keyframe_insert("rotation_euler", frame=frame)

# --- frame contoh 1..7 ---
shots = [  # (waktu, kamera, target, wanita?, hantu?)
 ("pagi",  (0, -11.0, 4.4), (0, 0.8, 2.7), False, False),
 ("siang", (0, -11.0, 4.4), (0, 0.8, 2.7), False, False),
 ("sore",  (0, -11.0, 4.4), (0, 0.8, 2.7), False, False),
 ("malam", (0, -11.0, 4.4), (0, 0.8, 2.7), False, False),
 ("siang", (2.9, -9.8, 3.6), (0.0, 1.0, 2.0), False, False),  # rumah+rumput+pohon
 ("siang", (0, -8.4, 3.3), (0, -0.2, 2.0), True, False),      # wanita
 ("malam", (0, -8.4, 3.5), (0, -0.2, 2.0), False, True),      # hantu
]
for i, (waktu, cloc, tgt, show_w, show_h) in enumerate(shots, start=1):
    apply_waktu(waktu, i)
    cam_key(i, cloc, tgt)
    set_visible(groups["wanita"], show_w, i)
    set_visible(groups["hantu"], show_h, i)
    W_ROOT.location = (0, -1.0, 0); W_ROOT.rotation_euler = (0, 0, 0)
    W_ROOT.keyframe_insert("location", frame=i)
    W_ROOT.keyframe_insert("rotation_euler", frame=i)
    H_ROOT.location = (0, -0.6, 0.75); H_ROOT.rotation_euler = (0, 0, 0)
    H_ROOT.keyframe_insert("location", frame=i)
    H_ROOT.keyframe_insert("rotation_euler", frame=i)

# --- video sampel frame 10..159: wanita jalan santai + hantu melayang ---
apply_waktu("siang", 10); apply_waktu("siang", 159)
set_visible(groups["wanita"], True, 10); set_visible(groups["hantu"], True, 10)
for f in range(10, 160, 5):
    t = (f - 10) / 149.0
    wx = -3.1 + 6.2 * t                     # wanita jalan kiri -> kanan
    step = math.sin(t * math.pi * 10)       # 5 langkah santai
    W_ROOT.location = (wx, -0.9, abs(math.cos(t * math.pi * 10)) * 0.05)
    W_ROOT.rotation_euler = (0, 0, math.radians(52))  # jalan diagonal, wajah terlihat sebagian
    W_ROOT.keyframe_insert("location", frame=f)
    W_ROOT.keyframe_insert("rotation_euler", frame=f)
    W_LEGS["Kiri"].rotation_euler = (math.radians(17) * step, 0, 0)
    W_LEGS["Kanan"].rotation_euler = (-math.radians(17) * step, 0, 0)
    W_ARMS["Kiri"].rotation_euler = (-math.radians(13) * step, 0, math.radians(6))
    W_ARMS["Kanan"].rotation_euler = (math.radians(13) * step, 0, -math.radians(6))
    for piv in list(W_LEGS.values()) + list(W_ARMS.values()):
        piv.keyframe_insert("rotation_euler", frame=f)
    W_HEAD.rotation_euler = (0, 0, math.radians(4) * math.sin(t * math.pi * 4))
    W_HEAD.keyframe_insert("rotation_euler", frame=f)
    hx = wx - 1.55                          # hantu melayang mengikuti di belakang
    H_ROOT.location = (hx, -0.35, 0.95 + 0.22 * math.sin(t * math.pi * 6))
    H_ROOT.rotation_euler = (0, 0, math.radians(52))
    H_ROOT.keyframe_insert("location", frame=f)
    H_ROOT.keyframe_insert("rotation_euler", frame=f)
    wave = math.radians(24) * math.sin(t * math.pi * 8)
    H_ARMS["Kiri"].rotation_euler = (wave, 0, math.radians(18))
    H_ARMS["Kanan"].rotation_euler = (-wave, 0, -math.radians(18))
    for piv in H_ARMS.values():
        piv.keyframe_insert("rotation_euler", frame=f)
    cam_key(f, (wx * 0.72, -11.5, 4.0), (wx * 0.88, 0.4, 2.1))  # tracking shot

# frame contoh harus diam (constant), video halus (bezier)
for ob in bpy.data.objects:
    if ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT' if kp.co.x <= 7 else 'BEZIER'
for datablock in [world.node_tree, CLOUD.node_tree]:
    if datablock.animation_data and datablock.animation_data.action:
        for fc in datablock.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT' if kp.co.x <= 7 else 'BEZIER'
if sun_d.animation_data and sun_d.animation_data.action:
    for fc in sun_d.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT' if kp.co.x <= 7 else 'BEZIER'

scene.frame_set(2)
out = os.path.join(BASE, "aset_latar.blend")
bpy.ops.wm.save_as_mainfile(filepath=out)
print("ASET LATAR tersimpan:", out, "| objek:", len(bpy.data.objects))
