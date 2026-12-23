from mathutils.geometry import tessellate_polygon
skin='Panel';zinc='Steel'
def inset(p,b):
 # Mitred offset of a counter-clockwise outline.
 if not b:return list(p)
 out=[]
 for i in range(len(p)):
  o,c,n=[V((*p[k],0)) for k in (i-1,i,(i+1)%len(p))]
  d=(c-o).normalized();e=(n-c).normalized()
  s=V((-d.y,d.x,0));t=V((-e.y,e.x,0))
  m=(s+t)/max(.35,1+s.dot(t));q=c+m*b;out.append((q.x,q.y))
 return out
def path(*a,b=0):
 if a[0]=='P':return inset(a[1],b)
 x,z,w,h,r=a
 if h==w and r>=w*.5:
  N=[24,14,8,6][lod] if w>=17 else [16,10,6,6][lod] if w>5 else [8,6,4,4][lod]
  return [(x+(r-b)*cos(j*2*pi/N),z+(r-b)*sin(j*2*pi/N)) for j in range(N)]
 return [(x+u,z+t) for u,t in loop(w-2*b,h-2*b,max(.04,r-b),min((5,3,1,0)[lod],5 if r>10 else 4 if r>4 else 3 if r>.9 else 1))]
def limit(h,lip):return min(lip,h[2] if len(h)>2 else lip) if h[0]=='P' else min(lip,min(h[2:4])*.13)
def cut(mat,y,outside,rim,holes,d,lip,floors={}):
 # Flat face around through openings. Winding comes from the local outline, so
 # it stays outward when the parent is rotated.
 cuts=[path(*q) for q in holes]
 loops=[list(outside)]+[q[::-1] for q in cuts]
 index=[list(rim)]+[[point((x,y,z)) for x,z in p] for p in loops[1:]]
 flat=sum(index,[]);pts=sum(loops,[])
 for tri in tessellate_polygon([[V((x,z,0)) for x,z in p] for p in loops]):
  (ax,az),(bx,bz),(cx,cz)=[pts[i] for i in tri]
  area=(bx-ax)*(cz-az)-(bz-az)*(cx-ax)
  a,b,c=[flat[i] for i in tri]
  if abs(area)>1e-7:face([a,b,c] if area>0 else [c,b,a],mat)
 for j,h in enumerate(holes):
  idx=index[j+1];q=limit(h,lip);deep,sub,floor,taper=(list(floors[j])+[mat,1])[:4] if j in floors and len(floors[j])==2 else floors.get(j,(d,None,mat,1))
  steps=([(q,q)] if q else [])+[(deep,q)];run=0
  for l,b in steps:
   p=path(*h,b=b)
   if taper!=1 and l==deep:
    mx=sum(k[0] for k in p)/len(p);mz=sum(k[1] for k in p)/len(p);p=[(mx+(k[0]-mx)*taper,mz+(k[1]-mz)*taper) for k in p]
   last=[point((x,y+l,z)) for x,z in p[::-1]]
   run=stitch(last,idx,floor if taper!=1 else mat,run);idx=last
  if sub is not None:cut(floor,y+deep,p,idx[::-1],sub,max(.5,d-deep),lip)
def sheet(mat,y,outline,holes,d=3,lip=.6,floors={},crown=None):
 # Face with openings, folded hole walls and an outside return.
 # floors={hole:(depth,[openings])} closes a hole with a welded recessed face.
 q=limit(outline,lip)
 crown=crown or ([(0,q),(q,0),(d,0)] if q else [(0,0),(d,0)])
 first=path(*outline,b=crown[0][1]);rim=[point((x,y,z)) for x,z in first]
 idx=rim;run=0
 for l,b in crown[1:]:
  last=[point((x,y+l,z)) for x,z in path(*outline,b=b)]
  run=stitch(last,idx,mat,run);idx=last
 cut(mat,y,first,rim,holes,d,lip,floors)
