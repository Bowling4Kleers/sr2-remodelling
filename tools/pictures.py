"""Makes every picture the page needs of one finished model, all from the same camera, and fills in status.json.
 blender -b --factory-startup --python tools/pictures.py -- remakes/GROUP/NAME FOLDER_WITH_THE_FOUR_GLB [options]
   --wall             hangs on a wall: front and side only, no floor
   --views a,b        other angles: front back side top under
   --turn DEG         turns everything first, so that the real front faces the front camera (90, 180 or 270)
   --original FILE    the game's own model as GLB, if you exported it from your copy of the game. Only its pictures are handed in
   --first FILE       an earlier remake as GLB, if there is one
Writes latest_VIEW.webp, lod1_VIEW to lod3_VIEW, wire0_VIEW to wire3_VIEW, and original_VIEW and first_VIEW where given."""
import bpy,json,math,re,struct,sys
from pathlib import Path
from mathutils import Matrix,Vector
R=Path(__file__).resolve().parent.parent;a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];opt={}
for n in('--views','--original','--first','--turn'):
    if n in a:i=a.index(n);opt[n]=a[i+1];del a[i:i+2]
wall='--wall' in a;a=[x for x in a if x!='--wall']
if len(a)!=2:sys.exit(__doc__)
OUT=Path(a[0]).resolve();G=Path(a[1]).resolve();LOD=[]
for l in range(4):
    f=sorted(G.glob(f'*_LOD{l}.glb'))
    if len(f)!=1:sys.exit(f'{G.name} must hold exactly one file ending in _LOD{l}.glb, found {len(f)}')
    LOD.append(f[0])
FROM=dict(front=(-.5,-1,.35),back=(.5,1,.35),side=(1,-.14,.16),top=(-.35,-1,1.6),under=(.3,-.7,-.8))
views=opt['--views'].split(',') if '--views' in opt else ['front','side'] if wall else ['front','back','side']
if set(views)-set(FROM):sys.exit('--views knows only '+', '.join(FROM))
OUT.mkdir(parents=True,exist_ok=True)
def triangles(p):
    with open(p,'rb') as f:h=f.read(20);j=json.loads(f.read(struct.unpack('<I',h[12:16])[0]))
    return sum(j['accessors'][q['indices']]['count']//3 for m in j['meshes'] for q in m['primitives'])
sc=bpy.context.scene
for o in list(sc.objects):bpy.data.objects.remove(o,do_unlink=True)
sc.render.engine='CYCLES';sc.cycles.samples=48;sc.cycles.max_bounces=6;sc.cycles.transparent_max_bounces=16;sc.cycles.use_denoising=True;p=bpy.context.preferences.addons['cycles'].preferences
for k in('OPTIX','CUDA','HIP','ONEAPI','METAL'):
    try:p.compute_device_type=k;p.get_devices()
    except Exception:continue
    if any(d.type==k for d in p.devices):
        for d in p.devices:d.use=d.type==k
        sc.cycles.device='GPU';break
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.world=bpy.data.worlds.new('Studio');sc.world.color=(.16,.166,.18);sc.render.image_settings.file_format='WEBP'
def plain(name,c):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.use_fake_user=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=(*c,1);b.inputs['Roughness'].default_value=.75;return m
wire=plain('Wire',(.62,.63,.66));t=wire.node_tree;w=t.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs[0].default_value=1.1;x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.inputs[6].default_value=(.62,.63,.66,1);x.inputs[7].default_value=(.012,.016,.03,1);t.links.new(w.outputs[0],x.inputs[0]);t.links.new(x.outputs[2],t.nodes['Principled BSDF'].inputs[0])
bpy.ops.mesh.primitive_plane_add(size=400);floor=bpy.context.object;floor.data.materials.append(plain('Slab',(.115,.117,.122)))
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.clip_start=.001;cam.data.clip_end=500
def bring(f):
    was=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(f));new=[o for o in bpy.data.objects if o not in was]
    for o in new:
        if not o.parent:o.matrix_world=Matrix.Rotation(math.radians(float(opt.get('--turn',0))),4,'Z')@o.matrix_world
    bpy.context.view_layer.update();return new
