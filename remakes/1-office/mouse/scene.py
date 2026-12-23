"""Close views of the exported mouse, lead and plug. python scene.py -- wear|clean|clay 0..3 soft|rake views"""
from pathlib import Path
import bpy,sys,json
from mathutils import Vector
D=Path(__file__).resolve().parent;out=D/'proof'
args=sys.argv[sys.argv.index('--')+1:]
# direction, target (m), width (m), size, which file
V={'top':((0,-.0008,1),(0,0,.02),.125,900,1300),'three':((-.75,-.95,.95),(0,0,.016),.135,1300,950),'front':((.55,1,.62),(0,.006,.016),.135,1300,950),'side':((-1,0,.12),(0,0,.017),.13,1300,650),'rear':((.25,-1,.45),(0,0,.016),.1,1100,850),
 'under':((0,.0008,-1),(0,0,0),.125,900,1300),'underq':((.5,.6,-1),(0,0,.006),.13,1300,1000),'wheel':((.35,.75,.95),(0,.031,.032),.046,1200,950),'seam':((-.6,-.5,.8),(-.006,.011,.034),.04,1200,900),'print':((-.1,-.6,1),(0,.0,.035),.05,1200,800),
 'exit':((.6,1,.35),(0,.052,.011),.036,1200,900),'line':((-1,.1,.18),(-.032,.0,.009),.045,1200,800),'ring':((.25,.5,-1),(0,-.004,0),.05,1200,1000),'feet':((.5,-.7,-.75),(.0,-.0275,.001),.05,1200,850),'label':((0,.0008,-1),(0,.0266,0),.052,1200,800),'heel':((-.3,-1,.75),(0,-.036,.018),.06,1200,900),
 'plug':((-.8,-.7,.6),(0,.024,0),.085,1300,800),'plugface':((-.35,-1,.35),(0,-.006,0),.032,1000,900),'pluglead':((.8,.35,.7),(0,.043,0),.05,1200,800),'port':((.55,.8,.6),(.057,.296,.463),.085,1200,900),'portside':((1,.25,.25),(.057,.29,.463),.12,1200,700),'lead':((-.35,-.8,1),(.05,.055,.005),.3,1400,1100)}
FILES={'plug':'Plug','plugface':'Plug','pluglead':'Plug','port':'Port','portside':'Port',**{k:'Mouse' for k in("side","under",'underq','ring','feet','label')}}
def lamp(p,vec,e,a,b,c,dist):
 d=bpy.data.lights.new('L','AREA');d.energy=e;d.shape='RECTANGLE';d.size,d.size_y=a,b;d.color=c;o=bpy.data.objects.new('L',d);bpy.context.scene.collection.objects.link(o);o.location=p+Vector(vec).normalized()*dist;o.rotation_euler=(p-o.location).to_track_quat('-Z','Y').to_euler()
def load(mode,l,what):
 bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=24 if mode=='clay' else 64;sc.cycles.max_bounces=5
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 sc.cycles.device='GPU';sc.cycles.use_denoising=True;sc.cycles.seed=310;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.world=bpy.data.worlds.new('W');sc.world.color=(.135,.143,.161);sc.render.image_settings.file_format='PNG'
 root={'clay':D/'proof','clean':D/'Clean/game','wear':D/'game'}[mode]
 names=['Mouse','Plug','Lead'] if what=='Lead' else ['Plug'] if what=='Port' else [what]
 if what=='Port':bpy.ops.import_scene.gltf(filepath=str(D/f'../../Dimension/R2/game/Tower_LOD{l}.glb'))
 for n in names:
  if not (root/f'{n}_LOD{l}.glb').exists():continue
  old=set(sc.objects);bpy.ops.import_scene.gltf(filepath=str(root/f'{n}_LOD{l}.glb'))
  if n=='Plug' and what=='Lead':
   e=json.loads((D/'game/lead.json').read_text())
   for o in set(sc.objects)-old:o.rotation_mode='XYZ';o.location=e['p'];o.rotation_euler=(0,0,e['yaw'])
 if what=='Port':
  for o in set(sc.objects)-old:o.location=(.057,.27,.463)
 bpy.ops.mesh.primitive_plane_add(size=20,location=(0,0,-.00002 if what!='Plug' else -.0105));m=bpy.data.materials.new('Slab');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.13,.135,.14,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.7;bpy.context.object.data.materials.append(m)
 cam=bpy.data.objects.new('C',bpy.data.cameras.new('C'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.clip_start=.001;return sc
for mode in [a for a in args if a in('wear','clean','clay')]:
 for l in [int(a) for a in args if a.isdigit()]:
  for what in('Mouse','Plug','Lead','Port'):
   vs=[a for a in args if a in V and FILES.get(a,'Lead')==what]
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
