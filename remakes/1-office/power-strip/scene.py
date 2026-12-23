"""Render registered comparisons of the embedded glTF, without rebuilding geometry."""
from pathlib import Path
import bpy,math,sys,json
from mathutils import Vector
D=Path(__file__).resolve().parent
out=D/'proof';out.mkdir(exist_ok=True)
# direction, point of interest, field width in metres, image size
R=json.loads((D/'routes.json').read_text());DESK=next((a[1] for a in sys.argv if a in('d1','d2','d3','d4')),'1');q=R[DESK];S_=(-1 if DESK!='3' else 1)
def P(k,i):return Vector(q[k]['points'][i])
def turn(yaw,d):a=math.radians(yaw);return Vector((d[0]*math.cos(a)-d[1]*math.sin(a),d[0]*math.sin(a)+d[1]*math.cos(a),d[2]))
pc,mo,ol=q['frames']['pc'],q['frames']['monitor'],q['frames']['outlet'];w0=Vector(ol['p'])
mid_=(Vector(pc['p'])+w0)/2
sys.path.insert(0,str(D));sys.dont_write_bytecode=True;import cords as K_;core=Vector(K_.core(DESK)[2].tolist())
kb_=Vector(P('keyboard',0));ms_=Vector(P('mouse',0));hole=Vector(q['frames']['grommet'])
views={
 'top':((turn(mo['yaw'],(.12,.25,1))),(kb_*.28+ms_*.28+hole*.44),2.0 if DESK!='4' else 1.3,1500,1150),
 'ring':(((ms_-hole)*Vector((1,1,0))).normalized()*.55+Vector((0,0,1)),hole+Vector((0,0,.0)),.24,1200,900),
 'ports':((turn(pc['yaw'],(.5,1,.35))),(Vector(pc['p'])+turn(pc['yaw'],(.07,.31,.455))),.24,1200,900),
 'floor':((turn(pc['yaw'],(-.35,1,.9))),(Vector(pc['p'])+turn(pc['yaw'],(.25,.35,.05))),1.5,1400,1100),
 'ferrite':((turn(mo['yaw'],(.75,1,.45))),(core+Vector((0,0,-.004))),.2,1300,1000),
 'bay':((turn(ol['yaw'],(.35,-1,.75))),(mid_+Vector((0,0,.45))),2.6,1500,1100),
 'desk':((turn(mo['yaw'],(.55,1,.95))),(P('video',0)*.6+Vector((*q['frames']['grommet'][:2],.75))*.4),1.0,1300,950),
 'wall':((turn(ol['yaw'],(.55,-1,.45))),(w0+turn(ol['yaw'],(0,-.03,-.02))),.34,1300,1000),
 'plug':((turn(ol['yaw'],(-.9,-.5,.35))),(w0+turn(ol['yaw'],(0,-.04,-.03))),.17,1200,900),
 'pcback':((turn(pc['yaw'],(.45,1,.25))),(Vector(pc['p'])+turn(pc['yaw'],(.02,.3,.34))),.78,1000,1200),
 'vgaport':((turn(pc['yaw'],(.5,1,.42))),(P('video',-1)+turn(pc['yaw'],(0,-.03,0))),.17,1200,900),
 'iecport':((turn(pc['yaw'],(-.6,1,.35))),(P('pc_power',0)+turn(pc['yaw'],(0,-.03,0))),.17,1200,900),
 'monback':((turn(mo['yaw'],(.4,1,.1))),(P('monitor_power',0)+turn(mo['yaw'],(-.03,-.03,.0))),.24,1200,900),
 'floorcord':((turn(ol['yaw'],(.2,-1,1.1))),(P('monitor_power',len(q['monitor_power']['points'])*3//5)),.36,1300,950),
}
if DESK=='4':
 st=q['frames']['strip'];sp=Vector(st['p']);v4=lambda d:turn(st['yaw'],d);m4=lambda x,y,z:sp+v4((x*.00146,y*.00146,z*.00146))
 views.update({
 'bay':(turn(8,(-1,-.75,.75)),Vector((-3.45,9.75,.55)),2.5,1500,1200),
 'desk':(turn(8,(-.35,-.6,1)),Vector((-3.35,10.05,.9)),1.35,1300,950),
 'under':(turn(8,(-1,.12,.42)),Vector((-3.35,9.5,.2)),1.15,1500,900),
 'strip':(v4((.62,-.72,.9)),m4(0,0,25),.46,1500,1000),
 'striptop':(v4((.05,-.02,1)),m4(30,10,25),.5,1500,1300),
 'switch':(v4((.7,-1,1.1)),m4(0,-98,34),.17,1200,900),
 'slots':(v4((.7,-.6,1.2)),m4(0,-20,34),.13,1200,900),
 'stripplug':(v4((.9,.5,.45)),m4(0,30,55),.26,1200,1000),
 'stripend':(v4((-.6,-1,.35)),m4(0,-140,20),.15,1200,900),
 'striplow':(v4((.5,-.6,-1)),m4(0,0,10),.46,1500,1000)})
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
 O=D.parents[1];kind='proof' if mode=='clay' else 'game'
 def bring(p,pose=None):
  before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(p));new=[o for o in bpy.data.objects if o not in before]
  for o in new:
   if pose and not o.parent:
    from mathutils import Matrix
    o.matrix_world=Matrix.Translation(Vector(pose['p']))@Matrix.Rotation(math.radians(pose['yaw']),4,'Z')@o.matrix_world
 bring(D/kind/f'Leads{DESK}_LOD{l}.glb');bring(O/'Monitor/R1/game'/f'Monitor_LOD{max(l,1)}.glb',mo);bring(O/'Dimension/R2/game'/f'Tower_LOD{l}.glb',pc)
 PS=json.loads((O/'Room/R1/poses.json').read_text());ID={'1':(1255,1253,1254),'2':(1240,1239,1238),'3':(1237,1236,1235),'4':(1190,1188,1189)}[DESK]
 for w_,i_ in zip(('Keyboard','Mouse','Pad'),ID):
  if set(sys.argv)&{'top','ring','ports','under4','floor'}:x_,y_,z_,a_=PS[str(i_)];bring(O/f'{w_}/R1/game/{w_}_LOD{max(l,1)}.glb',dict(p=(x_,y_,z_),yaw=a_))
 src=json.loads((O/'source.json').read_text())['669'] if DESK!='4' else next(d for k,d in json.loads((D/'guard_room.json').read_text()).items() if 'DeskB01' in k)
 if DESK=='4': # the wall behind the desk
  t_=Vector((-.1683,1,0));w_=Vector((-3.062,9.4,0));src={'v':src['v']+[list(w_+t_*k+Vector((0,0,z))) for k,z in((-1.2,0),(1.6,0),(1.6,1.6),(-1.2,1.6))],'f':src['f']+[[len(src['v'])+i for i in range(4)]]}
 me=bpy.data.meshes.new('Cubicle');me.from_pydata(src['v'],[],src['f']);cu=bpy.data.objects.new('Cubicle',me);sc.collection.objects.link(cu)
 g=bpy.data.materials.new('Panel');g.use_nodes=True;g.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.17,.17,.165,1);g.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8;me.materials.append(g)
 if DESK!='4' and set(sys.argv)&{'top','ring','ports','floor','bay','plug','floorcord'}: # the rebuilt desk set, placed as in Room/R1/scene.py
  bpy.data.objects.remove(cu);bring(O/f'System/R1/game/System_LOD{0 if "plug" in sys.argv else 1}.glb',dict(p=(.048,.00184,0),yaw=179));bpy.context.view_layer.update();cu=next(o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('System'));cu.name='Cubicle'
 bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.00001))
 floor=bpy.data.materials.new('Slab');floor.diffuse_color=(.064,.066,.069,1);floor.use_nodes=True;floor.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.11,.11,.105,1);floor.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.7;bpy.context.object.data.materials.append(floor)
 cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Comparison'))
 sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.clip_start=.0002
 return sc
