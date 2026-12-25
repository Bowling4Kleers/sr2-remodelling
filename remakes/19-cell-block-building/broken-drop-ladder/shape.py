"""Drop ladder torn off a fire escape: two angle-iron rails lying one above the other, one bent whole rung, seven torn stumps; each rail bolted to a box sleeve with a sliding tube and a T-headed lug. Millimetres, z up, floor 0, middle of the box at x 0 and y 0.
Every rail, rung, lean, bend, torn end, sleeve step and lug has the old model's place and size. New: real angle section, hollow tube ends, packing pieces and bolts between rail and sleeve, riveted rung feet, ragged torn ends."""
PIECE=2600
AX=A(.5746,-.8185,0.);AW=A(.8185,.5746,0.) # along the ladder, and across it
def pt(u,v,z):u,v,z=np.broadcast_arrays(np.asarray(u,float),v,z);return u[...,None]*AX+v[...,None]*AW+z[...,None]*A(0,0,1)
def fr(u,v,z,s=1):
 "Place to build in: x along the ladder, z up (s 1) or down (s -1)."
 return Fr(tuple(pt(u,v,z)),tuple(AX),tuple(s*AW))
LOW,TOP=105.,679. # faces of the two rails that carry the rungs
def rail(name,z,s):
 "Angle iron 121 x 31 x 6. s 1: lower rail, flange down; -1: upper rail, flange up."
 q=[(56,0),(56,-6),(-55.5,-6),(-58,-7),(-59,-9.5),(-59,-31),(-65,-31),(-65,-2.5),(-64.2,-.8),(-62.5,0)] if lod<1 else [(56,0),(56,-6),(-59,-6),(-59,-31),(-65,-31),(-65,0)]
 q=np.array([(v,z+s*h) for v,h in q]);q=q[::-1] if s>0 else q;L=np.vstack([q,q[:1]])
 with part(name):
  seg=((-2009.,-199.),(-199.,1611.))
  for i,(a,b) in enumerate(seg):along(f's{i}','zinc',L,[pt(a,0,0),pt(b,0,0)],tuple(AW),caps=False,tol=.5)
  for n,u,d in(('e0',-2009.,-1),('e1',1611.,1)):
   k=q if d>0 else q[::-1];poly(n,'zinc',pt(u,k[:,0],k[:,1]),np.stack([d*k[:,0],k[:,1]],1),dens=1.2)
def box_(w,h,r,n):
 "Closed rounded rectangle without the kit's extra point in the first side."
 q=np.array(ring(w,h,r,n))[:-2];return np.vstack([q,q[:1]])
def tube(name,w,h,a,b,za,zb,ends,vc):
 "Square tube with wall 5, from u a to b, middle height za to zb. ends: how deep one looks in at a and at b, 0 shut."
 r=(7,7,0,0)[lod];O_=box_(w,h,r,(3,2,1,1)[lod]);I_=box_(w-10,h-10,max(r-3,0),(3,2,1,1)[lod]);zc=lambda u:za+(zb-za)*(u-a)/(b-a)
 at=lambda k,u:pt(u,vc+k[:,0],zc(u)+k[:,1])
 with part(name):
  m=(len(O_)-1)//4;j=m//2;O2=np.roll(O_[:-1],-j,0);O2=np.vstack([O2,O2[:1]]) # cut in the middle of the four corners
  for k in range(4):sheet(f't{k}','zinc',np.array([at(O2[k*m:k*m+m+1],a),at(O2[k*m:k*m+m+1],b)]),tol=.01,rows=[0,1],cols=list(range(m+1)))
  for n,u,d,deep in(('a',a,-1,ends[0]),('b',b,1,ends[1])):
   o,i=O_[:-1],I_[:-1];f=np.array([d,1.])
   if d<0:o,i=o[::-1],i[::-1]
   if not deep or lod>1:poly('end'+n,'zinc',at(o,u),o*f,dens=1.);continue
   poly('end'+n,'zinc',at(o,u),o*f,[(at(i,u),i*f)],dens=1.);c=I_ if d<0 else I_[::-1];w_=u-d*deep
   sheet('in'+n,'zinc',np.array([at(c,w_),at(c,u)] if d>0 else [at(c,w_),at(c,u)]),tol=.5,rows=[0,1],dens=.7);poly('back'+n,'zinc',at(i,w_),i*f,dens=.5)
