"""Ward utility cart (SR2 Hos_KartA01). Millimetres, origin on the floor under the middle, x along the cart, z up (game mesh z + 552).
Shelves, legs, rails, posts and grip bars stand where the game mesh has them; welded joints, folds and strips follow the Bristol Maid and Pedigo trolleys, the frame under the shelves the Lakeside 8840, the casters Blickle's data sheet LRA-TPA 75G."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
exec(compile((K.parents[1]/'Ward/castor.py').read_text(encoding='utf8'),'castor.py','exec'))
ST='steel';UN='under';OW='offwhite';EN='enamel';GR='grip';RD='rod';ZN='zinc'
LEG=((-363,-256),(363,-260),(363,256),(-363,260));L_,W_=880.,628.
def flat(name,kind,L,c,z,dens=1.,holes=()):q=L[c[:-1]];poly(name,kind,W(q[:,0],q[:,1],z),q,[(W(h[:,0],h[:,1],z),h) for h in holes],dens=dens)
def shelf(n,zt,h,cut):
 R=lambda d:rr(L_-2*d,W_-2*d,18-d,(5,3,2,1)[lod]);L=R(0);H=[box(30,31,x,y)[:-1] for x,y in LEG] if cut and lod<3 else []
 with part(f'shelf{n}',face=None):
  if 1:
   q=[(2.2,zt),(.6,zt-.6),(0,zt-2.2),(0,zt-h+1.6),(1.6,zt-h),(12,zt-h),(12,zt-h+1.2),(1.4,zt-h+1.2),(1.4,zt-1.3)];c=loops('rim',ST,[(R(d),z) for d,z in q],W,tol=.8,corners=False,least=(3,4),keep=None if lod<1 else (0,2,4,5,8))
   flat('top',ST,R(2.2),c,zt,1.,H);flat('low',UN,R(1.4),c,zt-1.3,.5,H)
   for i,k in enumerate(H):k=np.vstack([k,k[:1]]);loops(f'cut{i}',ST,[(k,zt),(k,zt-1.3)],W,tol=.1,corners=False,least=(2,5),dens=.6)
 if lod<3:
  z=zt-1.4-12.7;SQ=ring(25.4,25.4,3.,2);UX=138.;Q=[] # square tube frame welded below, catalogue sheet of the Lakeside 8840; stitches where its photo shows them
  for i,(a,b) in enumerate(((0,1),(3,2))):
   A_,B_=np.array(LEG[a],float),np.array(LEG[b],float);d=unit(B_-A_);A_=A_+d*13.6;B_=B_-d*13.6;t=1 if i<1 else -1
   with part(f'long{n}{i}',1):along('t',UN,SQ,[(*A_,z),(*B_,z)],(0,0,1),caps=False,tol=.5,least=(2,5),dens=.8)
   for x in(-318,-170,-104,0,104,170,318):Q.append((x,A_[1]+(B_[1]-A_[1])*(x-A_[0])/(B_[0]-A_[0])+t*12.7,(1,0,0),(0,t,0)))
  for i,x in enumerate((-UX,UX)):
   with part(f'cross{n}{i}',1):along('t',UN,SQ,[(x,-258-2*x/363+12.4,z),(x,258-2*x/363-12.4,z)],(0,0,1),caps=False,tol=.5,least=(2,5),dens=.8)
   Q+=[(x+u*12.7,y,(0,1,0),(u,0,0)) for u in(1,-1) for y in(-180,0,180)]
  with part(f'stitch{n}',1):
   for k,(x,y,d,o) in enumerate(Q):
    d,o,c=np.array(d,float),np.array(o,float),np.array([x,y,zt-1.3]);X=np.array([-9.,-5,5,9]) if lod<1 else np.array([-9.,9]);H=np.array([.4,1,1,.4]) if lod<1 else np.array([.7,.7])
    m_=[(0,-4.2),(2.2,-2.4),(4.2,0)] if lod<1 else [(0,-4.2),(4.2,0)];G=np.array([[c+d*a_+o*(p_*h_-.2)+np.array([0,0,(q_*h_+.2)]) for a_,h_ in zip(X,H)] for p_,q_ in m_])
    if np.cross(G[1,0]-G[0,0],G[0,1]-G[0,0])@(o-np.array([0,0,1.]))<0:G=G[:,::-1]
    sheet(f's{k}',UN,G,tol=.01,least=G.shape[:2],dens=1.)
def bead(name,kind,at,a,b,up,upto=1,w=3.4):
 "Weld bead round a bar of section a by b that stands on a sheet; up is the way the bar goes."
 if lod<3:
  with part(name,upto,share='bead_'+kind):loops('w',kind,[(rr(a+.4,b+.4,min(a,b)*.12+.3,2),w),(rr(a+1.5*w,b+1.5*w,min(a,b)*.12+.8*w,2),.3*w),(rr(a+2*w,b+2*w,min(a,b)*.12+w,2),-.3)],up,tol=.3,corners=False,least=(3,9))
def legs():
 for i,(x,y) in enumerate(LEG):
  with part(f'leg{i}'):along('l',EN,ring(28,29,3.4,2),[(x,y,98.),(x,y,1020.4)],(1,0,0),tol=.6,least=(2,5),dens=1.4)
  dn=lambda z:Fr((x,y,z),(1,0,0),(0,-1,0))
  bead(f'weld_top{i}',EN,None,28,29,dn(1020.6));bead(f'weld_low{i}',EN,None,28,29,dn(337.7));bead(f'weld_up{i}',EN,None,28,29,W.at(x,y,339.))
CUT=[(-440,-286),(-412,-314),(412,-314),(440,-286),(440,286),(412,314),(-412,314),(-440,286)]
def rails():
 n=3
 for j,z in enumerate((1069.,1097.5)):
  C=np.array(CUT,float)*[1,1]
  if j:C=np.array([(-440,-286),(-412,-314),(-60,-315.5),(150,-318.4),(412,-314),(440,-286),(440,286),(412,314),(-412,314),(-440,286)],float) # upper strip bowed out where beds hit it
  L=rounded(C,[9 if abs(a[0])>400 else 90 for a in C],n)
  o=[(4,z-6.6),(4,z+6.6),(3,z+7),(1,z+7),(0,z+6),(0,z-6),(1,z-7),(3,z-7),(4,z-6.6)]
  with part(f'rail{j}',3):loops('r',OW,[(inset(L,d) if d else L,q) for d,q in o],W,tol=(.2,.4,.2,.4)[lod],corners=False,least=(4,9),dens=1.5)
 for i,(x,y) in enumerate(((-425.4,-299.4),(425.4,-299.4),(425.4,299.4),(-425.4,299.4))): # corner posts of flat bar behind the strips
  sx,sy=np.sign(x),np.sign(y);f=Fr((x,y,0),(sx*.7071*-sy*-1.,-sy*-1*-.7071*1.,0),(0,0,1));f=Fr((x,y,0),(.7071*sy*-1,.7071*sx,0),(0,0,1)) # f.x along the cut corner, f.z outward or inward
  if f.z@np.array([sx,sy,0.])<0:f=Fr(f.o,-f.x,(0,0,1))
  with part(f'post{i}',3):plate('p',OW,rr(16,81,3,2),3.4,f.at(0,1063.4,-6.5),.5,tol=.5,dens=1.4)
  bead(f'post_weld{i}',OW,None,16,3.4,Fr(f(0,1022,-4.8),f.x,-f.z),w=2.6)
  for j,z in enumerate((1069.,1097.5)):rivet(f'strip_rivet{i}{j}',f.at(0,z,.55-2.6*(lod==2)),3.2,1.5,OW)
 for k in range(4): # single strip over the lower shelf, butted between the legs as on the photographed trolley
  a,b=np.array(LEG[k],float),np.array(LEG[(k+1)%4],float);d=unit(b-a);h=(14. if k%2<1 else 14.5)-.4;P=[(*(a+d*h),406.5),(*(b-d*h),406.5)]
  with part(f'low_rail{k}'):along('r',OW,rr(3.4,11,1.2,1),P,(d[1],-d[0],0),tol=.4,least=(2,5),dens=1.5)
def handles():
 for s in(-1,1):
  ya,yb=((-167,166) if s<0 else (-167,153));f=Fr((s*535.5,-1.5 if s<0 else -4.5,1084.5),(0,1,0),(0,0,1)) # f.z = +x
  n=3
  with part(f'grip{s}'):along('g',GR,rr(24.6,28.6,8,n),[f(-181,0,0),f(181,0,0)],(0,0,1),tol=.6,least=(2,5),dens=1.5)
  if lod<3:
   for e in(-1,1):
    with part(f'grip_cap{s}{e}',1):plate('c',GR,rr(32,28,8.6,n),4.6,Fr(f(e*181,0,0),(-e,0,0),(0,0,1)) if e<0 else Fr(f(181,0,0),(1,0,0),(0,0,1)),1.4,tol=.6,dens=1.4) if 0 else plate('c',GR,rr(32,28,8.6,n),4.6,Fr(f(e*181,0,0),(-e,0,0),(0,0,1)),1.4,tol=.6,dens=1.4)
  for y in(ya,yb):
   C=[(438.6,1011.4),(462,1011.4),(500,1082),(521.4,1086)];Q=[np.array(C[0],float)]
   for a,b,c in zip(C[:-2],C[1:-1],C[2:]):
    a,b,c=(np.array(q,float) for q in(a,b,c));u,v=unit(a-b),unit(c-b);g=np.arccos(np.clip(u@v,-1,1));d=min(22/np.tan(g/2),15);Q+=[(1-t)**2*(b+u*d)+2*t*(1-t)*b+t*t*(b+v*d) for t in np.linspace(0,1,5)]
   Q.append(np.array(C[-1],float));P=np.array([(s*q[0],y,q[1]) for q in Q])
   with part(f'arm{s}{y}',3):along('a',RD,ring(12,12,5.99,3),P,(0,1,0),caps=False,tol=(.12,.8,1.4,2)[lod],least=(4,(8,6,4,4)[lod]),dens=1.4)
   if lod<3:
    with part(f'arm_weld{s}{y}',1):turn('w',RD,[(9.2,-.3),(8.,1.),(6.6,2.6),(5.9,3.)],Fr((s*440,y,1011.4),(0,s,0),(0,0,1)),16,tol=.4)
def marks():
 if 1:
  with part('name',3):plate('n','name',rr(52,17,1.8,2),.25,Fr((0,-W_/2,1011.),(1,0,0),(0,0,1)),0,tol=(1.,.1,.04,.015)[lod],dens=2.4)
def model():
 shelf(0,1022.,22.,False);shelf(1,339.,18.,True);legs();rails();handles();marks()
 for i,((x,y),t) in enumerate(zip(LEG,(-31,64,171,12))):castor(i,W.at(x,y,0,t),zinc='bright',size=75)
