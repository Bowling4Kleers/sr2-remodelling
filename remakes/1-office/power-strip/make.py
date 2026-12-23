from pathlib import Path
import sys,bpy,json,bmesh
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
sys.dont_write_bytecode=True
for name in ('shape','cutting','edges','leads','strip'):exec(compile((D/f'{name}.py').read_bytes(),name+'.py','exec'))
args=sys.argv[sys.argv.index('--')+1:];CLAY='clay' in args
if CLAY:
 def material(name):
  m=bpy.data.materials.new(name+f'_LOD{lod}');m.use_nodes=True;c={'Ink':(.01,.01,.01),'Carbon':(.03,.03,.03),'Screen':(.02,.03,.05),'Strip':(.62,.60,.54),'Signal':(.1,.6,.2),'Brass':(.7,.5,.2),'File':(.2,.17,.13)}.get(name,(.55,.52,.44))
  m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(*c,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.45;return m
def finish(o):
 me=o.data;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-6)
 bad=[q for q in bm.faces if q.calc_area()<1e-12];bmesh.ops.delete(bm,geom=bad,context='FACES_ONLY');bmesh.ops.triangulate(bm,faces=[q for q in bm.faces if len(q.verts)>4])
 bm.to_mesh(me);bm.free();me.update();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=radians(40 if lod<2 else 80))
 split_edges(me,{i for i,q in enumerate(me.materials) if q.name.startswith('Plug')})
 round_cords(me)
 mod=o.modifiers.new('Flat','WEIGHTED_NORMAL');mod.keep_sharp=True;mod.weight=60;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='Flat')
def round_cords(me):
 """Cords have few sides, so every edge along them is shaded round."""
 cord={i for i,q in enumerate(me.materials) if q.name.startswith('Cord')};bm=bmesh.new();bm.from_mesh(me)
 for e in bm.edges:
  if len(e.link_faces)==2 and all(q.material_index in cord for q in e.link_faces):e.smooth=True
 bm.to_mesh(me);bm.free()
def assemble(b,level,out):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
 start(level);Leads(b);o=mesh('Leads'+b);finish(o)
 tris=sum(len(p.vertices)-2 for p in o.data.polygons);co=[x.co for x in o.data.vertices];lo=[min(c[i] for c in co) for i in range(3)];up=[max(c[i] for c in co) for i in range(3)]
 print('LEADS',b,level,tris,[round(a,3) for a in lo],[round(a,3) for a in up],flush=True)
 bpy.ops.export_scene.gltf(filepath=str(out/f'Leads{b}_LOD{level}.glb'),export_format='GLB',export_tangents=not CLAY,export_skins=False,export_animations=False)
 return tris,[lo,up]
out=D/'proof' if CLAY else D/'game'
for b in [a[1] for a in args if a[0]=='d'] or '1234':
 info={'tris':{},'frame':'office frame of source.json, metres','outlet':K_.R[b]['frames']['outlet'],'grommet':K_.R[b]['frames']['grommet']}
 for level in ([int(a) for a in args if a.isdigit()] or range(4)):
  t,q=assemble(b,level,out);info['tris'][str(level)]=t
  if not level:info['bounds']=q
 if not CLAY and len(info['tris'])==4:(out/f'Leads{b}.json').write_text(json.dumps(info,indent=1))
