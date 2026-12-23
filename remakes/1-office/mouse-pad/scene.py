"""Close views of the exported mouse, lead and plug. python scene.py -- wear|clean|clay 0..3 soft|rake views"""
from pathlib import Path
import bpy,sys,json
from mathutils import Vector
D=Path(__file__).resolve().parent;out=D/'proof'
args=sys.argv[sys.argv.index('--')+1:]
# direction, target (m), width (m), size, which file
V={'top':((0,-.0008,1),(0,0,.003),.27,1300,960),'three':((-.55,-1,.75),(0,-.004,.003),.262,1400,800),'far':((-.7,1,.5),(-.03,.02,.003),.2,1300,800),'under':((0,.0008,-1),(0,0,0),.27,1300,960),'underq':((.5,.6,-1),(0,0,0),.25,1300,900),
 'curl':((-.9,.7,.32),(-.104,.074,.003),.06,1200,800),'corner':((.75,-1,.5),(.108,-.076,.003),.05,1200,850),'edge':((.1,-1,.22),(.061,-.088,.003),.03,1200,700),'cloth':((-.2,-.8,1),(-.03,-.01,.0055),.03,1200,800),'wrist':((-.1,-.8,1),(.02,-.058,.0055),.09,1200,800),'tread':((.3,.5,-1),(.06,-.05,0),.024,1200,800),'underedge':((.6,-.9,-.7),(.105,-.075,.001),.04,1200,800),'stain':((.2,-.5,1),(.075,.05,.0055),.09,1200,800),'use':((-.55,-1,.75),(0,0,.012),.262,1400,900)}
FILES={'use':'Use'}
def lamp(p,vec,e,a,b,c,dist):
 d=bpy.data.lights.new('L','AREA');d.energy=e;d.shape='RECTANGLE';d.size,d.size_y=a,b;d.color=c;o=bpy.data.objects.new('L',d);bpy.context.scene.collection.objects.link(o);o.location=p+Vector(vec).normalized()*dist;o.rotation_euler=(p-o.location).to_track_quat('-Z','Y').to_euler()
def load(mode,l,what):
 bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=24 if mode=='clay' else 64;sc.cycles.max_bounces=5
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 sc.cycles.device='GPU';sc.cycles.use_denoising=True;sc.cycles.seed=310;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.world=bpy.data.worlds.new('W');sc.world.color=(.135,.143,.161);sc.render.image_settings.file_format='PNG'
 root={'clay':D/'proof','clean':D/'Clean/game','wear':D/'game'}[mode]
 bpy.ops.import_scene.gltf(filepath=str(root/f'Pad_LOD{l}.glb'))
 if what=='Use':
  # the mouse stands on top of the pad, straight above where the original put it
  old=set(sc.objects)
  for n in('Mouse','Lead','Plug'):bpy.ops.import_scene.gltf(filepath=str(D/f'../../Mouse/R1/game/{n}_LOD{l}.glb'))
  e=json.loads((D/'../../Mouse/R1/game/lead.json').read_text())
  for o in set(sc.objects)-old:
   b=Vector((-.0027,.0069,.00556 if 'Mouse' in o.name else .0057));o.location=b+(Vector(e['p']) if 'Plug' in o.name else Vector())
   if 'Plug' in o.name:o.rotation_mode='XYZ';o.rotation_euler=(0,0,e['yaw'])
 bpy.ops.mesh.primitive_plane_add(size=20,location=(0,0,-.00002));m=bpy.data.materials.new('Slab');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.13,.135,.14,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.7;bpy.context.object.data.materials.append(m)
 cam=bpy.data.objects.new('C',bpy.data.cameras.new('C'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.clip_start=.001;return sc
for mode in [a for a in args if a in('wear','clean','clay')]:
 for l in [int(a) for a in args if a.isdigit()]:
  for what in('Pad','Use'):
   vs=[a for a in args if a in V and FILES.get(a,'Pad')==what]
   if not vs:continue
   sc=load(mode,l,what)
   for n in vs:
    for light in [a for a in args if a in('soft','rake')]:
     for o in list(sc.objects):
      if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
     a,t,w,x,y=V[n];a=Vector(a).normalized();p=Vector(t);cam=sc.camera;cam.location=p+a*.6;cam.rotation_euler=(-a).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=w;sc.render.resolution_x,sc.render.resolution_y=x,y;bpy.data.objects['Plane'].hide_render=a.z<0
     up=-1 if a.z<0 else 1;s=1 if a.y>=0 else -1
     # lights sit round the camera so undersides are lit the same way as tops
     if light=='soft':
      lamp(p,(-.6,s*.5,1.1*up),4.8,.5,.5,(1,.95,.87),.6);lamp(p,(1.1,s*.5,.45*up),1.6,.35,.5,(.82,.91,1),.6);lamp(p,(.5,-s,.9*up),3.0,.4,.4,(1,.98,.94),.6)
     else:lamp(p,(-1,s*.25,.26*up),4.6,.12,.5,(1,.96,.9),.6);lamp(p,(.8,-s*.8,.5*up),.9,.4,.4,(.8,.88,1),.6)
     sc.render.resolution_percentage=100 if not l else [100,70,45,30][l];sc.render.filepath=str(out/f'{n}_{light}_{mode}{l}.png');bpy.ops.render.render(write_still=True)
