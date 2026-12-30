"""blender -b --python make.py -- game|clean [levels]   exports game/{NAME}_LOD*.glb with textures inside."""
import bpy,sys,json
from pathlib import Path
D=Path('.').resolve();a=sys.argv[sys.argv.index('--')+1:];OUT=D/'Clean' if 'clean' in a else D
K=Path(__file__).resolve().parent if '__file__' in globals() else Path(sys.argv[sys.argv.index('--python')+1]).resolve().parent;sys.path.insert(0,str(K));import gated;gated.stop(D)
import hashlib;LAID=hashlib.sha1(b''.join(f.read_bytes() for f in(K/'kit.py',K/'steel_file.py',D/'shape.py'))).hexdigest() # what laid the paint out
for f in('kit','shape','mesh'):exec(compile(((K if f!='shape' else D)/f'{f}.py').read_text(encoding='utf8'),f+'.py','exec'))
src=(K/'../Leads/R1/shape.py').read_text(encoding='utf8').splitlines();i=next(k for k,l in enumerate(src) if l.startswith('def material('));j=next(k for k in range(i+1,len(src)) if src[k] and not src[k][0].isspace());code='\n'.join(src[i:j]).replace("D/'game/textures'","OUT/'game/textures'")
def finish(q):
 m=material(q)
 if q in CFG.get('clear',()):
  n=m.node_tree;t=next(x for x in n.nodes if x.type=='TEX_IMAGE' and 'BaseColor' in x.image.name);n.links.new(t.outputs['Alpha'],n.nodes['Principled BSDF'].inputs['Alpha']);m.surface_render_method='BLENDED';m.use_backface_culling=q in CFG.get('one_sided',())

 if q in CFG.get('glow',{}):
  n=m.node_tree;t=n.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(OUT/'game/textures'/f'{q}_LOD{lod}_Glow.png'),check_existing=True);b=n.nodes['Principled BSDF'];n.links.new(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=CFG['glow'][q]
 return m
_f=D/'art/laid.txt'
if _f.exists() and _f.read_text()!=LAID:sys.exit('ERROR not made: kit.py or shape.py changed after the paint was laid out, so it would land in the wrong places. Run shape, bake and paint again.')
info={};NAME=CFG['name']
for l in [int(q) for q in a if q.isdigit()] or range(4):
 bpy.ops.wm.read_factory_settings(use_empty=True);lod=l;exec(code);TABLE=json.loads((D/'art/islands.json').read_text());o=build(l,f'{NAME}_LOD{l}',[finish(q) for q in SHEETS])
 t=sum(len(p.vertices)-2 for p in o.data.polygons);co=np.array([v.co for v in o.data.vertices]);print('MODEL',l,t,co.min(0).round(3),co.max(0).round(3),flush=True);info[l]=t
 (OUT/'game').mkdir(exist_ok=True,parents=True);bpy.ops.export_scene.gltf(filepath=str(OUT/f'game/{NAME}_LOD{l}.glb'),export_format='GLB',export_tangents=True,export_skins=False,export_animations=False)
