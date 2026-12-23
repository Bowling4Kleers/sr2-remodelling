"""Game versions of the sculpted plugs, one shared texture sheet, and the sculpt's detail baked onto it.
blender -b --python plugbake.py   reads art/plugs_high.npz, writes art/plugs_low.npz and art/plugs_bake.npz"""
import bpy,bmesh,math,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent;N=2048;K=.1;NAMES=('dome','taper','c13b','c13w','vga');AIM=dict(dome=(860,390,180,48),taper=(860,390,180,48),c13b=(960,430,190,50),c13w=(920,420,190,50),vga=(1240,540,220,60))
z=np.load(D/'art/plugs_high.npz');bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=1
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices();sc.cycles.device='GPU'
for d in p.devices:d.use=d.type=='OPTIX'
def only(*o):
 bpy.ops.object.select_all(action='DESELECT')
 for a in o:a.select_set(True)
 bpy.context.view_layer.objects.active=o[-1]
def apply(o,kind,**q):
 m=o.modifiers.new(kind,kind);[setattr(m,k,v) for k,v in q.items()];only(o);bpy.ops.object.modifier_apply(modifier=m.name)
def shrink(o,n):
 for _ in range(3):
  t=sum(len(f.vertices)-2 for f in o.data.polygons)
  if t<=n*1.03:break
  apply(o,'DECIMATE',ratio=n/t,use_collapse_triangulate=True)
def bend(o,me,off=.022):
 """Edges that stand further than off (0.3 mm) from the sculpt are split and pulled onto it, so broad soft faces are not built from a few flat strips."""
 from mathutils.bvhtree import BVHTree
 t=BVHTree.FromPolygons([v.co for v in me.vertices],[tuple(q.vertices) for q in me.polygons])
 for _ in range(3):
  bm=bmesh.new();bm.from_mesh(o.data);E=[e for e in bm.edges if (t.find_nearest((e.verts[0].co+e.verts[1].co)/2)[3] or 0)>off]
  if not E:bm.free();break
  r=bmesh.ops.subdivide_edges(bm,edges=E,cuts=1);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3],quad_method='BEAUTY',ngon_method='BEAUTY')
  for g in r['geom_inner']:
   if isinstance(g,bmesh.types.BMVert):g.co=t.find_nearest(g.co)[0]
  bm.to_mesh(o.data);bm.free()
high,low=[],[]
for i,n in enumerate(NAMES):
 me=bpy.data.meshes.new(n+'_high');me.from_pydata((z[n+'_v']*K).tolist(),[],z[n+'_q'].tolist());me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));h=bpy.data.objects.new(n+'_high',me);sc.collection.objects.link(h);h.location.x=i*10
 lo=bpy.data.meshes.new(n);lo.from_pydata((z[n+'_plain_v']*K).tolist(),[],z[n+'_plain_q'].tolist());o=bpy.data.objects.new(n,lo);o.location.x=i*10;sc.collection.objects.link(o);shrink(o,AIM[n][0]);bend(o,me);o.data.uv_layers.new(name='UVMap');high.append(h);low.append(o)
only(*low);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(70),island_margin=.0035,area_weight=.3,correct_aspect=False,scale_to_bounds=False)
bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(margin=.0035,rotate=True);bpy.ops.object.mode_set(mode='OBJECT')
out={}
for n,o in zip(NAMES,low):
 q=o
 for l in range(4):
  if l:q=o.copy();q.data=o.data.copy();sc.collection.objects.link(q);shrink(q,AIM[n][l])
  me=q.data;me.calc_loop_triangles();T=np.array([t.vertices for t in me.loop_triangles]);L=np.array([t.loops for t in me.loop_triangles]);uv=np.zeros(len(me.loops)*2,'f');me.uv_layers[0].data.foreach_get('uv',uv);V=np.zeros(len(me.vertices)*3,'f');me.vertices.foreach_get('co',V)
  out[f'{n}{l}_v'],out[f'{n}{l}_t'],out[f'{n}{l}_uv']=V.reshape(-1,3)/K,T,uv.reshape(-1,2)[L];print('LOW',n,l,len(T),flush=True)
  if l:bpy.data.objects.remove(q)
np.savez(D/'art/plugs_low.npz',**out)
exec(compile((D/'edges.py').read_bytes(),'edges.py','exec'))
for o in low:o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));split_edges(o.data);apply(o,'WEIGHTED_NORMAL',keep_sharp=True,weight=60)
img=bpy.data.images.new('bake',N,N,float_buffer=True,alpha=True,is_data=True);m=bpy.data.materials.new('low');m.use_nodes=True;t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=img;m.node_tree.nodes.active=t
for o in low:o.data.materials.append(m)
e=bpy.data.materials.new('high');e.use_nodes=True;g=e.node_tree;g.nodes.clear();a=g.nodes.new('ShaderNodeOutputMaterial');b=g.nodes.new('ShaderNodeEmission');c=g.nodes.new('ShaderNodeNewGeometry');g.links.new(c.outputs['Position'],b.inputs[0]);g.links.new(b.outputs[0],a.inputs[0])
for h in high:h.data.materials.append(e)
def bake(kind,samples=1,**q):
 sc.cycles.samples=samples;img.pixels.foreach_set(np.zeros(N*N*4,'f'))
 for i,(h,o) in enumerate(zip(high,low)):only(h,o);bpy.ops.object.bake(type=kind,use_selected_to_active=True,cage_extrusion=.045,max_ray_distance=.12,margin=10,margin_type='EXTEND',use_clear=not i,**q)
 a=np.zeros(N*N*4,'f');img.pixels.foreach_get(a);print('BAKED',kind,q,flush=True);return a.reshape(N,N,4)[::-1,:,:3].copy()
np.savez(D/'art/plugs_bake.npz',normal=bake('NORMAL',4,normal_space='TANGENT').astype('f2'),solid=bake('NORMAL',1,normal_space='OBJECT').astype('f2'),place=bake('EMIT').astype('f'),ao=bake('AO',64)[...,0].astype('f2'))
