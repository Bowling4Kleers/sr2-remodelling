from pathlib import Path
import sys,bpy,json,numpy as np
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
args=sys.argv[sys.argv.index('--')+1:];CLAY='clay' in args
exec(compile((D/'build.py').read_bytes(),'build.py','exec'))
exec(compile((D/'lead.py').read_bytes(),'lead.py','exec'))
TINT={'Ink':(.004,.004,.004),'Shell':(.08,.08,.085),'Keys':(.5,.48,.42),'Tray':(.08,.08,.085),'Parts':(.2,.2,.2),'Metal':(.6,.6,.58),'Cord':(.09,.09,.095),'Plug':(.05,.35,.22)}
def material(name):
 m=bpy.data.materials.new(name+f'_LOD{lod}');m.use_nodes=True;nd=m.node_tree.nodes;ln=m.node_tree.links.new;bs=nd['Principled BSDF']
 if CLAY:
  bs.inputs[0].default_value=(*(TINT[name] if name=='Ink' else (.45,.45,.45)),1);bs.inputs['Roughness'].default_value=.45 if name!='Ink' else .9;return m
 for j,kind in enumerate(['BaseColor','NormalGL','ORM']):
  t=nd.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(D/'game/textures'/f'{name}_LOD{lod}_{kind}.png'),check_existing=True)
  if j:t.image.colorspace_settings.name='Non-Color'
  if j==0:ln(t.outputs[0],bs.inputs['Base Color'])
  if j==1:n=nd.new('ShaderNodeNormalMap');ln(t.outputs[0],n.inputs[1]);ln(n.outputs[0],bs.inputs['Normal'])
  if j==2:
   s=nd.new('ShaderNodeSeparateColor');ln(t.outputs[0],s.inputs[0]);ln(s.outputs[1],bs.inputs['Roughness']);ln(s.outputs[2],bs.inputs['Metallic'])
   g=bpy.data.node_groups.get('glTF Material Output') or bpy.data.node_groups.new('glTF Material Output','ShaderNodeTree')
   if not g.interface.items_tree:g.interface.new_socket(name='Occlusion',in_out='INPUT',socket_type='NodeSocketFloat')
   a=nd.new('ShaderNodeGroup');a.node_tree=g;ln(s.outputs[0],a.inputs[0])
 return m
def mesh(name,scale):
 """Weld positions, keep the given normals, shade the rest by angle."""
 V=np.concatenate(G.v)*scale;N=np.concatenate(G.n);key=np.round(V/2e-6).astype(np.int64);_,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();F=[];U=[];M=[];C=[]
 for f,u,m in zip(G.f,G.uv,G.m):
  g=[inv[i] for i in f];keep=[i for i in range(len(g)) if g[i]!=g[i-1]]
  if len({g[i] for i in keep})<3 or len({g[i] for i in keep})<len(keep):continue
  a=V[[f[i] for i in keep]];ar=np.linalg.norm(sum(np.cross(a[i]-a[0],a[i+1]-a[0]) for i in range(1,len(a)-1)))
  if ar<2e-12:continue
  if m=='Ink':n_=sum(np.cross(a[i]-a[0],a[i+1]-a[0]) for i in range(1,len(a)-1));k_=int(np.abs(n_).argmax());u=dict(zip(keep,np.delete(a,k_,1)/.03)) # dark insides: dust runs on over every wall
  F.append([g[i] for i in keep]);U+=[u[i] for i in keep];M.append(m);C+=[N[f[i]] for i in keep]
 me=bpy.data.meshes.new(name);me.from_pydata(V[first].tolist(),[],F);keys=list(dict.fromkeys(M))
 for k in keys:me.materials.append(material(k))
 me.polygons.foreach_set('material_index',np.array([keys.index(k) for k in M],np.int32));me.uv_layers.new().data.foreach_set('uv',np.asarray(U,'f').ravel());me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.update()
 assert len(me.polygons)==len(F)
 me.set_sharp_from_angle(angle=radians(38));C=np.array(C);auto=np.array([tuple(n.vector) for n in me.corner_normals]);z=np.linalg.norm(C,axis=1)<.5;C[z]=auto[z];me.normals_split_custom_set(C.tolist())
 o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);o.select_set(True);bpy.context.view_layer.objects.active=o
 # wide faces are cut into triangles here so that every program cuts them the same way
 mod=o.modifiers.new('T','TRIANGULATE');mod.keep_custom_normals=True;mod.min_vertices=4;bpy.ops.object.modifier_apply(modifier='T');return o
def export(name,level,parts,scale):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0;start(level)
 for p in parts:p()
 o=mesh(name,scale);co=np.array([v.co for v in o.data.vertices]);t=len(o.data.polygons);print('  ',sorted(PIECES.get(level,{}).items(),key=lambda a:-a[1]));out=D/('proof' if CLAY else 'game');print(name.upper(),level,t,co.min(0).round(5).tolist(),co.max(0).round(5).tolist(),flush=True)
 if not level and not CLAY:bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/f'{name}.blend'),compress=True)
 bpy.ops.export_scene.gltf(filepath=str(out/f'{name}_LOD{level}.glb'),export_format='GLB',export_tangents=not CLAY,export_animations=False)
 if not CLAY:p=out/f'{name}.json';d=json.loads(p.read_text()) if p.exists() else {};d.setdefault('tris',{})[str(level)]=t;d['bounds']=[co.min(0).tolist(),co.max(0).tolist()] if not level else d.get('bounds');p.write_text(json.dumps(d,indent=1))
SETS={'Mouse':([case,tray,wheel,hub,liner,grommet],.001),'Plug':([plug],.00146),'Lead':([lead],.001)}
for n,(p,s) in SETS.items():
 if n in args:
  for l in [int(a) for a in args if a.isdigit()] or range(4):export(n,l,p,s)
if not CLAY and 'Mouse' in args: # what the finishing checks read
 if len(PIECES)==4:(D/'art/pieces.json').write_text(json.dumps({str(k):sorted(n) for k,n in PIECES.items()}))
 (D/'art/stamps.json').write_text('[]')
 for f in (D/'maps').glob('*_BaseColor.png'):np.save(D/'art'/f.name.replace('_BaseColor.png','_on.npy'),np.ones((64,64),bool)) # every sheet is painted edge to edge
