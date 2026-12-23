"""blender -b --python scene.py -- [view ...] [samples=64] [size=1600x900] [tex=2048]   the whole office: new models, earlier HD props, and the original for the rest. Metres, office frame."""
import bpy,sys,json,re
from math import radians
from pathlib import Path
from mathutils import Matrix,Vector as V3
D=Path(sys.argv[sys.argv.index('--python')+1]).resolve().parent;M=D.parents[3];O=D.parents[1]
A=sys.argv[sys.argv.index('--')+1:];opt=dict(a.split('=') for a in A if '=' in a);VIEW=[a for a in A if '=' not in a]
bpy.ops.wm.open_mainfile(filepath=str(D/'Room.blend'));s=bpy.context.scene;PO=json.load(open(D/'poses.json'));RT=json.load(open(O/'Leads/R1/routes.json'));LAY=json.load(open(M/'Models/Upstairs/layout.json'))
P=lambda x,y,z=0,a=0:Matrix.Translation((x,y,z))@Matrix.Rotation(radians(a),4,'Z')
have={};done=set();old=[]
def glb(path,mats,pid=None):
 "Load a model once, place it as often as needed; all copies share the mesh and its pictures."
 path=str(path)
 if "og" in opt:return # og=1: the original game objects in the same room, light and camera
 if not Path(path).exists():print('MISSING',path);return
 if path not in have:
  b=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=path);n=[o for o in bpy.data.objects if o not in b];have[path]=[(o,o.matrix_world.copy()) for o in n if o.type=='MESH']
  for o in n:o.hide_render=True
 for m in mats:
  for o,w in have[path]:
   c=o.copy();c.parent=None;c.hide_render=False;s.collection.objects.link(c);c.matrix_world=m@w;c['pid']=str(pid)
def use(*ids):
 if 'og' not in opt:done.update(map(str,ids))
g=lambda n,f=None:O/n/'game'/f'{f}_LOD0.glb'
glb(g('System/R1','System') if (O/'System/R1/game/System_LOD0.glb').exists() else O/'game/System_LOD0.glb',[P(.048,.00184,0,179 if (O/'System/R1/game/System_LOD0.glb').exists() else 1)]);use(669)
glb(g('Chair/R1','Chair'),[P(*PO[k]) for k in('671','672','673','674','675')]);use(671,672,673,674,675)
glb(M/'Models/Records/R1/game/Records_LOD0.glb',[P(-2.884,-3.568,0,183.3)]+[P(x,y,0,89) for x,y in((-9.022,2.173),(-9.034,1.517),(-9.045,.861),(-9.056,.205),(-9.067,-.45),(-9.078,-1.105))]);use(*range(650,657))
glb(M/'Models/Pedestal/R1/game/Pedestal_LOD0.glb',[P(-8.43,9.464,0,6.3)]);use(670)
F=[RT[k]['frames'] for k in '1234']
glb(g('Dimension/R2','Tower'),[P(*f['pc']['p'],f['pc']['yaw']) for f in F]);use(1217,1218,1219,1228)
glb(g('Monitor/R1','Monitor'),[P(*f['monitor']['p'],f['monitor']['yaw']) for f in F])
glb(g('Keyboard/R1','Keyboard'),[P(*PO[k]) for k in('1255','1240','1237','1190')]);use(1255,1240,1237,1190)
MO=[P(*PO[k]) for k in('1253','1239','1236','1188')];glb(g('Mouse/R1','Mouse'),MO);use(1253,1239,1236,1188)
glb(g('Pad/R1','Pad'),[P(*PO[k]) for k in('1254','1238','1235','1189')]);use(1254,1238,1235,1189)
glb(g('Printer/R1','Printer'),[P(-3.51,-.655,.8725,-7)]);use(1046)
for k in '1234':glb(g('Leads/R1',f'Leads{k}'),[Matrix()])
use(1232)
for r in json.load(open(M/'Models/Instances.json')):
 k=str(r['id'])
 if k in done or 650<=int(k)<=656:continue
 a=r['asset'];a=a if ':' in a else str(M/'Models'/a);m=Matrix(LAY[k]['world']);glb(a,[Matrix.Translation((-6.483,4.257,0))@m],k);use(k)