def points(L):return [o.matrix_world@v.co for o in L if o.type=='MESH' for v in o.data.vertices]
def box(q):return Vector([min(v[i] for v in q) for i in range(3)]),Vector([max(v[i] for v in q) for i in range(3)])
S={f'lod{l}':bring(f) for l,f in enumerate(LOD)};S['latest']=S.pop('lod0');lo,hi=box(points(S['latest']));mid=(lo+hi)/2;Q=points(S['latest'])
for n in('original','first'): # stand on the same spot, middle over middle
    if '--'+n in opt:
        S[n]=bring(opt['--'+n]);l,h=box(points(S[n]));d=Vector((mid.x-(l.x+h.x)/2,mid.y-(l.y+h.y)/2,lo.z-l.z))
        for o in S[n]:
            if not o.parent:o.location+=d
        bpy.context.view_layer.update();Q+=points(S[n])
Q=Q[::max(1,len(Q)//40000)];lo,hi=box(Q);mid=(lo+hi)/2;rad=(hi-lo).length/2;k=rad/.42;floor.location.z=lo.z-.00003
def lamp(v,e,x,y,c):
    l=bpy.data.lights.new('L','AREA');l.energy=e*k*k*.5;l.shape='RECTANGLE';l.size=x*k;l.size_y=y*k;l.color=c;o=bpy.data.objects.new('L',l);sc.collection.objects.link(o);o.location=mid+Vector(v).normalized()*1.65*k;o.rotation_euler=(mid-o.location).to_track_quat('-Z','Y').to_euler()
made=[]
for v in views:
    d=Vector(FROM[v]).normalized();r=(-d).to_track_quat('-Z','Y');cam.rotation_euler=r.to_euler();x,y=r@Vector((1,0,0)),r@Vector((0,1,0));s=1 if d.y<0 else -1
    for o in list(sc.objects):
        if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
    if d.z<0:lamp((.36,-.6,-1),60,1.5,1.45,(1,.97,.91));lamp((-.9,-.5,-.3),30,1.1,1.1,(.88,.94,1))
    else:lamp((-.45,-s,1.2),64,1.6,1.6,(1,.95,.88));lamp((1.1,-s*.6,.51),26,1.15,1.4,(.84,.92,1));lamp((.75,s,1.2),55,.9,1.1,(1,.98,.94))
    X=[(q-mid).dot(x) for q in Q];Y=[(q-mid).dot(y) for q in Q];w,h=max(X)-min(X),max(Y)-min(Y);W=900;H=int(min(1125,max(560,W*h/w)));z=max(w*1.12,h*1.12*W/H)
    cam.location=mid+x*(min(X)+max(X))/2+y*(min(Y)+max(Y))/2+d*rad*4;cam.data.ortho_scale=z if W>=H else z*H/W;sc.render.resolution_x,sc.render.resolution_y=W,H
    for tag,who in [(n,n) for n in S]+[(f'wire{l}','latest' if l<1 else f'lod{l}') for l in range(4)]:
        for n,L in S.items():
            for o in L:o.hide_render=n!=who
        over=tag[:4]=='wire';floor.hide_render=wall or over or d.z<0;bpy.context.view_layer.material_override=wire if over else None
        sc.render.image_settings.quality=66 if over else 82;f=OUT/f'{tag}_{v}.webp';sc.render.filepath=str(f);bpy.ops.render.render(write_still=True);made.append(f.name)
f=OUT/'status.json';J=json.loads(f.read_text(encoding='utf8')) if f.is_file() else dict(what=OUT.relative_to(R/'remakes').as_posix() if R/'remakes' in OUT.parents else '',status='fixes',by='',**{'class':''},note='',files='')
J['triangles']=[triangles(q) for q in LOD];J['pictures']=made+[q for q in J.get('pictures',[]) if q not in made and not re.match(r'(original|first|latest|lod\d|wire\d)_',q) and (OUT/q).is_file()]
f.write_text(json.dumps(J,indent=1,ensure_ascii=False)+'\n',encoding='utf8');print(f'{len(made)} pictures written, triangles {J["triangles"]}. Look at every one of them.')
