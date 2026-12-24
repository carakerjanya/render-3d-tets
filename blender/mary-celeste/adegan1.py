import bpy, os, math
# Portable: ASSET_BASE env (runner: repo blender/mary-celeste/assets) or local kenney dir
ROOT=os.environ.get("ROBLOX_BASE","")
if ROOT and os.path.isdir(os.path.join(ROOT,"mary-celeste","assets")):
    PIR=os.path.join(ROOT,"mary-celeste","assets","pirate")
    BLEND=os.path.join(ROOT,"mary-celeste-adegan1.blend")
else:
    PIR=os.path.expanduser("~/workspace/kenney/pirate-kit/Models/GLB format")
    BLEND=os.path.expanduser("~/workspace/arsip-misteri/mary-celeste/sampel/adegan1.blend")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=16
try: sc.eevee.use_gtao=False
except Exception: pass
sc.render.resolution_x=720; sc.render.resolution_y=1280; sc.render.resolution_percentage=100
sc.render.fps=30; sc.frame_start=1; sc.frame_end=300
sc.view_settings.view_transform='Standard'
# foggy world
w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True
bg=w.node_tree.nodes["Background"]
bg.inputs[0].default_value=(0.62,0.68,0.72,1); bg.inputs[1].default_value=0.85

def mat(name,color,alpha=1.0,rough=0.9):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes["Principled BSDF"]
    b.inputs[0].default_value=(*color,1); b.inputs["Roughness"].default_value=rough
    if alpha<1:
        b.inputs["Alpha"].default_value=alpha
        m.blend_method='BLEND'; m.shadow_method='NONE'
    return m

# sea: subdivided plane with animated displacement via shape? use wave modifier
bpy.ops.mesh.primitive_plane_add(size=300,location=(0,40,0)); sea=bpy.context.object; sea.name="Laut"
sea.data.materials.append(mat("laut",(0.05,0.16,0.22),rough=0.35))
bpy.context.view_layer.objects.active=sea
bpy.ops.object.modifier_add(type='SUBSURF'); sea.modifiers[-1].levels=5; sea.modifiers[-1].render_levels=5
bpy.ops.object.modifier_add(type='WAVE')
wv=sea.modifiers[-1]; wv.height=0.35; wv.width=6.0; wv.narrowness=1.2; wv.speed=0.35
wv.start_position_x=0; wv.start_position_y=0; wv.time_offset=0
wv.keyframe_insert("time_offset",frame=1); wv.time_offset=-120; wv.keyframe_insert("time_offset",frame=300)

# ship
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(PIR,"ship-large.glb"))
ship_objs=[o for o in bpy.data.objects if o not in before]
roots=[o for o in ship_objs if o.parent is None]
rig=bpy.data.objects.new("MaryCelesteRig",None); sc.collection.objects.link(rig)
for r in roots: r.parent=rig
bpy.context.view_layer.update()
# bbox print for orientation check
import mathutils
pts=[]
for o in ship_objs:
    if o.type=='MESH':
        pts += [o.matrix_world @ mathutils.Vector(c) for c in o.bound_box]
xs=[p.x for p in pts]; ys=[p.y for p in pts]; zs=[p.z for p in pts]
print("SHIP BBOX x",min(xs),max(xs),"y",min(ys),max(ys),"z",min(zs),max(zs))
# barrels on deck (approx, amidships) - parent to rig so they bob together
for i,(bx,by) in enumerate([(-1.2,0.6),(0.0,0.9),(1.2,0.6)]):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(PIR,"barrel.glb"))
    for r in [o for o in bpy.data.objects if o not in before and o.parent is None]:
        r.parent=rig; r.location=(bx,by,1.55); r.scale=(0.8,0.8,0.8)
# ship motion: emerges toward camera-left, bobbing + rolling, whole 10s continuous (cut is camera only)
# Ship forward assumed +Y or -Y unknown; sail broadside-ish diagonal reads regardless.
keys=[(1,(6,34,0.0),-2.2),(75,(3.5,22,0.25),-2.35),(150,(1.0,13,0.0),-2.5),
      (151,(0.6,12,0.0),-2.5),(225,(-0.6,7,0.22),-2.65),(300,(-1.6,3.5,0.0),-2.8)]
for f,loc,rz in keys:
    rig.location=loc; rig.rotation_euler=(0,0,rz)
    rig.keyframe_insert("location",frame=f); rig.keyframe_insert("rotation_euler",frame=f)
# roll/bob overlay via extra keys on rotation x
for f in range(1,301,25):
    rig.rotation_euler.x=math.radians(2.2)*math.sin(f/25*math.pi)
    rig.keyframe_insert("rotation_euler",index=0,frame=f)

# fog banks: big soft transparent planes drifting between camera and ship + behind ship
fogmat=mat("kabut",(0.82,0.86,0.88),alpha=0.42,rough=1)
fogmat2=mat("kabut2",(0.78,0.83,0.86),alpha=0.30,rough=1)
for i,(y,z,sx,sz,m,drift) in enumerate([(26,4,90,14,fogmat2,6),(18,3,80,11,fogmat,-8),
                                        (9,2.4,70,9,fogmat2,7),(2,1.8,60,7,fogmat,-5),(-6,1.4,55,6,fogmat2,5)]):
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,y,z)); p=bpy.context.object; p.name=f"Kabut{i}"
    p.scale=(sx,1,sz); p.rotation_euler=(math.radians(90),0,0); p.data.materials.append(m)
    p.location.x=-drift; p.keyframe_insert("location",frame=1)
    p.location.x=drift; p.keyframe_insert("location",frame=300)
    # fade foreground fog as ship emerges (shot1) ; keep some in shot2
    # (material alpha shared, so animate object scale y-thickness instead: shrink height late)
# lights: dim overcast sun + fill
bpy.ops.object.light_add(type='SUN',location=(8,-10,18)); sun=bpy.context.object
sun.rotation_euler=(math.radians(55),math.radians(8),math.radians(35)); sun.data.energy=1.6
bpy.ops.object.light_add(type='SUN',location=(-10,-6,8)); fill=bpy.context.object
fill.rotation_euler=(math.radians(70),0,math.radians(-40)); fill.data.energy=0.5

# camera: shot1 wide (f1-150) slow push; CUT f151 shot2 close bow tracking
bpy.ops.object.camera_add(); cam=bpy.context.object; sc.camera=cam; cam.data.lens=32
def look(cam,loc,target):
    cam.location=loc
    d=mathutils.Vector(target)-mathutils.Vector(loc)
    cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
cam_keys=[(1,(0,-26,4.5),(3,26,3.5)),(150,(-2,-18,3.8),(1,13,3.2)),
          (151,(-7.5,-2,2.2),(0,10,2.6)),(300,(-6.5,4.5,2.8),(-1.5,5,2.8))]
for f,loc,tgt in cam_keys:
    look(cam,loc,tgt)
    cam.keyframe_insert("location",frame=f); cam.keyframe_insert("rotation_euler",frame=f)
# constant interpolation across the cut (150->151), smooth elsewhere default bezier is fine
if cam.animation_data and cam.animation_data.action:
    for fc in cam.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            if int(kp.co.x) in (150,151): kp.interpolation='CONSTANT'
os.makedirs(os.path.dirname(BLEND),exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print("SAVED",BLEND)
