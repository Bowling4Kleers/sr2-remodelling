"""blender -b --python make.py -- [clay] [levels]   Builds the levels, writes the chart plan and texel source from level 0."""
from pathlib import Path
import sys,bpy,json,bmesh,numpy as np
from math import radians
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));sys.dont_write_bytecode=True
import form as F,pack
args=sys.argv[sys.argv.index('--')+1:];CLAY='clay' in args;CLEAN='clean' in args
root=D/'Clean' if CLEAN else D
def material(name,l):
 mat=bpy.data.materials.new(f'{name}_LOD{l}');mat.use_nodes=True;nodes=mat.node_tree.nodes;link=mat.node_tree.links.new;bs=nodes.get('Principled BSDF')
 if CLAY:
  c={'Ink':(.01,.01,.01),'Brass':(.5,.36,.14),'Grip':(.2,.2,.2),'Rubber':(.2,.2,.2),'Lens':(.1,.3,.15),'Keys':(.62,.58,.47),'Putty':(.45,.40,.30)}.get(name,(.55,.52,.44));bs.inputs[0].default_value=(*c,1);bs.inputs['Roughness'].default_value=.45;return mat
 for j,kind in enumerate(['BaseColor','NormalGL','ORM']):
  tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(root/'game/textures'/f'{name}_LOD{l}_{kind}.png'),check_existing=True)
  if j:tex.image.colorspace_settings.name='Non-Color'
  if not j:link(tex.outputs[0],bs.inputs['Base Color'])
  if j==1:node=nodes.new('ShaderNodeNormalMap');link(tex.outputs[0],node.inputs[1]);link(node.outputs[0],bs.inputs['Normal'])
  if j==2:
   node=nodes.new('ShaderNodeSeparateColor');link(tex.outputs[0],node.inputs[0]);link(node.outputs[1],bs.inputs['Roughness']);link(node.outputs[2],bs.inputs['Metallic'])
   tree=bpy.data.node_groups.get('glTF Material Output')
   if not tree:tree=bpy.data.node_groups.new('glTF Material Output','ShaderNodeTree');tree.interface.new_socket(name='Occlusion',in_out='INPUT',socket_type='NodeSocketFloat')
   ao=nodes.new('ShaderNodeGroup');ao.node_tree=tree;link(node.outputs[0],ao.inputs[0])
 return mat
def build(l):
 plan=json.loads((D/'art/charts.json').read_text()) if l else None
 F.start(l,plan);F.keyboard()
 if not l:
  plan={}
  for mat,size in F.ATLAS.items():
   R={k:(c[2]-c[0],c[3]-c[1]) for k,c in F.charts.items() if k.startswith(mat+'|')};s,pos=pack.pack(R,size);print('PACK',mat,len(R),round(s,2),'px/mm',flush=True)
   for k,(x,y) in pos.items():plan[k]=dict(s=s/size,x=x/size,y=y/size,u=F.charts[k][0],v=F.charts[k][1],w=R[k][0],h=R[k][1])
  (D/'art/charts.json').write_text(json.dumps(plan))
 names=list(plan);uvs=[]
 for q,k in zip(F.uv,F.ch):
  if k is None:uvs+=q;continue
  if k not in plan:
   k2=[a for a in names if a.split('|')[:2]==k.split('|')[:2]];k2=k2 or [k.split('|')[0]+'|upper|y-'];print('NOCHART',l,k,k2[0]);k=k2[0]
  c=plan[k];uvs+=[(c['x']+min(max(a-c['u'],0),c['w'])*c['s'],c['y']+min(max(b-c['v'],0),c['h'])*c['s']) for a,b in q]
 me=bpy.data.meshes.new('Keyboard');me.from_pydata([p*.001 for p in F.v],[],F.f);me.update()
 keys=list(dict.fromkeys(F.m))
 for k in keys:me.materials.append(material(k,l))
 me.polygons.foreach_set('material_index',np.asarray([keys.index(k) for k in F.m],np.int32));me.uv_layers.new().data.foreach_set('uv',np.asarray(uvs,'f').ravel())
 at=me.attributes.new('chart','INT','FACE');at.data.foreach_set('value',np.asarray([names.index(k) if k in plan else -1 for k in F.ch],np.int32))
 assert not me.validate(verbose=True)
 o=bpy.data.objects.new('Keyboard',me);bpy.context.scene.collection.objects.link(o);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-6)
 bad=[q for q in bm.faces if q.calc_area()<1e-13];bmesh.ops.delete(bm,geom=bad,context='FACES_ONLY');bmesh.ops.triangulate(bm,faces=[q for q in bm.faces if len(q.verts)>4])
 if l<2: # flat panels with many openings: no corner may gather a fan of more than 14 triangles
  cl=bm.faces.layers.int['chart']
  def turnable(e,x):
   if len(e.link_faces)!=2 or any(len(f.verts)!=3 for f in e.link_faces):return
   f,g=e.link_faces
   if f.normal.dot(g.normal)<.999999 or f[cl]!=g[cl] or f.material_index!=g.material_index:return
   a,b=[next(w for w in q.verts if w not in e.verts) for q in(f,g)];y=e.other_vert(x);n=f.normal
   if min(((b.co-a.co).cross(x.co-a.co)).dot(n)*((b.co-a.co).cross(y.co-a.co)).dot(n),0)>-1e-14 or min(q.calc_area() for q in(f,g))<1e-13:return
   if (b.co-a.co).cross(x.co-a.co).length/(b.co-a.co).length<2e-4 or (b.co-a.co).cross(y.co-a.co).length/(b.co-a.co).length<2e-4 or any(b in q.verts for q in a.link_edges):return
   return max(len(a.link_faces),len(b.link_faces))
  if l: # the deck between the wells: even the triangles out first
   flat=[e for e in bm.edges if len(e.link_faces)==2 and all(len(f.verts)==3 for f in e.link_faces) and e.link_faces[0][cl]==e.link_faces[1][cl] and e.link_faces[0].material_index==e.link_faces[1].material_index and e.link_faces[0].normal.dot(e.link_faces[1].normal)>.999999]
   bmesh.ops.beautify_fill(bm,faces=list({f for e in flat for f in e.link_faces}),edges=flat,use_restrict_tag=False,method='ANGLE')
  for _ in range(400):
   bm.verts.ensure_lookup_table();x=max(bm.verts,key=lambda w:(len(w.link_faces) if not w.tag else 0))
   if x.tag or len(x.link_faces)<15:break
   c=[(t,e.index,e) for e in x.link_edges for t in [turnable(e,x)] if t is not None and t<(12 if not l else 15)]
   if not c or bmesh.utils.edge_rotate(min(c,key=lambda q:q[:2])[2],True) is None:x.tag=True
 bm.to_mesh(me);bm.free();me.update();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=radians((42,42,47,60)[l]))
 bpy.context.view_layer.objects.active=o;o.select_set(True);mod=o.modifiers.new('Flat','WEIGHTED_NORMAL');mod.keep_sharp=True;mod.weight=60;bpy.ops.object.modifier_apply(modifier='Flat')
 return o,names
