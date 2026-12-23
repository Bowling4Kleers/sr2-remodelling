"""Fan wheel, five pressed blades on a dished hub. Millimetres, axis along y, outline measured on the old model (angle from the blade's middle line, radius)."""
HX,HZ=-17.5,882.6
LEFT=[(-25,322),(-23,360),(-15.5,450),(-11.8,540),(-11.2,640),(-12.4,715),(-15.8,765),(-18.9,800)]
TIP=[(-18.9,800),(-19.3,828),(-18.0,850),(-15.,861),(-9.5,880),(-2.,900),(8.,907),(17.,906),(22.,899),(25.6,880),(29.2,845),(32.2,805),(33.2,770)]
RIGHT=[(33.2,770),(33.9,700),(34.6,600),(36.4,490),(39.6,395),(43,322)]
def spline(L,m=24):
 "Smooth curve through the points."
 L=np.array(L,float);Q=np.vstack([2*L[0]-L[1],L,2*L[-1]-L[-2]]);o=[]
 for i in range(1,len(Q)-2):
  a,b,c,d=Q[i-1:i+3];t=np.linspace(0,1,m,endpoint=False)[:,None];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
 return np.vstack(o+[L[-1:]])
def xz(q):a=np.radians(q[:,0]);return np.stack([q[:,1]*np.sin(a),q[:,1]*np.cos(a)],1)
OUTLINE=xz(spline(LEFT+TIP[1:]+RIGHT[1:]))
def lift(q,bend=0.):
 "Depth of the sheet: even pitch from the hook side to the other, scooped toward the tip."
 a=np.degrees(np.arctan2(q[:,0],q[:,1]));R=np.hypot(*q.T);u=(a+19)/53;w=np.clip((R-350)/330,0,1);w=w*w*(3-2*w);g=.52+.48*w;return g*(36-57*u)-52*np.clip(u*(1-u),-.12,1)*w+bend*np.clip((R-600)/300,0,1)**2
def blade(k,bend):
 t=radians(72*k);C,S_=cos(t),sin(t);T=[3.2,3.2,4.,5.][lod]
 def put(q,d):y=lift(q,bend)+d;return np.stack([HX+q[:,0]*C+q[:,1]*S_,y,HZ-q[:,0]*S_+q[:,1]*C],1)
 c=thin(np.stack([OUTLINE[:,0],OUTLINE[:,0]*0,OUTLINE[:,1]],1)[:,None],TOL[lod]);O=OUTLINE[c];O=O[::-1] # counter clockwise seen from the front
 RR=[[(395,-17,36),(500,-11,33),(610,-8,31),(710,-8.5,30),(795,-14,29),(862,-9.5,22)],[(420,-14,34),(610,-8,31),(790,-13,29),(860,-9,21)],[],[]][lod];nr,na=len(RR),(6,4,0,0)[lod] # inner points follow the outline, so the scoop bends evenly
 from mathutils import Vector
 if nr>1:
  G=xz(np.array([(a,r) for r,a0,a1 in RR for a in np.linspace(a0,a1,na)],float));loop_=[j for j in range(na)]+[i*na+na-1 for i in range(1,nr)]+[(nr-1)*na+j for j in range(na-2,-1,-1)]+[i*na for i in range(nr-2,0,-1)]
  n=len(O);tri=tessellate_polygon([[Vector((*q,0)) for q in O],[Vector((*G[i],0)) for i in loop_]]);ids=list(range(n))+[n+i for i in loop_];F_=[tuple(ids[i] for i in t_) for t_ in tri]+[(n+i*na+j,n+i*na+j+1,n+i*na+na+j+1,n+i*na+na+j) for i in range(nr-1) for j in range(na-1)];Q=np.vstack([O,G])
 else:F_=[tuple(t_) for t_ in tessellate_polygon([[Vector((*q,0)) for q in O]])];Q=O
 def ccw(f):q=Q[list(f)];return f if (np.roll(q[:,1],-1)*q[:,0]-np.roll(q[:,0],-1)*q[:,1]).sum()>0 else f[::-1]
 F_=[ccw(f) for f in F_];lo=OUTLINE.min(0);sz=np.ptp(OUTLINE,axis=0)
 for nm,d in(('front',-T/2),('back',T/2)):key=island(nm,sz[0],sz[1],'rust','v',1.,M0);uv=Q-lo;uv=uv if d<0 else np.stack([sz[0]-uv[:,0],uv[:,1]],1);add(put(Q,d),F_ if d<0 else [f[::-1] for f in F_],uv,key)
 E=np.vstack([OUTLINE[::-1],OUTLINE[-1:]]);n=len(c);e=np.concatenate([[0],np.linalg.norm(np.diff(np.vstack([O,O[:1]]),axis=0),axis=1).cumsum()]);full=1e-9+np.linalg.norm(np.diff(E,axis=0),axis=1).sum();m=len(O);cut=3
 for s in range(cut): # the edge strip is cut in three so that its texture stays short
  i0,i1=[int(np.abs(e-full*v/cut).argmin()) for v in(s,s+1)];ii=np.arange(i0,i1+1);key=island(f'edge{s}',full/cut+60,T,'rust','u',1.2,M0);A_=O[ii%m];x=(e[ii]-e[i0])*min(1.,(full/cut+60)/max(e[i1]-e[i0],1))
  w=len(ii);add(np.vstack([put(A_,-T/2),put(A_,T/2)]),[(j,j+1,w+j+1,w+j) for j in range(w-1)],np.stack([np.r_[x,x],np.r_[x*0,x*0+3.2]],1),key)
 return put
