"""Render registered comparisons of the embedded glTF, without rebuilding geometry."""
from pathlib import Path
import bpy,math,sys
from mathutils import Vector
D=Path(__file__).resolve().parent
out=D/'proof';out.mkdir(exist_ok=True)
# direction, point of interest, field width in metres, image size
views={
 'front':((-.5,-1,.22),(0,.22,.30),.86,1100,1100),
 'face':((0,-1,.03),(0,0,.33),.66,1100,1100),
 'rear':((.62,1,.42),(0,.26,.29),.90,1100,1100),
 'back':((0,1,.05),(0,.5,.32),.66,1100,1100),
 'left':((-1,0,.06),(0,.25,.30),.80,1100,900),
 'top':((-.12,.25,1),(0,.26,.4),.78,1000,1000),
 'under':((.25,-.45,-1),(0,.2,.1),.80,1000,1000),
 'controls':((-.18,-1,.35),(0,-.06,.105),.075,1200,700),
 'power':((.3,-1,.4),(.14,-.05,.115),.06,1100,800),
 'corner':((-.45,-1,.35),(-.21,-.03,.50),.17,1100,1000),
 'vents':((-.25,.75,.8),(-.12,.36,.50),.17,1100,1000),
 'label':((.12,1,.12),(0,.52,.235),.20,1200,900),
 'slot':((-1,.25,.35),(-.29,.09,.47),.13,1100,900),
 'serial':((-1,.35,.05),(-.295,.05,.13),.12,1200,700),
 'tub':((.45,1,.02),(.07,.42,.16),.26,1100,900),
 'tray':((.05,.75,-1),(.05,.36,.06),.42,1100,900),
 'socket':((.22,1,-.12),(.0986,.379,.1115),.062,1200,900),
 'leads':((.45,1,.06),(.05,.385,.105),.15,1200,900),
 'foot':((-.4,-1,.7),(0,.14,.04),.42,1200,800),
}
def load(mode,l):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 sc.render.engine='CYCLES';sc.cycles.samples=14 if mode=='clay' else 40;sc.cycles.max_bounces=4
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 sc.cycles.device='GPU'
 sc.cycles.use_denoising=True;sc.cycles.seed=310
 sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
 sc.world=bpy.data.worlds.new('Studio');sc.world.color=(.135,.143,.161)
 sc.render.image_settings.file_format='PNG'
 sc.render.resolution_percentage=100
 ldir={'clay':D/'proof','clean':D/'Clean','wear':D}[mode]
 bpy.ops.import_scene.gltf(filepath=str((ldir if mode=='clay' else ldir/'game')/f'Monitor{TAG}_LOD{l}.glb'))
 if mode=='wear' and not l and 'save' in args:
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/'Monitor.blend'),compress=True)
 bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.00001))
 floor=bpy.data.materials.new('Slab');floor.diffuse_color=(.064,.066,.069,1);bpy.context.object.data.materials.append(floor)
 cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Comparison'))
 sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.clip_start=.0002
 return sc
def expose(sc,name,mode,l,light):
 for o in list(sc.objects):
  if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
 ang,t,w,a,b=views[name];p=Vector(t);ang=Vector(ang).normalized()
 cam=sc.camera;cam.location=p+ang*2.2;cam.data.ortho_scale=w
 cam.rotation_euler=(-ang).to_track_quat('-Z','Y').to_euler()
 sc.render.resolution_x=a;sc.render.resolution_y=b
 bpy.data.objects['Plane'].hide_render=ang.z<0

 def lamp(vec,energy,size,other,color):
  data=bpy.data.lights.new('Strip','AREA');data.energy=energy;data.shape='RECTANGLE'
  data.size=size;data.size_y=other;data.color=color
  obj=bpy.data.objects.new('Strip',data);sc.collection.objects.link(obj)
  obj.location=p+Vector(vec).normalized()*1.65
  obj.rotation_euler=(p-obj.location).to_track_quat('-Z','Y').to_euler()
 if name in('socket','tray','leads'):lamp((.5,1,-.35),30,.8,.8,(1,.96,.9))
 if name=='under':lamp((.36,-.6,-1),68,1.5,1.45,(1,.96,.87))
 s=1 if ang.y<0 else -1
 normal=Vector((-1,0,0)) if name in('left','slot') else Vector((0,-s,0))
 spec=2*ang.dot(normal)*normal-ang
 if light=='soft':
  lamp((-.45,-s,1.2),64,1.6,1.6,(1,.93,.83))
  lamp((1.1,-s*.6,.51),22,1.15,1.4,(.81,.91,1))
  lamp((.75,s,1.2),55,.9,1.1,(1,.98,.94))
 else:
  # Move the reflected strip across the clear part of the panel.
  lamp(spec+Vector((.106,-.01,.125)),10,.075,1.02,(1,.965,.91))
  lamp((.39,-s,.95),12,1,1,(.8,.87,1))
 if l:
  sc.render.resolution_percentage=(100,66,42,24)[l]
 if 'large' in args:sc.render.resolution_percentage=128;sc.cycles.samples=96
 sc.render.filepath=str(out/f'{name}{TAG}_{light}_{mode}{l}{"_large" if "large" in args else ""}.png')
 bpy.ops.render.render(write_still=True)
args=sys.argv[sys.argv.index('--')+1:];TAG=next(('_'+a for a in('Desktop','Off') if a in args),'')
for mode in [q for q in args if q in ('wear','clay','clean')]:
 for l in [int(s) for s in args if s.isdigit()]:
  sc=load(mode,l)
  for view in [a for a in args if a in views]:
   for light in [a for a in args if a in ('soft','rake')]:expose(sc,view,mode,l,light)