def source(o,names):
 """Everything the painter needs: triangles with uv, position, normal and chart."""
 me=o.data;me.calc_loop_triangles();n=len(me.loop_triangles);lo=np.zeros(3*n,np.int32);me.loop_triangles.foreach_get('loops',lo);ve=np.zeros(3*n,np.int32);me.loop_triangles.foreach_get('vertices',ve);po=np.zeros(n,np.int32);me.loop_triangles.foreach_get('polygon_index',po)
 co=np.zeros(3*len(me.vertices),'f');me.vertices.foreach_get('co',co);uv=np.zeros(2*len(me.loops),'f');me.uv_layers[0].data.foreach_get('uv',uv);no=np.zeros(3*len(me.loops),'f');me.corner_normals.foreach_get('vector',no)
 ch=np.zeros(len(me.polygons),np.int32);me.attributes['chart'].data.foreach_get('value',ch)
 np.savez(D/'art/texels.npz',uv=uv.reshape(-1,2)[lo].reshape(-1,3,2),p=co.reshape(-1,3)[ve].reshape(-1,3,3)*1000,n=no.reshape(-1,3)[lo].reshape(-1,3,3),chart=ch[po],names=np.array(names))
def bake(o):
 """Occlusion of the assembled keyboard, 14 mm reach, for grime placement and the occlusion maps."""
 sc=bpy.context.scene;sc.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 sc.cycles.device='GPU';sc.cycles.samples=48;sc.world=sc.world or bpy.data.worlds.new('W');sc.world.light_settings.distance=.014;out={}
 for s in o.material_slots:
  k=s.material.name.split('_')[0];im=bpy.data.images.new('ao_'+k,*([2048]*2 if k in F.ATLAS else [16]*2),float_buffer=False);im.colorspace_settings.name='Non-Color';t=s.material.node_tree.nodes.new('ShaderNodeTexImage');t.image=im;s.material.node_tree.nodes.active=t;t.select=True;out[k]=im
 bpy.ops.object.bake(type='AO',margin=8)
 for k in F.ATLAS:out[k].filepath_raw=str(D/f'art/ao_{k}.png');out[k].file_format='PNG';out[k].save()
out=D/'proof' if CLAY else root/'game';out.mkdir(exist_ok=True,parents=True);info={'tris':{},'parts':{}}
for l in ([int(a) for a in args if a.isdigit()] or range(4)):
 bpy.ops.wm.read_factory_settings(use_empty=True);o,names=build(l);tris=sum(len(p.vertices)-2 for p in o.data.polygons);co=[x.co for x in o.data.vertices];b=[[round(fn(c[i] for c in co),5) for i in range(3)] for fn in (min,max)]
 print('KEYBOARD',l,tris,b,flush=True);info['tris'][str(l)]=tris;q=info['parts'][str(l)]={}
 for i,m,t in zip(F.f,F.m,F.tags):
  k='key '+m.lower() if t[:1]=='k' and t[1:2].isdigit() else m if m!='Case' else 'case '+''.join(a for a in t if a.isalpha());q[k]=q.get(k,0)+len(i)-2
 print('PARTS',l,q,flush=True)
 if CLAY: # names for pieces_check: every key, bump, leg and screw on its own, the other loose parts by what they are
  g=D/'art/pieces.json';have=json.loads(g.read_text()) if g.exists() else {}
  have[str(l)]=sorted({t if t[:1]=='k' or t[:3]=='leg' or t[:5]=='screw' else {'Case':'case','Grip':'feet','Rubber':'feet','Lens':'lamps','Cord':'lead'}[a] for a,t in zip(F.m,F.tags) if t[:1]=='k' or t[:3]=='leg' or t[:5]=='screw' or a in('Case','Grip','Rubber','Lens','Cord')});g.write_text(json.dumps(have))
 if not l:info['bounds']=b
 if not l and CLAY:source(o,names)
 at=o.data.attributes.get('chart');o.data.attributes.remove(at)
 bpy.ops.export_scene.gltf(filepath=str(out/f'Keyboard_LOD{l}.glb'),export_format='GLB',export_tangents=not CLAY,export_skins=False,export_animations=False)
 if not l and CLAY and 'bake' in args:bake(o)
if not CLAY and len(info['tris'])==4:(out/'Keyboard.json').write_text(json.dumps(info,indent=1))