glb(M/'Models/Dispatch/game/Dispatch_LOD0.glb',[Matrix.Translation((-6.483,4.257,0))@Matrix(LAY['1234']['world'])]);use(1234)
# the camera sets that show the recorded cameras in the game: each screen face gets its own 0-1 picture space
SCREENS={'10148','10149','10150','10154','10155'}
pic=bpy.data.images.load(str(D/'maps/cctv.png'));cc=bpy.data.materials.new('Camera picture');cc.use_nodes=True;ct=cc.node_tree;cb=ct.nodes['Principled BSDF'];ci=ct.nodes.new('ShaderNodeTexImage');ci.image=pic;cu=ct.nodes.new('ShaderNodeUVMap');cu.uv_map='cctv';ct.links.new(cu.outputs[0],ci.inputs[0]);ct.links.new(ci.outputs[0],cb.inputs['Emission Color']);cb.inputs['Emission Strength'].default_value=2.6;cb.inputs['Base Color'].default_value=(.02,.022,.024,1);cb.inputs['Roughness'].default_value=.12
for (o,w) in have.get(next((k for k in have if k.endswith('1001.glb')),''),[]):
 for sl,x in enumerate(o.data.materials):
  if x and x.name.startswith('Phosphor'):
   me=o.data;idx=[q for q in me.polygons if q.material_index==sl];co=[me.vertices[i].co for q in idx for i in q.vertices];x0,x1=min(c.x for c in co),max(c.x for c in co);z0,z1=min(c.z for c in co),max(c.z for c in co);print('PHOSPHOR',len(idx),[round(z,3) for z in(x0,x1,z0,z1,min(c.y for c in co),max(c.y for c in co))])
   u=me.uv_layers.new(name='cctv')
   for q in idx:
    for li in q.loop_indices:c=me.vertices[me.loops[li].vertex_index].co;u.data[li].uv=((c.x-x0)/(x1-x0),(c.z-z0)/(z1-z0))
   for c in s.collection.objects:
    if c.data is me and c.get('pid') in SCREENS:c.material_slots[sl].link='OBJECT';c.material_slots[sl].material=cc
# everything not rebuilt yet: the original object, so nothing is missing -------------------------------------------------
SHELL={1396,1397,1398,1399,1400,1401,1402,1403,1406,628,630,632,1165,1166,1167,1168}
b=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(M/'room/room.obj'));T=Matrix.Translation((-1652.483,1096.257,-40.32));keep=[];beyond=[]
for o in [o for o in bpy.data.objects if o not in b]:
 q=re.match(r'sr2_intsrmisprison_(\d+)_(\S+)',o.name);k=int(q[1]) if q else -1
 if not q and 'og' in opt:q=re.match(r'sr2_intsrmisprison02_(\d+)_(\S+)',o.name);k=int(q[1])+10000 if q else -1 # the game keeps computers and small props in a second part
 bb=[T@o.matrix_world@V3(c) for c in o.bound_box];c=sum(bb,V3())/8
 ok=q and str(k) not in done and k not in SHELL and 'decal' not in q[2] and not q[2].startswith('KeypadAlarmA0') and -10.2<c.x<4.3 and -12<c.y<12 and -.2<c.z<3.9 and k not in(629,631,633)
 back=q and not ok and c.y>10.9 and c.y<45 and -30<c.x<18 and 'decal' not in q[2] and 'ight' not in q[2] and len(o.data.polygons)>0 # the cell block seen through the window
 if back:o.matrix_world=T@o.matrix_world;beyond.append(o);continue
 if ok:o.matrix_world=T@o.matrix_world;keep.append((k,q[2],o))
 else:bpy.data.objects.remove(o)
for m in {x.material for _,_,o in keep for x in o.material_slots if x.material}|{x.material for o in beyond for x in o.material_slots if x.material}:
 t=m.node_tree;p=t.nodes.get('Principled BSDF')
 if not p:continue
 p.inputs['Roughness'].default_value=.6;p.inputs['Metallic'].default_value=0;p.inputs['Specular IOR Level'].default_value=.35
 for l in list(t.links):
  if l.to_node==p and l.to_socket.name=='Alpha':t.links.remove(l)
 p.inputs['Alpha'].default_value=1
 if any(m.name==f'm_sr2_intsrmisprison_1220_{z}' for z in(2,3)): # the door is a tinted sheet in the game, dark brown there
  i=next(z for z in t.nodes if z.type=='TEX_IMAGE');x_=t.nodes.new('ShaderNodeMix');x_.data_type='RGBA';x_.blend_type='MULTIPLY';x_.inputs[0].default_value=1;x_.inputs[7].default_value=(.13,.075,.035,1);t.links.new(i.outputs[0],x_.inputs[6]);t.links.new(x_.outputs[2],p.inputs['Base Color'])
