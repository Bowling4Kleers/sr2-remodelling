"""blender -b --python make.py -- game|clean [levels]   exports game/Chair_LOD*.glb with textures inside."""
import bpy,sys,json
from pathlib import Path
D=Path('.').resolve();a=sys.argv[sys.argv.index('--')+1:];OUT=D/'Clean' if 'clean' in a else D
for f in('kit','shape','mesh'):exec(compile((D/f'{f}.py').read_text(encoding='utf8').replace('Path(__file__).resolve().parent','D'),f+'.py','exec'))
src=(D/'../../Leads/R1/shape.py').read_text(encoding='utf8').splitlines();i=next(k for k,l in enumerate(src) if l.startswith('def material('));j=next(k for k in range(i+1,len(src)) if src[k] and not src[k][0].isspace());code='\n'.join(src[i:j]).replace("D/'game/textures'","OUT/'game/textures'")
info={}
for l in [int(q) for q in a if q.isdigit()] or range(4):
 bpy.ops.wm.read_factory_settings(use_empty=True);lod=l;exec(code);TABLE=json.loads((D/'art/islands.json').read_text());o=build(l,f'Chair_LOD{l}',[material('Frame'),material('Vinyl')])
 t=sum(len(p.vertices)-2 for p in o.data.polygons);co=np.array([v.co for v in o.data.vertices]);print('CHAIR',l,t,co.min(0).round(3),co.max(0).round(3),flush=True);info[l]=t
 (OUT/'game').mkdir(exist_ok=True,parents=True);bpy.ops.export_scene.gltf(filepath=str(OUT/f'game/Chair_LOD{l}.glb'),export_format='GLB',export_tangents=True,export_skins=False,export_animations=False)
