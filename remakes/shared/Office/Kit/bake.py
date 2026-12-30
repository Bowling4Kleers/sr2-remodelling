"""blender -b --python bake.py   place, direction and shading of every texel of both sheets, from the nearest level."""
import bpy,sys,json
from pathlib import Path
D=Path('.').resolve();bpy.ops.wm.read_factory_settings(use_empty=True)
K=Path(__file__).resolve().parent if '__file__' in globals() else Path(sys.argv[sys.argv.index('--python')+1]).resolve().parent;sys.path.insert(0,str(K));import gated;gated.stop(D)
import hashlib;LAID=hashlib.sha1(b''.join(f.read_bytes() for f in(K/'kit.py',K/'steel_file.py',D/'shape.py'))).hexdigest() # what laid the paint out
for f in('kit','shape','mesh'):exec(compile(((K if f!='shape' else D)/f'{f}.py').read_text(encoding='utf8'),f+'.py','exec'))
sc=bpy.context.scene;sc.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices();sc.cycles.device='GPU'
for d in p.devices:d.use=d.type=='OPTIX'
start(0);model();pack();rep=lambda n:any(n.startswith(q) for q in CFG.get('repeats',[]));later=dict(LATER) if CFG.get('share') else {}
ISL_FIRST={k.split('/')[0]:t['part'] for k,t in isl.items()}
for _s in set(later.values()): # when the first user of a place is left out by the model's own list, the next one is measured for it
 _u=[n for n,*_ in parts if later.get(n)==_s];_f=[n for n,*_ in parts if n==ISL_FIRST.get(_s)]
 if _f and rep(_f[0]):
  _n=next((n for n in _u if not rep(n)),None)
  if _n:later.pop(_n)
dup=lambda n:n in later or rep(n)
o=build(0,'one',only=lambda n:not dup(n));q=build(0,'rest',only=dup) if CFG.get('repeats') or later else None;w=bpy.data.worlds.new('w');sc.world=w;w.light_settings.distance=CFG.get('shade_reach',.11)
_v=np.array([o.matrix_world@v.co for v in o.data.vertices]);_lo,_hi=_v.min(0),_v.max(0) # what the model stands on or hangs from shades it: a floor under it, a wall behind it, a ceiling over it, or nothing
if CFG.get('wall'):bpy.ops.mesh.primitive_plane_add(size=4,location=(0,float(_hi[1])+.0005,0),rotation=(1.5707963,0,0))
elif CFG.get('hang')=='ceiling':bpy.ops.mesh.primitive_plane_add(size=4,location=(0,0,float(_hi[2])+.0005))
elif CFG.get('hang'):bpy.ops.mesh.primitive_plane_add(size=4,location=(0,0,float(_lo[2])-3.))
else:bpy.ops.mesh.primitive_plane_add(size=4,location=(0,0,min(0.,float(_lo[2]))-.0005))
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def ready(o):
 "Gives every sheet of an object an empty picture to bake into."
 global imgs,_nodes
 imgs=[];_nodes=[]
 for m,name in zip(o.data.materials,SHEETS):
  N=SHEETS[name];i=bpy.data.images.new(name,N,N,float_buffer=True,alpha=True,is_data=True);m.use_nodes=True;g=m.node_tree;t=g.nodes.new('ShaderNodeTexImage');t.image=i;g.nodes.active=t;g.nodes.remove(g.nodes['Principled BSDF']);e=g.nodes.new('ShaderNodeEmission');c=g.nodes.new('ShaderNodeNewGeometry');g.links.new(e.outputs[0],g.nodes['Material Output'].inputs[0]);imgs.append(i);_nodes.append((g,e,c))
ready(o)
def bake(what,kind='EMIT',n=1):
 for g,e,c in _nodes:g.links.new(c.outputs[what],e.inputs[0])
 sc.cycles.samples=n
 for i in imgs:i.pixels.foreach_set(np.zeros(i.size[0]**2*4,'f'))
 bpy.ops.object.bake(type=kind,margin=5,margin_type='EXTEND',use_clear=False);r=[]
 for i in imgs:N=i.size[0];a=np.zeros(N*N*4,'f');i.pixels.foreach_get(a);r.append(a.reshape(N,N,4)[::-1])
 print('BAKED',what,kind,flush=True);return r
def shade(n):
 "Shading by what lies close. Glass and clear plastic let the light through: what lies behind them is measured once more with them seen through."
 r=bake('Position','AO',n);C=[k for k in SHEETS if k in CFG.get('clear',())]
 if not C:return r
 back=[]
 for (g,e,c),k in zip(_nodes,SHEETS):
  if k in C:u=next(x for x in g.nodes if x.type=='OUTPUT_MATERIAL').inputs['Surface'];back.append((g,u.links[0].from_socket,u));g.links.new(g.nodes.new('ShaderNodeBsdfTransparent').outputs[0],u)
 t=bake('Position','AO',n)
 for g,a,u in back:g.links.new(a,u)
 return [r[j] if k in C else t[j] for j,k in enumerate(SHEETS)]
_near=bake('Position'),bake('Normal'),shade(48)
_all=[[_near[0][j][...,:3]*1000,_near[1][j][...,:3],_near[2][j][...,0],_near[0][j][...,3]>.5] for j in range(len(SHEETS))]
for m,a in zip(SHEETS,_all):np.save(D/f'art/{m}_near.npy',a[3]) # what the near level itself shows
# Far levels close holes and straighten bends: they show spots the near level never does. Those spots are measured on the far level itself, so print, vents and stains land there too.
for _l in(1,2,3):
 _o=build(_l,f'far{_l}',only=lambda n:not dup(n),known=True)
 if not len(_o.data.polygons):continue
 o.hide_render=True
 if q:q.hide_render=True
 bpy.ops.object.select_all(action='DESELECT');_o.select_set(True);bpy.context.view_layer.objects.active=_o;ready(_o);_far=bake('Position'),bake('Normal'),shade(24)
 for j,a in enumerate(_all):
  _new=(_far[0][j][...,3]>.5)&~a[3]
  a[0][_new]=_far[0][j][...,:3][_new]*1000;a[1][_new]=_far[1][j][...,:3][_new];a[2][_new]=_far[2][j][...,0][_new];a[3]|=_new
 print('FAR',_l,flush=True);_o.hide_render=True
(D/'art/baked_parts.json').unlink(missing_ok=True)
if CFG.get('bake')=='parts':exec(compile((K/'bakeparts.py').read_text(encoding='utf8'),'bakeparts.py','exec'));by_part(_all,dup) # every part by itself, contact only with what is fixed to it
for m,(a,b,c,d) in zip(SHEETS,_all):np.save(D/f'art/{m}_place.npy',a.astype('f'));np.save(D/f'art/{m}_dir.npy',b.astype('f2'));np.save(D/f'art/{m}_ao.npy',c.astype('f2'));np.save(D/f'art/{m}_on.npy',d)
(D/'art/laid.txt').write_text(LAID)