for k,n,o in keep:
 for x in o.material_slots:
  if not x.material:continue
  if 'Glass' in n:
   m=bpy.data.materials.get('Pane') or bpy.data.materials.new('Pane');m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(.8,.88,.86,1);q.inputs['Roughness'].default_value=.08;q.inputs['Transmission Weight'].default_value=1;q.inputs['IOR'].default_value=1.02;x.material=m
  elif 'lant' in n:
   t=x.material.node_tree;i=next((z for z in t.nodes if z.type=='TEX_IMAGE'),None);q=t.nodes.get('Principled BSDF')
   if i and q:t.links.new(i.outputs['Alpha'],q.inputs['Alpha'])
print('ORIGINAL',' '.join(f'{k}:{n}' for k,n,_ in sorted(keep,key=lambda z:z[0])))
# light: the ceiling lamps carry the room; behind the window lies the cell block, not the sky
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.6,1);w.node_tree.nodes['Background'].inputs[1].default_value=.05
for x,y,z,e in((-9.2,13.2,2.9,60),(-3.8,13.6,2.9,60),(-7,17,3.6,420),(-12,20,5,300),(-2,20,5,300)): # bulkhead lamps on the brick walls of the cell block
 l=bpy.data.lights.new('block','POINT');l.energy=e;l.color=(1,.72,.45);l.shadow_soft_size=.12;o=bpy.data.objects.new('block',l);s.collection.objects.link(o);o.location=(x,y,z);o.visible_camera=False
print('BEYOND',len(beyond))
s.render.engine='CYCLES';C=s.cycles;C.samples=int(opt.get('samples',64));C.use_denoising=True;C.max_bounces=7;C.sample_clamp_indirect=4;C.texture_limit_render=opt.get('tex','2048');s.render.use_simplify=True;s.render.use_persistent_data=True
q=bpy.context.preferences.addons['cycles'].preferences;q.compute_device_type='OPTIX';q.get_devices();C.device='GPU'
for d in q.devices:d.use=d.type=='OPTIX'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=float(opt.get('exp',.45));s.render.resolution_x,s.render.resolution_y=map(int,opt.get('size','1600x900').split('x'));s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93
c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));s.collection.objects.link(c);s.camera=c;c.data.clip_start=.02
CAM={'open':((-4.6,8.0,1.65),(-.3,-1.2,1.15),20),'southwest':((-8.7,-3.3,1.75),(-.6,3.2,.95),20),'northeast':((3.4,7.2,1.85),(-3.4,-.4,.85),20),'watch':((-4.9,5.4,1.65),(-6.9,10.4,1.25),20),
'high':((-8.6,7.6,2.55),(-1.2,-.6,.6),18),'desk1':((-2.75,2.45,1.62),(-.75,.75,.88),28),'desk1close':((-2.02,1.75,1.30),(-1.12,1.0,.93),32),'cables':((-1.75,3.3,.62),(-.35,1.5,.38),26),'desk3':((2.55,2.35,1.55),(.95,.75,.9),28),'desk4':((-5.35,8.75,1.62),(-3.5,9.9,1.0),28),'cabinets':((-6.3,-.6,1.5),(-9.1,1.1,.95),26),'deskfull':((-2.45,2.5,1.5),(-.85,.8,.86),26),'desktop':((-2.05,1.45,1.42),(-1.05,1.05,.86),30),'island':((-3.7,4.1,2.3),(0,.1,.7),22),'printer':((-3.0,-1.75,1.35),(-3.45,-.6,.84),32)}
if 'near' in opt:
 p=V3([float(z) for z in opt['near'].split(',')])
 for o in s.collection.all_objects:
  if o.type=='MESH' and not o.hide_render:
   b_=[o.matrix_world@V3(c) for c in o.bound_box];lo=[min(c[i] for c in b_) for i in range(3)];hi=[max(c[i] for c in b_) for i in range(3)]
   if all(lo[i]-.02<p[i]<hi[i]+.02 for i in range(3)) and max(hi[i]-lo[i] for i in range(3))<9:print('NEAR',o.name,[m.name for m in o.data.materials if m][:5])
for n in VIEW:
 p,t,f=CAM[n];c.location=p;c.rotation_euler=(V3(t)-V3(p)).to_track_quat('-Z','Y').to_euler();c.data.lens=f;s.render.filepath=str(D/f"proof/{n}{'_original' if 'og' in opt else ''}.jpg");bpy.ops.render.render(write_still=True);print('SHOT',n,flush=True)
