import bpy,math,json,sys
from mathutils import Vector as V, Matrix as M
from math import cos,sin,pi,radians,atan2,sqrt
from pathlib import Path
from contextlib import contextmanager
D=Path(__file__).resolve().parent
letters=json.loads((D/'legends.json').read_text())
X='Ink';C='Carbon';B='Bisque';P='Putty';T='Trim';F='File';L='Linen';A='Mica';U='Vinyl';K='Folder'
def start(level):
 global lod,hi,mid,near,v,f,m,uv,frame,sections,arc
 lod=level;hi=level==0;mid=level<2;near=level<3;arc=[5,3,1,0][lod]
 v=[];f=[];m=[];uv=[];frame=M.Identity(4);sections={}
def part(label):sections[len(v)]=label
@contextmanager
def at(pos=(0,0,0),yaw=0,tilt=0,s=(1,1,1),roll=0):
 global frame
 old=frame
 frame=frame@M.Translation(pos)@M.Rotation(radians(yaw),4,'Z')@M.Rotation(radians(tilt),4,'X')@M.Rotation(radians(roll),4,'Y')@M.Diagonal((*s,1))
 yield
 frame=old
def point(p):v.append(frame@V(p));return len(v)-1
def face(ids,mat,special=None):
 ids=tuple(ids)
 if not special:
  a,b,c=[v[i] for i in ids[:3]]
  n=(b-a).cross(c-a).normalized()
  if abs(n.z)>.95:t=V((1,0,0))
  else:t=V((0,0,1)).cross(n).normalized()
  t=(t-n*n.dot(t)).normalized()
  q=n.cross(t)
  size=GRAIN.get(mat,164)
  special=[(t.dot(v[i])/size,q.dot(v[i])/size) for i in ids]
  if mat in ('Panel','Steel') and abs(n.y)>.9:
   special=[(.5+v[i].x/336*(1 if mat=='Panel' else -1),v[i].z/672) for i in ids]
  elif mat=='Shell' and abs(n.x)>.9:special=[(.5+v[i].y/672,v[i].z/672) for i in ids]
  elif mat in ('Steel','Panel','Shell'):mat={'Steel':'Trim','Panel':'Putty','Shell':'Putty'}[mat]
 if frame.to_3x3().determinant()<0:ids=ids[::-1];special=special[::-1]
 f.append(ids);m.append(mat);uv.extend(special)
def loop(w,h,r=0,n=None):
 n=arc if n is None else n
 if not r or not n:return [(w/2,h/2),(-w/2,h/2),(-w/2,-h/2),(w/2,-h/2)]
 r=min(w*.499,h*.499,r)
 return [(i*(w/2-r)+r*cos((k+j/n)*pi/2),l*(h/2-r)+r*sin((k+j/n)*pi/2)) for k,(i,l) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for j in range(n+1)]
GRAIN={'Linen':370,'Trim':168,'File':168,'Mica':540,'Vinyl':165,'Bisque':285,'Putty':336,'Carbon':168,'Ink':168,'Folder':260,'Rose':84,'Signal':84,'Pilot':84,'Drive':84,'Indigo':84,'Brass':42,'Shield':168}
GRAIN={k:a/1.46 for k,a in GRAIN.items()}
def stitch(r,s,mat,v0=0.):
 assert len(r)==len(s)
 n=len(r)
 run=[(v[r[j]]-v[r[j-1]]).length for j in range(n)]
 curved=n>=10 and sum(run)/n<8
 fine={'Steel':'Trim','Panel':'Putty','Shell':'Putty'}.get(mat,mat)
 size=GRAIN.get(fine,164);u=0
 deep=sum((v[s[j]]-v[r[j]]).length for j in range(n))/n
 # A dish or washer narrows too fast to unroll: a strip as long on its small ring as on its big one is stretched. Lay it out from its face instead.
 other=sum((v[s[j]]-v[s[j-1]]).length for j in range(n));dish=curved and deep>.3 and not .7<(other+1e-9)/(sum(run)+1e-9)<1.43
 if dish:
  up=sum(((v[r[j]]-v[r[j-1]]).cross(v[s[j]]-v[r[j-1]]) for j in range(n)),V((0,0,0)));k=max(range(3),key=lambda i:abs(up[i]));a_,b_=[i for i in range(3) if i!=k]
  for j in range(n):ids=[r[j-1],r[j],s[j],s[j-1]];face(ids,fine,[(v[i][a_]/size,v[i][b_]/size) for i in ids])
  return v0+deep
 for j in range(n):
  ids=[r[j-1],r[j],s[j],s[j-1]]
  if curved:
   k=(v[ids[1]]-v[ids[0]]).cross(v[ids[2]]-v[ids[0]])
   if k.length<1e-9:k=(v[ids[2]]-v[ids[0]]).cross(v[ids[3]]-v[ids[0]])
   flat=k.length>0 and abs(k.normalized().y)>.9
   if not flat:
    u1=(u+run[j])/size
    face(ids,fine,[(u/size,v0/size),(u1,v0/size),(u1,(v0+deep)/size),(u/size,(v0+deep)/size)])
    u+=run[j];continue
  face(ids,mat);u+=run[j]
 return v0+deep
