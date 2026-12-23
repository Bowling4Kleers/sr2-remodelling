from pathlib import Path
import sys,bpy,json,bmesh
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
for name in ('shape','cutting','monitor'):exec(compile((D/f'{name}.py').read_bytes(),name+'.py','exec'))
args=sys.argv[sys.argv.index('--')+1:];CLAY='clay' in args
if CLAY:
 def material(name):
  m=bpy.data.materials.new(name+f'_LOD{lod}');m.use_nodes=True;c={'Ink':(.01,.01,.01),'Carbon':(.03,.03,.03),'Screen':(.02,.03,.05),'Signal':(.1,.6,.2),'Brass':(.7,.5,.2),'File':(.2,.17,.13)}.get(name,(.55,.52,.44))
  m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(*c,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.45;return m
def finish(o):
 """Weld shared borders, give moulded edges a radius, then hold flat faces flat."""
 me=o.data;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5)
 bad=[f for f in bm.faces if f.calc_area()<1e-11];bmesh.ops.delete(bm,geom=bad,context='FACES_ONLY')
 if lod<2:
  key=lambda p:tuple(round(c*1e4) for c in p);at_={}
  for e in bm.verts:at_.setdefault(key(e.co),e)
  def get(p):
   k=key(p)
   for a in (0,-1,1):
    for b in (0,-1,1):
     for c in (0,-1,1):
      if (k[0]+a,k[1]+b,k[2]+c) in at_:return at_[(k[0]+a,k[1]+b,k[2]+c)]
  E=set();miss=0
  for l in soft:
   P3=[get(p*.001*1.46) for p in l]
   for a,b in zip(P3,P3[1:]):
    if a is None or b is None or a is b:miss+=a is not b;continue
    e=bm.edges.get((a,b))
    if e and len(e.link_faces)==2:E.add(e)
    else:miss+=1
  print('SOFT',len(E),'missed',miss)
  bmesh.ops.bevel(bm,geom=list(E),offset=.0036,offset_type='OFFSET',segments=[2,1][lod],profile=.5,affect='EDGES',clamp_overlap=True,material=-1)
 bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1.2e-4) # crumbs the bevel leaves where edges meet
 for e in bm.verts:
  # the bevel overshoots where three sharp edges meet at the box's rear corners; hold it to the wall's own line
  c=e.co/.00146;a=radians(5);y,z=c.y-100,c.z-DESK+190;hy,hz=100+y*cos(a)-z*sin(a),-190+y*sin(a)+z*cos(a)
  if hy>285 and hz>20:
   w=q.Xb(hy)
   if abs(c.x)>w+.05:e.co.x=(w if c.x>0 else -w)*.00146
 bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
 bad=[f for f in bm.faces if f.calc_area()<1e-11];bmesh.ops.delete(bm,geom=bad,context='FACES_ONLY')
 bm.to_mesh(me);bm.free();me.update();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=radians(36))
 mod=o.modifiers.new('Flat','WEIGHTED_NORMAL');mod.keep_sharp=True;mod.weight=60;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='Flat')
def assemble(level,out,kind='register'):
 global KIND;KIND=kind;tag='' if kind=='register' else '_'+kind.title()
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
 start(level);Monitor();o=mesh('Monitor');finish(o)
 tris=sum(len(p.vertices)-2 for p in o.data.polygons);co=[x.co for x in o.data.vertices];lo=[min(c[i] for c in co) for i in range(3)];up=[max(c[i] for c in co) for i in range(3)]
 print('MONITOR',level,tris,[round(a,4) for a in lo],[round(a,4) for a in up],flush=True)
 if not level and not CLAY and out==D/'game' and not tag:bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/'Monitor.blend'),compress=True)
 bpy.ops.export_scene.gltf(filepath=str(out/f'Monitor{tag}_LOD{level}.glb'),export_format='GLB',export_extras=True,export_tangents=not CLAY,export_skins=False,export_animations=False)
 return tris,[lo,up]
info={'tris':{}};out=D/'proof' if CLAY else D/'game'
for level in ([int(a) for a in args if a.isdigit()] or range(4)):
 t,b=assemble(level,out);info['tris'][str(level)]=t
 if not level:info['bounds']=b
 if not CLAY:
  for kind in('desktop','off'):assemble(level,out,kind)
if not CLAY:
 p=out/'Monitor.json';old=json.loads(p.read_text()) if p.exists() else {'tris':{}};old['tris'].update(info['tris']);old.update({k:a for k,a in info.items() if k!='tris'});p.write_text(json.dumps(old,indent=1))
 import numpy as np
 (D/'art/pieces.json').write_text(json.dumps({str(k):sorted(n) for k,n in PIECES.items()}));(D/'art/stamps.json').write_text('[]')
 for f in (D/'maps').glob('*_BaseColor.png'):np.save(D/'art'/f.name.replace('_BaseColor.png','_on.npy').replace('Signal','Pilot'),np.ones((64,64),bool)) # every sheet of this model is painted edge to edge
