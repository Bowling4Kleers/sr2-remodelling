"""Enamelled kidney dish, 237 x 124 x 37 mm, pressed from one sheet with a rolled rim. Long axis along y, bay toward +x (as the original lies).
One closed piece: profile (inward distance d, height z) lofted round a smooth bean outline. Every level keeps a subset of the same columns and rows."""
# (a, b): a along the dish, b across it, bay at low b. Arcs only: full round ends, and the inner side one broad curve (radius 127 mm, 24 mm deep).
def arc(c,r,a0,a1,n=400):t=np.radians(np.linspace(a0,a1,n));return np.stack([c[0]+r*np.cos(t),c[1]+r*np.sin(t)],1)
BACK=np.vstack([arc((0,-61),130,90,32.23),arc((63.5,-21),55,32.23,0)[1:]])   # back middle -> end
FRONT=np.vstack([arc((84.5,-21),34,0,-121.72),arc((0,-157.75),126.75,58.28,90)[1:]]) # end -> middle of the bay
Q=44 # fine samples per quarter
def even(S):
 s=np.concatenate([[0],np.linalg.norm(np.diff(S,axis=0),axis=1).cumsum()]);t=np.linspace(0,s[-1],Q+1);return np.stack([np.interp(t,s,S[:,0]),np.interp(t,s,S[:,1])],1)
M_=np.array((-1,1))
# quarters, counterclockwise once turned: back middle -> one end, end -> bay middle, bay middle -> other end, other end -> back middle
quarters=[even(BACK*M_),even(FRONT*M_),even(FRONT[::-1]),even(BACK[::-1])]
L=np.vstack([q[:-1] for q in quarters]);L=np.vstack([L,L[:1]])
L=L-np.array((0.,7.))
XY=np.stack([-L[:,1],L[:,0]],1) # turned a quarter: long axis along y, bay toward +x
if (XY[:-1,0]*XY[1:,1]-XY[1:,0]*XY[:-1,1]).sum()<0:raise SystemExit('outline runs clockwise')
# profile, from the underside outward, up the wall, round the rim and down inside
PROF=[(31,1.4),(29.3,0),(27.2,0),(21.3,1.5),(16.9,6.4),(3.45,32.7),(2.25,32.5),(.3,33.6),(.3,35.9),(2.25,37),(4.2,35.9),(4.45,33.4),(16.7,9.8),(20.8,4.95),(27.3,3.4)] # 5..11: the rolled bead, 4.5 mm
ROWS=[[0,2,3,4,5,7,8,9,10,11,12,13,14],[0,1,3,4,5,6,7,8,9,10,11,12,13,14],[0,2,4,5,7,9,11,12,14],[2,7,9,14]]
def arc_cols(i,n1,n2):
 "closest levels: equal pieces on each of the two arcs of a quarter (n1 on the first arc met, n2 on the second)"
 q=quarters[i];d=np.concatenate([[0],np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()]);first=[BACK,FRONT,FRONT[::-1],BACK[::-1]][i]
 ln=lambda S:np.linalg.norm(np.diff(S,axis=0),axis=1).sum();k=400 if i<3 else len(BACK)-400+1;at=int(np.argmin(np.abs(d-ln(first[:k]))))
 return np.unique(np.rint(np.concatenate([np.linspace(0,at,n1+1),np.linspace(at,Q,n2+1)])).astype(int))
def model():
 n=((12,15,15,12),(6,7,7,6),(4,4,4,4),(3,3,3,3))[lod];rows=ROWS[lod]
 rings=np.array([np.column_stack([inset(XY,d) if d else XY,np.full(len(XY),z)]) for d,z in PROF])
 with part('bowl'):
  ends_low=[];ends_top=[]
  for i in range(4):
   P=rings[:,i*Q:i*Q+Q+1]
   if lod>1 and i in(1,2): # far away the bay must stay a shallow curve: points on it are fixed
    t=(((108,-43),(80,-54.8),(38,-36.8)),((101.5,-50.4),(72,-53.5),(38,-36.8)))[lod-2]
    k=[int(np.argmin(np.hypot(np.abs(quarters[i][:,0])-u,quarters[i][:,1]-v))) for u,v in t];c=np.array(sorted({0,Q,*k}))
   elif lod>1:m=(4,3)[lod-2];c=arc_cols(i,m-1,1) if i==0 else arc_cols(i,1,m-1)
   else:n1,n2=(((8,4),(10,5),(5,10),(4,8)),((4,2),(5,2),(2,5),(2,4)))[lod][i];c=arc_cols(i,n1,n2)
   if lod>1: # so few corners cut far inside the curve: move them out by part of what the straight pieces lose
    P=P.copy();full=XY[i*Q:i*Q+Q+1]
    def sag(a,b):
     d=full[b]-full[a];e=full[a:b+1]-full[a];t=np.clip(e@d/(d@d),0,1);return np.linalg.norm(e-t[:,None]*d,axis=1).max()
    for u,v,z in zip(c,c[1:],c[2:]):
     t=full[min(v+1,Q)]-full[v-1];out=np.array((t[1],-t[0]))/np.linalg.norm(t)
     if (full[(u+v)//2]-(full[u]+full[v])/2)@out>0:P[:,v,:2]+=out*.35*(sag(u,v)+sag(v,z))/2
   sheet(f'side{i}','enamel',P,even=True,rows=rows,cols=c)
   # one surface: the scans run on from quarter to quarter
   ln=[np.linalg.norm(np.diff(rings[:,k*Q:k*Q+Q+1],axis=1),axis=2).sum(1).mean() for k in range(4)] # as wide as the piece is on the sheet: the mean of its rows, not the outline
   isl[f'bowl/side{i}'].update(root='bowl/side',at=(float(sum(ln[:i])),0.),span=(float(sum(ln)),110.))
   ends_low+=list(P[rows[0],c[:-1]]);ends_top+=list(P[rows[-1],c[:-1]])
  # floor and underside: flat faces placed on the sheet by the full ring, so far levels wear the same paint spot
  from mathutils import Vector
  for name,pts,row in(('under',ends_low,0),('floor',ends_top,-1)):
   pts=np.array(pts);full=rings[rows[row],:,:2][:,::-1];lo_=full.min(0);key=island(name,*(full.max(0)-lo_),'enamel','u',1.,M0)
   tri=tessellate_polygon([[Vector((q[0],q[1],0)) for q in pts]]);add(pts,[tuple(t) for t in tri],pts[:,:2][:,::-1]-lo_,key)