def flat(name,P,dens=1.):
 "Flat face with true lengths in its picture: across the rung and up."
 P=np.asarray(P,float);n=sum(np.cross(P[i]-P[0],P[i+1]-P[0]) for i in range(1,len(P)-1));n=unit(n);n=n*(1 if n@(AX*.8+AW*.6)>0 else -1);y=unit(A(0,0,1)-n*n[2]) if abs(n[2])<.9 else unit(AW-n*(AW@n));x=np.cross(y,n);poly(name,'zinc',P,np.stack([P@x,P@y],1),dens=dens)
SECT=(((-6,-37),(-6,-32)),((6,-37),(1.5,-32)),((14,37),(8.8,37))) # thin angle: lip 12 wide in front, plate 75 wide; front and back points
def rung(name,keys,seed=0):
 "keys: (u, z) of the lip's middle line from the riveted end to the torn end. Seed 0: whole rung with a bend."
 K_=np.array(keys,float);Q=np.array(SECT,float);d=np.sign(K_[-1,1]-K_[0,1]);sec=lambda k:np.stack([pt(k[0]+Q[:,i,0],Q[:,i,1],k[1]) for i in(0,1)],1) # three pairs front, back
 sides=(('lip',0,1,0),('face',1,2,0),('rear',1,2,1),('inner',0,1,1))
 with part(name):
  if not seed:
   a,b,c=K_;f=lambda p,q,l:p+(q-p)*l/np.hypot(*(q-p));e=(26.,26.,0,0)[lod];K_=np.array([a]+([f(b,a,e),b*.5+(f(b,a,e)+f(b,c,e))*.25,f(b,c,e)] if e else [b])+[c]);R=[sec(k) for k in K_]
   for nm,i,j,q in sides:sheet(nm,'zinc',np.array([[x[i,q],x[j,q]] for x in R]),tol=.01,rows=list(range(len(R))),cols=[0,1])
   for nm,i in(('front',0),('edge',2)):sheet(nm,'zinc',np.array([[x[i,0],x[i,1]] for x in R]),tol=.01,rows=list(range(len(R))),cols=[0,1])
   for nm,x in(('low',R[0]),('high',R[-1])):flat(nm,[x[0,0],x[1,0],x[2,0],x[2,1],x[1,1],x[0,1]])
   return
  g=np.random.default_rng(seed+3);a,b=K_;l=np.hypot(*(b-a));A_=sec(a);T_=sec(b);C_=A_
  if lod<3:
   C_=sec(a+(b-a)*(1-36/l));T_=T_+AX*(8. if seed%2 else -7.)
   for nm,i,j,q in sides:flat(nm,[A_[i,q],A_[j,q],C_[j,q],C_[i,q]])
   for nm,i in(('front',0),('edge',2)):flat(nm,[A_[i,0],A_[i,1],C_[i,1],C_[i,0]])
  t=np.array([0,.17,.3,.46,.6,.8,1.]) if lod<1 else np.array([0,.3,.6,1.]) if lod<2 else np.array([0,1.]);h=np.interp(t,[0,.17,.3,.46,.6,.8,1.],np.r_[g.uniform(1,6),g.uniform(8,22),g.uniform(0,9),g.uniform(13,26),g.uniform(3,15),g.uniform(0,8),g.uniform(9,20)])*(lod<2)/36.
  E_=[[C_[1,q]*(1-x)*k+C_[2,q]*x*k+(T_[1,q]*(1-x)+T_[2,q]*x)*(1-k) for x,k in zip(t,h)] for q in(0,1)];z='2' if lod<3 else ''
  flat('face'+z,[C_[1,0],C_[2,0]]+E_[0][::-1]);flat('rear'+z,[C_[1,1],C_[2,1]]+E_[1][::-1])
  for nm,q in(('lip',0),('inner',1)):flat(nm+z,[C_[0,q],C_[1,q],E_[q][0],T_[0,q]])
  flat('front'+z,[C_[0,0],C_[0,1],T_[0,1],T_[0,0]]);flat('edge'+z,[C_[2,0],C_[2,1],E_[1][-1],E_[0][-1]])
  sheet('tip','zinc',np.array([[T_[0,0]]+E_[0],[T_[0,1]]+E_[1]]),tol=.01,rows=[0,1],cols=list(range(len(t)+1)),dens=1.2)
  flat('low',[A_[0,0],A_[1,0],A_[2,0],A_[2,1],A_[1,1],A_[0,1]])