def model():
 fy=Fr((HX,0,HZ),(1,0,0),(0,0,1)) # its third direction points forward
 N_=72;th=np.linspace(0,2*pi,N_+1);cs=np.arange(0,N_+1,(1,2,4,8)[lod]);co,si=np.cos(th),np.sin(th);circ=lambda R,h:fy(R*co,R*si,h)
 def disc(nm,rows,s): # each face keeps one flat picture through all levels; the middle is closed, it shows where the boss is gone
  key=island(nm,2*355.,2*355.,'hub','u',1.,M0);k=cs[:-1];m=len(k);v=np.concatenate([circ(R,h)[k] for R,h in rows]);t=np.concatenate([np.stack([355+s*R*co[k],355+R*si[k]],1) for R,h in rows]);add(v,[(i*m+j,i*m+(j+1)%m,i*m+m+(j+1)%m,i*m+m+j) for i in range(len(rows)-1) for j in range(m)]+[tuple(range((len(rows)-1)*m,len(rows)*m))],t,key)
 fr_=[[(351.,33.),(347.,34.5),(338.,34.),(325.,29.),(250.,24.),(100.,21.)],[(350.,33.),(338.,33.5),(325.,29.),(54.,21.)],[(353.,30.)],[(353.,30.)]][lod];re_=[[(351.,-31.),(347.,-32.),(338.,-31.),(325.,-27.),(250.,-22.),(100.,-19.)],[(350.,-31.),(338.,-31.),(325.,-27.),(54.,-19.)],[(353.,-28.)],[(353.,-28.)]][lod]
 with part('hub'):
  disc('front',fr_,1);disc('rear',re_,-1);wl=[re_[0]]+([(354.,-28.5),(355.,-24.),(355.,25.),(354.,30.)] if lod==0 else [(355.,-24.),(355.,25.)] if lod==1 else [])+[fr_[0]]
  sheet('wall','hub',np.array([circ(*q) for q in wl])[:,cs],grain='u',tol=.01,even=True)
 for nm,s,q in(('bossf',1,[(56.5,19.),(56.5,33.),(55.,36.),(50.,38.),(19.,38.),(19.,42.),(17.,43.),(0,43.)]),('bossb',-1,[(56.5,17.),(56.5,21.),(55.,24.5),(50.,26.),(19.,26.),(19.,30.),(17.,31.),(0,31.)])):
  if lod==1:q=[q[0],(56.,q[3][1]-1),(0,q[3][1])]
  with part(nm,3):turn('b','hub',q,fy if s>0 else Fr((HX,0,HZ),(-1,0,0),(0,0,1)),48,tol=.6,dens=1.3)
 for k in range(5):
  with part(f'blade{k}',share='blade'):blade(k,8. if k==3 else 0.)
  for j,a in enumerate((-19.,-1.,17.,35.)):
   t=radians(72*k);q=xz(np.array([(a,376.)]));y=lift(q)[0]
   with part(f'rivet{k}{j}',0,share='rivet'):turn('r','steel',[(9.5,-3.),(9.5,1.2),(8.2,3.6),(5.2,5.6),(0,6.4)],Fr((HX+q[0,0]*cos(t)+q[0,1]*sin(t),y-1.6,HZ-q[0,0]*sin(t)+q[0,1]*cos(t)),(1,0,0),(0,0,1)),12,dens=1.2)
  t=radians(72*k+44)
  for s,nm in((1,'f'),(-1,'b')):
   f=Fr((HX+262*sin(t),-24.6 if s>0 else 22.6,HZ+262*cos(t)),(s,0,0),(0,0,1));f=f.at(0,0,0,17*k+9)
   bolt(f'bolt{nm}{k}',f,af=17.,h=7.,kind='steel',upto=0)
