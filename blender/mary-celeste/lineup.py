import bpy, os, math, json
ROOT=os.environ.get("ROBLOX_BASE","")
BASE=os.path.join(ROOT,"mary-celeste","assets","mini") if ROOT and os.path.isdir(os.path.join(ROOT,"mary-celeste","assets","mini")) else os.path.expanduser("~/workspace/kenney/mini-characters/Models/GLB format")
BLEND=os.path.join(ROOT,"mary-celeste-lineup.blend") if ROOT else os.path.expanduser("~/workspace/arsip-misteri/mary-celeste/sampel/lineup.blend")
OUT=os.path.expanduser("~/workspace/arsip-misteri/mary-celeste/sampel/lineup-raw.png")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=16
sc.render.resolution_x=1800; sc.render.resolution_y=900
sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True
w.node_tree.nodes["Background"].inputs[0].default_value=(0.16,0.20,0.27,1)
w.node_tree.nodes["Background"].inputs[1].default_value=0.7
# label, model, scale
chars=[("Pemandu serial","character-male-b",1.0),("Kapten Benjamin Briggs","character-male-a",1.0),
("Sarah Briggs","character-female-a",0.97),("Sophia (2 thn)","character-female-c",0.45),
("Awak 1","character-worker",1.0),("Awak 2","character-male-d",1.0),("Awak 3","character-male-f",1.0),
("Kapten Morehouse","character-male-c",1.0),("Pelaut Dei Gratia 1","character-male-e",1.0),
("Pelaut Dei Gratia 2","character-male-g",1.0)]
used=set(); info=[]
for i,(label,name,s) in enumerate(chars):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(BASE,name+".glb"))
    new=[o for o in bpy.data.objects if o not in before]
    x=(i-(len(chars)-1)/2)*0.85
    for r in [o for o in new if o.parent is None]:
        r.location.x+=x; r.scale=(s,s,s)
    for o in new:
        if o.type=='ARMATURE' and o.animation_data:
            for a in bpy.data.actions:
                if a.name.startswith('idle') and a.name not in used:
                    o.animation_data.action=a; used.add(a.name); break
    info.append({"label":label,"model":name,"x":x})
sc.frame_set(12)
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,0)); g=bpy.context.object
m=bpy.data.materials.new("deck"); m.use_nodes=True
m.node_tree.nodes["Principled BSDF"].inputs[0].default_value=(0.36,0.25,0.16,1)
g.data.materials.append(m)
bpy.ops.object.light_add(type='SUN',location=(5,-6,10)); sun=bpy.context.object
sun.rotation_euler=(math.radians(50),math.radians(10),math.radians(30)); sun.data.energy=2.4
bpy.ops.object.camera_add(location=(0,-7.6,0.85)); cam=bpy.context.object
cam.rotation_euler=(math.radians(88),0,0); cam.data.lens=28; sc.camera=cam
sc.frame_start=1; sc.frame_end=1
bpy.ops.wm.save_as_mainfile(filepath=BLEND); print("SAVED",BLEND)
print("LINEUP",OUT,json.dumps(info))