def stud(name,f):
 "Rivet head 17 wide."
 with part(name,2,share='stud',face=f.z):
  if lod>1:c=circle(8,n=4)[:-1];poly('flat','stud',f(c[:,0],c[:,1],.5),c,dens=1.5)
  else:turn('r','stud',[(8.5,-.5),(7.5,2.8),(4.6,5.1),(0,6.)] if lod<1 else [(8.5,-.5),(6.2,4.2),(0,6.)],f,n=(12,8)[lod],shape=lambda t,r:1.,dens=1.5)
def foot(name,u,z,s,torn=False):
 "Turned foot of a rung, riveted to the rail."
 L=[(-2,-36),(46,-33),(46,33),(6,36)] if not torn else [(3,-36),(46,-33),(46,33),(12,36),(6,20),(13,9),(4,-6),(12,-20)]
 L=np.array(L,float);L=L if s>0 else L*[1,-1];L=L if s>0 else L[::-1]
 with part(name,2):plate('p','zinc',np.vstack([L,L[:1]]),5.4,fr(u,0,z-s*.4,s),.8)
 for j,v in enumerate((-19,19)):stud(f'{name}r{j}',fr(u+27,v,z+s*5,s))
RUNGS=(('ra',[(1494,102),(1376,280)],1),('rb',[(777,102),(873,358)],2),('rc',[(-1270,102),(-1228,411)],3),('rd',[(139,102),(72,411)],4),('re',[(-504,102),(-592,411),(-504,682)],0),('rf',[(-1270,682),(-1323,411)],6),('rg',[(139,682),(191,411)],7),('rh',[(1494,682),(1494,411)],8))
def lug(name,z0,z1,zn0,zn1,up):
 "Forged lug: a wedge on the tube, a flat neck, a cross head."
 with part(name):
  k=lambda w,h,r:np.array(ring(w,h,r if lod<2 else 0,(2,1,1,1)[lod]))
  def sec(i,q):
   f=(.42,1.)[i];t=q[:,1]/14.;hw=46-18*np.clip((1-t*up)/2,0,1)*f;return np.stack([np.sign(q[:,0])*hw,t*14*(.5 if i==0 else 1)],1)
  along('w','iron',k(92,28,3),[pt(1823,24,z0),pt(1823,82,z1)],tuple(-AX),scale=sec,tol=.6)
  along('n','iron',k(42,15,3),[pt(1823,72,zn0),pt(1823,155,zn1)],tuple(-AX),tol=.6)
  along('h','iron',k(21,35,5),[pt(1792,163.2,zn1),pt(1854,163.2,zn1)],tuple(AW),tol=.6)
def model():
 rail('raila',LOW,1);rail('railb',TOP,-1)
 tube('sleevea',102,81,737,1189,46.5,40.5,(130,12),-2.5);tube('slidea',75,71,1176,2021,43.2,36.6,(0,160),-3)
 tube('sleeveb',102,80.6,737,1189,750,748.5,(130,12),-2);tube('slideb',75,71,1176,2021,746.2,746.2,(0,160),-2.5)
 for n,k,sd in RUNGS:rung(n,k,sd)
 for n,k,sd in RUNGS:foot('f'+n,k[0][0]+6,LOW if k[0][1]<300 else TOP,1 if k[0][1]<300 else -1)
 foot('fre2',-498,TOP,-1);foot('fgone',783,TOP,-1,True)
 for i,u in enumerate((920,1310,1582)):
  L=np.array([(-24,-30),(24,-30),(24,30),(-24,30),(-24,-30)],float);sl=u<1189;za=(46.5-(u-737)*.01327+40.5) if sl else (43.2-(u-1176)*.00781+35.5);zb=(750-(u-737)*.00332-40.3) if sl else 746.2-35.5
  with part(f'packa{i}',2):plate('p','iron',L,99.6-za+1.2,fr(u,-3,za-.8),1.)
  with part(f'packb{i}',2):plate('p','iron',L,zb-685+1.2,fr(u,-3,684.6),1.)
  bolt(f'bolta{i}',fr(u,-3,LOW,1),af=22,h=9,kind='iron');bolt(f'boltb{i}',fr(u,-3,TOP,-1),af=22,h=9,kind='iron')
 lug('luga',42.,50.,57.,52.5,1);lug('lugb',763.,764.5,756.,780.5,-1)
