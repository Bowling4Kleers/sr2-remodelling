"""All five plugs out of their sockets, laid on a table."""
from pathlib import Path
import sys,bpy,json,bmesh
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
sys.dont_write_bytecode=True
for name in ('shape','cutting','edges','leads','strip'):exec(compile((D/f'{name}.py').read_bytes(),name+'.py','exec'))
CLAY=False
if CLAY:
 def material(name):
  m=bpy.data.materials.new(name+f'_LOD{lod}');m.use_nodes=True;c={'Ink':(.01,.01,.01),'Carbon':(.03,.03,.03),'Screen':(.02,.03,.05),'Strip':(.62,.60,.54),'Signal':(.1,.6,.2),'Brass':(.7,.5,.2),'File':(.2,.17,.13)}.get(name,(.55,.52,.44))
  m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(*c,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.45;return m
def finish(o):
 me=o.data;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-6)
 bad=[q for q in bm.faces if q.calc_area()<1e-12];bmesh.ops.delete(bm,geom=bad,context='FACES_ONLY');bmesh.ops.triangulate(bm,faces=[q for q in bm.faces if len(q.verts)>4])
 bm.to_mesh(me);bm.free();me.update();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=radians(40 if lod<2 else 80))
 split_edges(me,{i for i,q in enumerate(me.materials) if q.name.startswith('Plug')})
 mod=o.modifiers.new('Flat','WEIGHTED_NORMAL');mod.keep_sharp=True;mod.weight=60;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='Flat')
def assemble(b,level,out):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
 start(level);Leads(b);o=mesh('Leads'+b);finish(o)
 tris=sum(len(p.vertices)-2 for p in o.data.polygons);co=[x.co for x in o.data.vertices];lo=[min(c[i] for c in co) for i in range(3)];up=[max(c[i] for c in co) for i in range(3)]
 print('LEADS',b,level,tris,[round(a,3) for a in lo],[round(a,3) for a in up],flush=True)
 bpy.ops.export_scene.gltf(filepath=str(out/f'Leads{b}_LOD{level}.glb'),export_format='GLB',export_tangents=not CLAY,export_skins=False,export_animations=False)
 return tris,[lo,up]

bpy.ops.wm.read_factory_settings(use_empty=True);start(0)
def lay(x,y,yaw,roll,build,*a,h=11.):
 n=len(v);build(*a);T_=M.Translation(V((x,y,h)))@M.Rotation(radians(yaw),4,'Z')@M.Rotation(radians(roll),4,'Y')
 for i in range(n,len(v)):v[i]=T_@v[i]
ROWS_=K_.strips('1')[0]
def tail(k,r,n=24):
 """A length of the finished desk 1 cord."""
 top=ROWS_[k]*K_.PITCH+4;W_=lambda j:1-(top+K_.use(k)*j/n)/K_.TH;U_=lambda y:(1230-y/62*330)/K_.TW
 a,b=[[point((r*cos(2*pi*j/n),y,r*sin(2*pi*j/n))) for j in range(n)] for y in(-1,62)]
 for j in range(n):face((a[j],b[j],b[(j+1)%n],a[(j+1)%n]),'Cord1',[(U_(0),W_(j)),(U_(62),W_(j)),(U_(62),W_(j+1)),(U_(0),W_(j+1))])
def with_cord(build,c,r=3.2):
 def f_(*a):build(*a);tail(c,r)
 return f_
# with cords
lay(-62,8,24,0,with_cord(mains,'pc_power',4.6),'dome');lay(-14,14,18,180,with_cord(mains,'monitor_power',3.5),'taper',h=11);lay(38,16,12,0,with_cord(kettle,'pc_power',4.6),'c13b');lay(92,18,-8,0,with_cord(vga,'video',3.6))
o=mesh('Show');finish(o);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=96;sc.cycles.use_denoising=True;p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices();sc.cycles.device='GPU'
for d in p.devices:d.use=d.type=='OPTIX'
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';k=.00146
bpy.ops.mesh.primitive_plane_add(size=5);g=bpy.data.materials.new('t');g.use_nodes=True;g.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.34,.34,.33,1);g.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.75;bpy.context.object.data.materials.append(g)
sc.world=bpy.data.worlds.new('w');sc.world.color=(.16,.165,.18);cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.lens=85;cam.data.clip_start=.01;t=V((14*k,-10*k,6*k));q=V((-.12,-1,.95)).normalized();cam.location=t+q*.72;cam.rotation_euler=(-q).to_track_quat('-Z','Y').to_euler()
for a,e,s_ in(((-1,.7,1.1),9,.5),((1,.3,.8),3.5,.6),((.1,1,.5),3,.4)):
 l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=s_;b=bpy.data.objects.new('l',l);sc.collection.objects.link(b);w=V(a).normalized();b.location=t+w*.9;b.rotation_euler=(-w).to_track_quat('-Z','Y').to_euler()
sc.render.resolution_x=2000;sc.render.resolution_y=1050;sc.render.filepath=str(D/'proof/plugs_show.png');bpy.ops.render.render(write_still=True)