def rings(rows,mat,caps=True,close=False):
 prev=None;run=0.
 for j,row in enumerate(rows):
  pts=[point(p) for p in row]
  if j:run=stitch(prev,pts,mat if type(mat)==str else mat[j-1],run)
  else:
   first=pts
   if caps:face(first[::-1],mat if type(mat)==str else mat[0])
  prev=pts
 if close:stitch(prev,first,mat if type(mat)==str else mat[-1])
 elif caps:face(prev,mat if type(mat)==str else mat[-1])
def box(mat,pos,dims,r=0,b=0,axis='Z',n=None):
 x,y,z=pos;w,h,d=dims
 if axis=='F':w,h,d=w,d,h
 if axis=='X':w,h,d=h,d,w
 b=min(b,d*.48,w*.32,h*.32) if mid else 0
 if b:r=max(b+.05,r)
 if n==None:n=min(arc,2 if r<8 else arc)
 S=[(-d/2,b),(d/2,b)]
 if b:S[1:1]=[(-d/2+b,0),(d/2-b,0)]
 def tr(u,t,l):
  return (x+u,y+t,z+l) if axis=='Z' else (x+u,y-l,z+t) if axis=='F' else (x+l,y+u,z+t)
 rings([[tr(u,t,l) for u,t in loop(w-2*i,h-2*i,r-i,n)] for l,i in S],mat)
def front(mat,pos,dims,r=0,b=0,n=None):box(mat,pos,dims,r,b,'F',n)
def lathe(mat,pos,profile,n=None,axis='Z',caps=True):
 x,y,z=pos;n=n or [28,16,10,6][lod]
 def tr(u,t,l):
  return (x+u,y+t,z+l) if axis=='Z' else (x+u,y-l,z+t) if axis=='F' else (x+l,y+u,z+t)
 # a closed turned part listed from the top down would come out inside out
 if caps and sum((l1-l0)*(r0*r0+r0*r1+r1*r1) for (l0,r0),(l1,r1) in zip(profile,profile[1:]))<0:profile=profile[::-1]
 rings([[tr(r*cos(2*pi*i/n),r*sin(2*pi*i/n),l) for i in range(n)] for l,r in profile],mat,caps)
def pin(mat,pos,r,h,axis='Z',n=None):
 lathe(mat,pos,[(-h/2,r),(h/2,r)],n,axis)
def screw(x,y,z,r=3,mat=T,hexed=False):
 # Phillips head. The drive is a tapered pocket cut through the crown, not a print.
 if not hi:return
 if hexed:
  rings([[(x+a*cos(i*pi/6),y-l,z+a*sin(i*pi/6)) for i in range(12)] for l,a in [(0,r*1.18),(r*.2,r*1.18)]],mat)
  w=[(x+r*.93*cos(i*pi/3+pi/6),z+r*.93*sin(i*pi/3+pi/6)) for i in range(6)];top=y-r*.72
  prof=[(y-r*.2,w)]
 else:
  w=[(x+r*.7*cos(i*pi/8),z+r*.7*sin(i*pi/8)) for i in range(16)];top=y-r*.44
  prof=[(y+k,[(x+a*cos(i*pi/8),z+a*sin(i*pi/8)) for i in range(16)]) for k,a in [(0,r),(-r*.17,r),(-r*.35,r*.88)]]
 last=None
 for yy,p in prof+[(top,w)]:
  now=[point((a,yy,b)) for a,b in p]
  if last:stitch(last,now,mat)
  last=now
 a,b=r*.13,r*.5
 cross=[(x+i*r,z+j*r) for i,j in [(.5,-.13),(.5,.13),(.13,.13),(.13,.5),(-.13,.5),(-.13,.13),(-.5,.13),(-.5,-.13),(-.13,-.13),(-.13,-.5),(.13,-.5),(.13,-.13)]]
 cut(mat,top,w,last,[('P',cross,0)],r*.42,0,{0:(r*.42,[],X,.55)})
def sweep(mat,path,r,n=None,closed=False,flat=None):
 path=list(map(V,path));rows=[];n=n or [10,7,5,4][lod]
 for j,p in enumerate(path):
  a=path[j-1] if closed or j else p
  b=path[(j+1)%len(path)] if closed or j<len(path)-1 else p
  tangent=((p-a).normalized()+(b-p).normalized()).normalized()
  if not j:
   t=V((1,0,0)) if flat else tangent.orthogonal().normalized()
  t=(t-t.dot(tangent)*tangent).normalized()
  u=tangent.cross(t)
  pts=loop(*flat,n=min(2,arc)) if flat else [(r*cos(2*pi*i/n),r*sin(2*pi*i/n)) for i in range(n)]
  rows.append([p+t*x+u*y for x,y in pts])
 rings(rows,mat,not closed,closed)
