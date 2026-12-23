"""Render registered comparisons of the embedded glTF, without rebuilding geometry."""
from pathlib import Path
import bpy,math,sys
from mathutils import Vector
D=Path(__file__).resolve().parent
out=D/'proof';out.mkdir(exist_ok=True)
# direction, point of interest, field width in metres, image size
views={
 'front':((-.75,-1,.42),(0,.03,.53),1.36,1000,1240),
 'rear':((.62,1,.34),(0,.03,.53),1.36,1000,1240),
 'side':((1,-.04,.06),(0,.03,.53),1.22,1000,1140),
 'seat':((-.35,-1,.95),(0,0,.58),.66,1200,860),
 'crack':((-.6,-1,1.1),(-.17,-.14,.585),.2,1100,800),
 'back':((-.4,-1,.28),(0,.24,.95),.38,1100,880),
 'shell':((.45,1,.22),(0,.33,.94),.4,1100,940),
 'knob':((.7,1,.35),(0,.33,.91),.13,1000,860),
 'card':((.25,1,.2),(0,.31,1.036),.12,1100,700),
 'arm':((.95,-.9,.75),(.285,0,.71),.44,1100,800),
 'post':((.9,-.75,.1),(.285,.01,.6),.34,860,1100),
 'mech':((.8,-1,-.62),(0,-.02,.49),.46,1200,900),
 'under':((.2,-.55,-1),(0,0,.4),.78,1000,1100),
 'armunder':((.7,-.5,-1),(.285,0,.69),.42,1100,800),
 'label':((.02,-1,-.95),(.156,-.112,.515),.12,1100,740),
 'tag':((-.02,-1,-.95),(-.154,-.114,.515),.12,1100,700),
 'below':((0,-.12,-1),(0,-.06,.45),.56,1200,1000),
 'spring':((.75,-1,-.35),(0,-.11,.474),.15,1100,860),
 'clamp':((.8,.9,-.55),(0,.11,.485),.2,1100,860),
 'hub':((-.6,-1,.55),(0,0,.2),.36,1100,900),
 'leg':((-.75,-1,.6),(0,-.17,.13),.32,1100,900),
 'caster':((1,-.45,.3),(.008,-.265,.05),.15,1000,1000),
 'caster2':((.5,-1,.25),(.256,.083,.05),.17,1000,1000),
 'column':((-.4,-1,.12),(0,0,.32),.4,800,1100),
 'cap':((-.4,-1,.12),(0,0,.45),.13,1100,700),
 'screws':((.5,1,.2),(.1,.32,.9),.075,1000,900),
}
def load(mode,l):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 sc.render.engine='CYCLES';sc.cycles.samples=40;sc.cycles.max_bounces=4
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 sc.cycles.device='GPU'
 sc.cycles.use_denoising=True;sc.cycles.seed=310
 sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
 sc.world=bpy.data.worlds.new('Studio');sc.world.color=(.135,.143,.161)
 sc.render.image_settings.file_format='PNG'
 sc.render.resolution_percentage=100
 ldir={'old':D.parent/'SurfaceStudy','clean':D/'Clean','wear':D}[mode]
 bpy.ops.import_scene.gltf(filepath=str(ldir/'game'/f'Chair_LOD{l}.glb'))
 if mode=='wear' and not l and 'save' in args:
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/'Chair.blend'),compress=True)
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
 if ang.z<0:lamp((.36,-.6,-1),68,1.5,1.45,(1,.96,.87))
 s=1 if ang.y<0 else -1
 normal=Vector((-1,0,0)) if name=='side' else Vector((0,-s,0))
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
 sc.render.filepath=str(out/f'{name}_{light}_{mode}{l}.png')
 bpy.ops.render.render(write_still=True)
args=sys.argv[sys.argv.index('--')+1:]
for mode in [q for q in args if q in ('wear','old','clean')]:
 for l in [int(s) for s in args if s.isdigit()]:
  sc=load(mode,l)
  for view in [a for a in args if a in views]:
   for light in [a for a in args if a in ('soft','rake')]:expose(sc,view,mode,l,light)