def expose(sc,name,mode,l,light):
 for o in list(sc.objects):
  if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
 ang,t,w,a,b=views[name];p=Vector(t);ang=Vector(ang).normalized()
 cam=sc.camera;cam.location=p+ang*(2.2 if w>.5 else .8);cam.data.ortho_scale=w
 cam.data.clip_start=.55 if name.startswith('strip') else .0002
 cam.rotation_euler=(-ang).to_track_quat('-Z','Y').to_euler()
 sc.render.resolution_x=a;sc.render.resolution_y=b
 bpy.data.objects['Plane'].hide_render=ang.z<0

 def lamp(vec,energy,size,other,color):
  data=bpy.data.lights.new('Strip','AREA');data.energy=energy*(1 if w>.5 else .16);data.shape='RECTANGLE'
  k_=1 if w>.5 else .4;data.size=size*k_;data.size_y=other*k_;data.color=color
  obj=bpy.data.objects.new('Strip',data);sc.collection.objects.link(obj)
  obj.location=p+Vector(vec).normalized()*(1.65 if w>.5 else .62)
  obj.rotation_euler=(p-obj.location).to_track_quat('-Z','Y').to_euler()
 for o in sc.objects:
  if DESK=='4' and o.type=='MESH' and o.name.startswith(('Tower','Monitor')):o.hide_render=name.startswith(('strip','switch','slots'))
 bpy.data.objects['Cubicle'].hide_render=name in(('ports','desk','ferrite','pcback','vgaport','iecport','monback') if DESK!='4' else ('ports','ferrite','pcback','vgaport','iecport','striplow','striptop','strip','stripplug','switch','slots','stripend'))
 s=1 if ang.y<0 else -1
 normal=Vector((ang.x,ang.y,0)).normalized()
 spec=2*ang.dot(normal)*normal-ang
 if name=='under':
  for d,e_ in(((-1,-.15,.1),20),((-1,.5,.02),12)):lamp(d,e_,.9,.35,(1,.95,.88))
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
 sc.render.filepath=str(out/f'{name}{DESK}_{light}_{mode}{l}.png')
 bpy.ops.render.render(write_still=True)
args=sys.argv[sys.argv.index('--')+1:]
for mode in [q for q in args if q in ('wear','clay','clean')]:
 for l in [int(s) for s in args if s.isdigit()]:
  sc=load(mode,l)
  for view in [a for a in args if a in views]:
   for light in [a for a in args if a in ('soft','rake')]:expose(sc,view,mode,l,light)