def cable(mat,path,r,n=None):
 from mathutils.geometry import interpolate_bezier
 p=list(map(V,path));q=[]
 for j in range(len(p)-1):
  a,b=p[j:j+2];h=(b-a).length*.32
  q.extend(interpolate_bezier(a,a+(b-p[max(j-1,0)]).normalized()*h,b-(p[min(len(p)-1,j+2)]-a).normalized()*h,b,[7,4,3,2][lod])[:-1])
 sweep(mat,q+[p[-1]],r,n)
def decal(mat,x,y,z,w,h,up=False,uvs=(0,0,1,1)):
 a,b,c,d=uvs
 face([point((x+i*w/2,y+j*h/2 if up else y,z if up else z+j*h/2)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],mat,[(a,b),(c,b),(c,d),(a,d)])
# Lit lamps: color, glow, and how the light moves (None is steady). The game reads `light` from the material.
KIND='register' # what the tube shows: register, desktop, or off (dark tube, dark lamp)
LAMPS={'Pilot':((.10, 1.0, .06, 1), .95, None)} # steady green: switched on (the record: Dell M780 round power button with green light)
def material(name):
 mat=bpy.data.materials.new(name+f'_LOD{lod}');mat.use_nodes=True
 nodes=mat.node_tree.nodes;link=mat.node_tree.links.new;bs=nodes.get('Principled BSDF')
 for j,kind in enumerate(['BaseColor','NormalGL','ORM']):
  tex=nodes.new('ShaderNodeTexImage');tex.location=(-820,440-370*j)
  tex.image=bpy.data.images.load(str(D/'game/textures'/f'{"Signal" if name in LAMPS else name}_LOD{lod}_{kind}.png'),check_existing=True)
  if j:tex.image.colorspace_settings.name='Non-Color'
  if not j:
   link(tex.outputs[0],bs.inputs['Base Color'])
  if not j and name in LAMPS:
   col,glow,light=LAMPS[name];glow*=KIND!='off';node=bs.inputs['Base Color'];mat.node_tree.links.remove(node.links[0]);node.default_value=(*[.012+c*.13 for c in col[:3]],1);bs.inputs['Emission Color'].default_value=col;bs.inputs['Emission Strength'].default_value=glow
   if light:mat['light']=light
  if j==1:
   node=nodes.new('ShaderNodeNormalMap');node.location=(-450,30);link(tex.outputs[0],node.inputs[1]);link(node.outputs[0],bs.inputs['Normal'])
  if j==2:
   node=nodes.new('ShaderNodeSeparateColor');node.location=(-450,-300);link(tex.outputs[0],node.inputs[0])
   link(node.outputs[1],bs.inputs['Roughness']);link(node.outputs[2],bs.inputs['Metallic'])
   tree=bpy.data.node_groups.get('glTF Material Output')
   if not tree:
    tree=bpy.data.node_groups.new('glTF Material Output','ShaderNodeTree')
    tree.interface.new_socket(name='Occlusion',in_out='INPUT',socket_type='NodeSocketFloat')
   ao=nodes.new('ShaderNodeGroup');ao.node_tree=tree;ao.location=(-220,-520);link(node.outputs[0],ao.inputs[0])
 lit=D/'game/textures'/f'{name}_{KIND}_LOD{lod}_Emissive.png'
 if lit.is_file(): # the picture on the tube
  tex=nodes.new('ShaderNodeTexImage');tex.location=(-820,-1040);tex.image=bpy.data.images.load(str(lit),check_existing=True);link(tex.outputs[0],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=1.4
 return mat
def mesh(name):
 import numpy as np
 me=bpy.data.meshes.new(name);me.from_pydata([p*.001*1.46 for p in v],[],f);me.update()
 assert not me.validate(verbose=True)
 keys=list(dict.fromkeys(m))
 for key in keys:me.materials.append(material(key))
 me.polygons.foreach_set('material_index',np.asarray([keys.index(k) for k in m],dtype=np.int32))
 me.uv_layers.new().data.foreach_set('uv',np.asarray(uv,'f').ravel())
 me.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
 me.set_sharp_from_angle(angle=radians(39))
 obj=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(obj)
 idx=list(sections)+[len(v)]
 for j,k in enumerate(sections):obj.vertex_groups.new(name=sections[k]).add(list(range(k,idx[j+1])),1,'REPLACE')
 obj.select_set(True);bpy.context.view_layer.objects.active=obj
 return obj
