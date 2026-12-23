from pathlib import Path
import sys,bpy,json,bmesh
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
for name in ('shape','cutting','printer'):exec(compile((D/f'{name}.py').read_bytes(),name+'.py','exec'))
GRAIN.update(Carbon=84,Ink=168,Nickel=84,Brass=42)
args=sys.argv[sys.argv.index('--')+1:];CLAY='clay' in args
if CLAY:
 def material(name):
  m=bpy.data.materials.new(name+f'_LOD{lod}');m.use_nodes=True;c={'Ink':(.01,.01,.01),'Carbon':(.05,.05,.055),'Detail':(.35,.42,.5),'Paper':(.85,.85,.85),'Brass':(.7,.5,.2),'Nickel':(.4,.4,.42)}.get(name,(.55,.53,.46))
  m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(*c,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.45;return m
def finish(o):
 me=o.data;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=6e-6)
 bad=[f for f in bm.faces if f.calc_area()<1e-11];bmesh.ops.delete(bm,geom=bad,context='FACES_ONLY');bm.normal_update()
 bmesh.ops.dissolve_limit(bm,angle_limit=.004,use_dissolve_boundaries=False,verts=bm.verts[:],edges=bm.edges[:],delimit={'MATERIAL','UV'}) # no triangles spent on flat faces or straight edges
 bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
 bm.to_mesh(me);bm.free();me.update();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=radians(32 if lod<2 else 48))
 mod=o.modifiers.new('Flat','WEIGHTED_NORMAL');mod.keep_sharp=True;mod.weight=60;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='Flat');smooth(me)
def smooth(me):
 """Corners on the moulded skin take the true normal of its curve, so no light bands follow the facets. Bevels and walls keep their own."""
 from mathutils.kdtree import KDTree
 K=KDTree(len(TRUE))
 for i,(p,_) in enumerate(TRUE):K.insert((V(p)-V((0,0,121.02)))*.001,i)
 K.balance();near_={}
 for x in me.vertices:near_[x.index]=[V(TRUE[i][1]).normalized() for _,i,_ in K.find_range(x.co,2e-5)]
 N_=[Vector_.vector.copy() for Vector_ in me.corner_normals];n=0
 for g in me.polygons:
  for l in g.loop_indices:
   for k in near_[me.loops[l].vertex_index]:
    if k.dot(g.normal)>cos(radians(16 if lod<2 else 28)):N_[l]=k;n+=1;break
 me.normals_split_custom_set(N_);print('true normals',n,'of',len(N_))
def assemble(level,out):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
 TRUE.clear();SEAT.clear();start(level);Printer()
 if level==0:Path(__file__).with_name('art').joinpath('seat.json').write_text(json.dumps(dict(least=.00019,marks=[dict(name='moulded letters',normal=[0,*q.REAR],points=SEAT)])))
 for i,p in enumerate(v):v[i]=p-V((0,0,121.02))   # same zero as the original prop
 o=mesh('Printer');finish(o)
 tris=sum(len(p.vertices)-2 for p in o.data.polygons);co=[x.co for x in o.data.vertices];lo=[min(c[i] for c in co) for i in range(3)];up=[max(c[i] for c in co) for i in range(3)]
 print('PRINTER',level,tris,[round(a,4) for a in lo],[round(a,4) for a in up],flush=True)
 if not level and not CLAY and out==D/'game':bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/'Printer.blend'),compress=True)
 bpy.ops.export_scene.gltf(filepath=str(out/f'Printer_LOD{level}.glb'),export_format='GLB',export_tangents=not CLAY,export_skins=False,export_animations=False)
 return tris,[lo,up]
info={'tris':{}};out=D/'proof' if CLAY else D/'game'
for level in ([int(a) for a in args if a.isdigit()] or range(4)):
 t,b=assemble(level,out);info['tris'][str(level)]=t
 if not level:info['bounds']=b
if not CLAY:
 p=out/'Printer.json';old=json.loads(p.read_text()) if p.exists() else {'tris':{}};old['tris'].update(info['tris']);old.update({k:a for k,a in info.items() if k!='tris'});p.write_text(json.dumps(old,indent=1))
if not CLAY: # what the finishing checks read
 import numpy as np
 if len(PIECES)==4:(D/'art/pieces.json').write_text(json.dumps({str(k):sorted(n) for k,n in PIECES.items()}))
 (D/'art/stamps.json').write_text('[]')
 for f in (D/'maps').glob('*_BaseColor.png'):np.save(D/'art'/f.name.replace('_BaseColor.png','_on.npy'),np.ones((64,64),bool)) # every sheet of this model is painted edge to edge
