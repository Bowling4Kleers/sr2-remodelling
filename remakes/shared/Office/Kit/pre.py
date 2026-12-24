"""blender -b --python pre.py -- OUT   the model without paint, all four levels, for the checks that need no paint. Run clay.py first."""
import bpy,sys,json,shutil
from pathlib import Path
D=Path('.').resolve();OUT=Path(sys.argv[sys.argv.index('--')+1]);K=Path(sys.argv[sys.argv.index('--python')+1]).resolve().parent
for f in('kit','shape','mesh'):exec(compile(((K if f!='shape' else D)/f'{f}.py').read_text(encoding='utf8'),f+'.py','exec'))
NAME=CFG['name'];(OUT/'game').mkdir(parents=True,exist_ok=True);(OUT/'art').mkdir(exist_ok=True)
for l in range(4):
 bpy.ops.wm.read_factory_settings(use_empty=True);lod=l;TABLE=json.loads((D/'art/islands.json').read_text());o=build(l,f'{NAME}_LOD{l}',[bpy.data.materials.new(q) for q in SHEETS])
 bpy.ops.export_scene.gltf(filepath=str(OUT/f'game/{NAME}_LOD{l}.glb'),export_format='GLB',export_tangents=False,export_skins=False,export_animations=False)
for f in[D/'fit.json',D/'model.json',*D.glob('art/*.json')]:shutil.copy(f,OUT/f.relative_to(D))
print('PRE made',flush=True)
