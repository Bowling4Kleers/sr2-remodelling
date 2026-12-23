"""Clay close-ups of the sculpted plugs."""
import bpy,sys,math,numpy as np
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;z=np.load(D/'art/plugs_high.npz');bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
m=bpy.data.materials.new('c');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=(.16,.16,.165,1);b.inputs['Roughness'].default_value=.42
for i,n in enumerate(('dome','taper','c13b','c13w','vga')):
 me=bpy.data.meshes.new(n);me.from_pydata((z[n+'_v']*.1).tolist(),[],z[n+'_q'].tolist());me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.append(m)
 for k,(r,row) in enumerate((((0,0,0),0),((0,math.pi,0),1))):
  o=bpy.data.objects.new(n,me);sc.collection.objects.link(o);o.location=(i*4.3-8.6,row*8,0);o.rotation_euler=r
sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True;p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices();sc.cycles.device='GPU'
for d in p.devices:d.use=d.type=='OPTIX'
sc.world=bpy.data.worlds.new('w');sc.world.color=(.3,.3,.32);cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=22;v=Vector((.25,-.55,1)).normalized();cam.location=Vector((0,1.8,0))+v*60;cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
for a,e,s_ in(((-1,.3,.7),2600,4),((1,.6,.35),900,6)):
 l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=s_;o=bpy.data.objects.new('l',l);sc.collection.objects.link(o);q=Vector(a).normalized();o.location=q*22;o.rotation_euler=(-q).to_track_quat('-Z','Y').to_euler()
sc.render.resolution_x=2000;sc.render.resolution_y=1500;sc.render.filepath=str(D/'proof/plugs_clay.png');bpy.ops.render.render(write_still=True)
