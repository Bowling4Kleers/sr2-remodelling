"""Heavy steel door leaf: hollow sheet leaf, bolted edge bands on both faces, latch housing, catch plate, three hinge barrels and a riveted notice. Millimetres, outside face toward -y, floor z 0. Places of plates, bolts, hinges and notice are read from the old model and its picture."""
PIECE=2400
FRONT=lambda x,z,y:Fr((x,-y,z),(1,0,0),(0,0,1))
BACK=lambda x,z,y:Fr((x,y,z),(-1,0,0),(0,0,1))
H=2237.;YF=30. # half the leaf without its bands
def slab(name,kind,w,h,r,t,f,b,dens=1.):
 plate(name,kind,ring(w,h,r,(4,2,1,1)[lod]) if lod<2 and r else ring(w,h,0),t,f,b,grain='v',dens=dens)
def leaf():
 L=ring(1337,2234,0);n=[(-YF,1.6),(-YF+1.6,0),(YF-1.6,0),(YF,1.6)] if lod<1 else [(-YF,0),(YF,0)]
 at=lambda y,i:(lambda q:np.stack([q[:,0],0*q[:,0]+y,q[:,1]+H/2],1))(ring(1337-2*i,2234-2*i,0))
 with part('leaf'):
  _,c=sheet('edge','door',np.array([at(y,i) for y,i in n]),tol=.4,rows=range(len(n)),least=(2,5),grain='u',even=True,dens=.8)
  q=ring(1337-2*n[0][1],2234-2*n[0][1],0)[:-1]
  poly('front','door',at(-YF,n[0][1])[:-1],q,grain='v');poly('back','door',at(YF,n[0][1])[:-1][::-1],(q*A(-1,1))[::-1],grain='v',dens=.75)
def bands():
 for s,F_ in(('b',BACK),('f',FRONT)):
  for k,x in(('l',-616.),('r',616.)):
   with part(f'band{k}{s}',share=f'band{k}'):slab('p','red',108,H,0,5.6,F_(x if s=='f' else -x,H/2,YF-.6),1.)
  for k,z in(('t',H-54),('d',54.)):
   with part(f'band{k}{s}',share=f'band{k}'):slab('p','red',1124,108,0,5.6,F_(0,z,YF-.6),1.)
  P=[(x,z) for x in(-618,618) for z in(62,604,1095,1703,2178)]+[(x,z) for z in(56,H-54) for x in(-330,0,330)]
  for i,(x,z) in enumerate(P):
   with part(f'bolt{s}{i}',2,share='bolt'):dome(F_(x,z,YF+4.8))
def dome(f,k=1.):turn('b','iron',[(a*k,b) for a,b in ([(9.5,-.4),(8.9,2.4),(5.6,5.2),(0,6.1)] if lod<1 else [(9.5,-.4),(7,4.4),(0,6.1)] if lod<2 else [(9,-.4),(0,6)])],f,n=12,tol=(.4,1,2,3)[lod],least=(3,2))
def hexb(f):
 h=np.array([(10.4*cos(t),10.4*sin(t)) for t in np.linspace(0,2*pi,7)]);plate('h','iron',h,7.,f,1.)
def latch():
 for s,F_ in(('b',BACK),('f',FRONT)):
  m=1 if s=='f' else -1;g=lambda x,z,y:F_(x*m,z,y)
  with part(f'house{s}',share='house'):slab('h','red',90,352,6,13,g(-516,1190,YF-.6),2.4)
  with part(f'lug{s}',share='lug'):slab('l','red',30,226,5,12,g(-592,1152,YF+4.6),1.8)
  with part(f'catch{s}',share='catch'):slab('c','red',94,380,6,10,g(522,1190,YF-.6),2.2)
  for i,(x,z,y) in enumerate(((-513,1298,12.2),(-513,1078,12.2),(530,1298,9.2),(530,1048,9.2),(530,1172,9.2))):
   with part(f'hex{s}{i}',2,share='hex'):hexb(g(x,z,YF+y))
  # sliding bolt with a bent grip, seen in the picture as a bright bar at the lower end of the housing
  f=g(0,0,YF);p=[(-476,1040,17),(-630,1040,17)];q=[f(a,b,c) for a,b,c in p]
  with part(f'rod{s}',2,share='rod'):along('r','iron',circle(7,n=12 if lod<1 else 6 if lod<2 else 4),q,(0,0,1),tol=.3,least=(2,5 if lod>1 else 7))
  a=np.linspace(0,pi/2,5) if lod<1 else A(pi/4);q=[(-548,1040,20)]+[(-548,1040-14*(1-cos(t)),20+14*sin(t)) for t in a]+[(-548,986,34)]
  with part(f'grip{s}',2,share='grip'):along('g','iron',circle(5.5,n=10 if lod<1 else 6 if lod<2 else 4),[f(*k) for k in q],unit(f.x),tol=.3,least=(2,5))
def hinges():
 for i,z in enumerate((398.,1181.,2050.)):
  with part(f'hleaf{i}',share='hleaf'):slab('l','iron',46,116,3,3.4,FRONT(640,z,YF+4.8),.8)
  with part(f'barrel{i}',share='barrel'):turn('b','iron',([(0,-64),(5,-63.4),(8,-61),(8,-58.6),(10.6,-58)]+[(r,-58+23.2*k+d) for k in range(1,5) for r,d in((10.6,-.9),(9.6,-.4),(9.6,.4),(10.6,.9))]+[(10.6,58),(8,58.6),(8,61),(5,63.4),(0,64)])[::-1] if lod<1 else [(0,64),(8,61),(10.6,58),(10.6,-58),(8,-61),(0,-64)] if lod<2 else [(0,60),(10.6,58),(10.6,-58),(0,-60)],Fr((660.6,-YF-10,z)),n=16,tol=(.4,.8,1.5,2)[lod],least=(3,2),grain='v')
def notice():
 with part('notice'):slab('n','notice',380,445,8,1.8,FRONT(15,1528.5,YF-.3),.3,1.35)
 for i,(x,z) in enumerate(((-161,1737),(191,1737),(191,1320),(-161,1320))):
  with part(f'rivet{i}',2,share='rivet'):dome(FRONT(x,z,YF+1.2),.48)
def model():leaf();bands();latch();hinges();notice()
