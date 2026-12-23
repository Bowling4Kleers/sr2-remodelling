"""blender -b --python bake.py   place, direction and shading of every texel of both sheets, from the nearest level."""
import bpy,sys,json
from pathlib import Path
D=Path('.').resolve();bpy.ops.wm.read_factory_settings(use_empty=True)
for f in('kit','shape','mesh'):exec(compile((D/f'{f}.py').read_text(encoding='utf8').replace('Path(__file__).resolve().parent','D'),f+'.py','exec'))
N=4096;sc=bpy.context.scene;sc.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices();sc.cycles.device='GPU'
for d in p.devices:d.use=d.type=='OPTIX'
start(0);chair();pack();dup=lambda n:n[:7] in('caster2','caster3','caster4')
o=build(0,'one',only=lambda n:not dup(n));q=build(0,'rest',only=dup);w=bpy.data.worlds.new('w');sc.world=w;w.light_settings.distance=.11
bpy.ops.mesh.primitive_plane_add(size=4,location=(0,0,-.0005));bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
imgs=[];A=[]
for m in o.data.materials:
 i=bpy.data.images.new(m.name,N,N,float_buffer=True,alpha=True,is_data=True);m.use_nodes=True;g=m.node_tree;t=g.nodes.new('ShaderNodeTexImage');t.image=i;g.nodes.active=t;g.nodes.remove(g.nodes['Principled BSDF']);e=g.nodes.new('ShaderNodeEmission');c=g.nodes.new('ShaderNodeNewGeometry');g.links.new(e.outputs[0],g.nodes['Material Output'].inputs[0]);imgs.append(i);A.append((g,e,c))
def bake(what,kind='EMIT',n=1):
 for g,e,c in A:g.links.new(c.outputs[what],e.inputs[0])
 sc.cycles.samples=n
 for i in imgs:i.pixels.foreach_set(np.zeros(N*N*4,'f'))
 bpy.ops.object.bake(type=kind,margin=5,margin_type='EXTEND',use_clear=False);r=[]
 for i in imgs:a=np.zeros(N*N*4,'f');i.pixels.foreach_get(a);r.append(a.reshape(N,N,4)[::-1])
 print('BAKED',what,kind,flush=True);return r
P=bake('Position');K=bake('Normal');O_=bake('Position','AO',48)
for j,m in enumerate(('Frame','Vinyl')):np.save(D/f'art/{m}_place.npy',(P[j][...,:3]*1000).astype('f'));np.save(D/f'art/{m}_dir.npy',K[j][...,:3].astype('f2'));np.save(D/f'art/{m}_ao.npy',O_[j][...,0].astype('f2'));np.save(D/f'art/{m}_on.npy',P[j][...,3]>.5)
