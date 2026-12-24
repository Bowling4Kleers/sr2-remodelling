"""Ward utility cart (SR2 Hos_KartA01). Millimetres, origin on the floor under the middle, x along the cart, z up (game mesh z + 552).
Shelves, legs, rails, posts and grip bars stand where the game mesh has them; folds, brackets, casters and screws follow the photographed Pedigo and Lakeside carts."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
ST='steel';UN='under';OW='offwhite';EN='enamel';GR='grip';RD='rod';ZN='zinc'
LEG=((-363,-256),(363,-260),(363,256),(-363,260));L_,W_=880.,628.
def flat(name,kind,L,c,z,dens=1.,holes=()):q=L[c[:-1]];poly(name,kind,W(q[:,0],q[:,1],z),q,[(W(h[:,0],h[:,1],z),h) for h in holes],dens=dens)
def shelf(n,zt,h,cut):
 R=lambda d:rr(L_-2*d,W_-2*d,max(4-d,.2),2);L=R(0);H=[box(34,34,x,y)[:-1] for x,y in LEG] if cut and lod<3 else []
 with part(f'shelf{n}',face=None):
  if 1:
   q=[(2.2,zt),(.6,zt-.6),(0,zt-2.2),(0,zt-h+1.6),(1.6,zt-h),(12,zt-h),(12,zt-h+1.2),(1.4,zt-h+1.2),(1.4,zt-1.3)];c=loops('rim',ST,[(R(d),z) for d,z in q],W,tol=.8,corners=False,least=(3,4),keep=None if lod<1 else (0,2,4,5,8))
   flat('top',ST,R(2.2),c,zt,1.,H);flat('low',UN,R(1.4),c,zt-1.3,.5,H)
   for i,k in enumerate(H):k=np.vstack([k,k[:1]]);loops(f'cut{i}',ST,[(k,zt),(k,zt-1.3)],W,tol=.1,corners=False,least=(2,5),dens=.6)
 if lod<3:
  for i,y in enumerate((-120,120)): # hat sections spot-welded along the shelf
   with part(f'hat{n}{i}',1):along('h',UN,[(-30,0),(-30,-1.2),(-17,-1.2),(-13,-13),(13,-13),(17,-1.2),(30,-1.2),(30,0),(-30,0)],[(-420,y,zt-1.1),(420,y,zt-1.1)],(0,1,0),dens=.7,tol=.4)
def legs():
 for i,(x,y) in enumerate(LEG):
  with part(f'leg{i}'):along('l',EN,ring(28,29,3.4,2),[(x,y,103.),(x,y,1020.4)],(1,0,0),tol=.6,least=(2,5),dens=1.4)
  sx,sy=np.sign(x),np.sign(y)
  if lod<3:
   for j,z in enumerate((1019.9,337.6)):
    k=337.9 if j else 1020.9 # flange against the sheet
    with part(f'bracket{j}{i}',1,share='bracket' if (i or j) else None):plate('b',EN,rounded([(-34,-34),(34,-34),(34,34),(-34,34)],[4]*4,2),2.6,W.at(x,y,k-2.6),.5,tol=.6,dens=.8)
    # weld bead round the leg under its bracket
    if 1:
     with part(f'weld{j}{i}',0):loops('w',EN,[(ring(28.4,29.4,3.4,2)+[x,y],k-6.4),(ring(33,34,5,2)+[x,y],k-3.6),(ring(34.4,35.4,5.6,2)+[x,y],k-2.5)],W,tol=.6,corners=False,least=(3,5))
    for m in(-1,1):screw(f'shelf_screw{j}{i}{m}',W.at(x+m*24*sx,y-m*24*sy,(1022. if not j else 339.),(i*53+m*31+j*17)%90),5.5,2.6)
CUT=[(-440,-286),(-412,-314),(412,-314),(440,-286),(440,286),(412,314),(-412,314),(-440,286)]
def rails():
 n=3
 for j,z in enumerate((1069.,1097.5)):
  C=np.array(CUT,float)*[1,1]
  if j:C=np.array([(-440,-286),(-412,-314),(-60,-315.5),(150,-318.4),(412,-314),(440,-286),(440,286),(412,314),(-412,314),(-440,286)],float) # upper strip bowed out where beds hit it
  L=rounded(C,[9 if abs(a[0])>400 else 90 for a in C],n)
  o=[(4,z-6.6),(4,z+6.6),(3,z+7),(1,z+7),(0,z+6),(0,z-6),(1,z-7),(3,z-7),(4,z-6.6)]
  with part(f'rail{j}',3):loops('r',OW,[(inset(L,d) if d else L,q) for d,q in o],W,tol=(.4,.4,.2,.4)[lod],corners=False,least=(4,9),dens=1.5)
 for i,(x,y) in enumerate(((-425.4,-299.4),(425.4,-299.4),(425.4,299.4),(-425.4,299.4))): # corner posts of flat bar behind the strips
  sx,sy=np.sign(x),np.sign(y);f=Fr((x,y,0),(sx*.7071*-sy*-1.,-sy*-1*-.7071*1.,0),(0,0,1));f=Fr((x,y,0),(.7071*sy*-1,.7071*sx,0),(0,0,1)) # f.x along the cut corner, f.z outward or inward
  if f.z@np.array([sx,sy,0.])<0:f=Fr(f.o,-f.x,(0,0,1))
  with part(f'post{i}',3):plate('p',OW,rr(16,81,3,2),3.4,f.at(0,1063.4,-6.5),.5,tol=.5,dens=1.4)
  if lod<3:
   with part(f'post_foot{i}',1):plate('f',OW,rounded([(-19,-14),(19,-14),(19,14),(-19,14)],[5]*4,2),3,Fr(f(0,1022,-15.5),f.x,-f.z),.5,tol=.6,dens=1.2)
   for m in(-1,1):screw(f'rail_screw{i}{m}',Fr(f(m*12.4,1025.,-19),f.x,-f.z),3.8,2.)
  for j,z in enumerate((1069.,1097.5)):rivet(f'strip_rivet{i}{j}',f.at(0,z,.55-2.6*(lod==2)),2.6,1.3,OW)
 for k,(a,b,nx,ny) in enumerate((((-366,-256),(366,-260),0,1),((363,-258),(363,258),-1,0),((366,256),(-366,260),0,-1),((-363,258),(-363,-258),1,0))): # single strip over the lower shelf, from leg to leg on their inner faces
  a,b=np.array(a,float),np.array(b,float);d=unit(b-a);m=np.array([nx,ny],float);o=16.3 if nx==0 else 15.8;p0,p1=a+m*o,b+m*o
  zr=391.8 if k%2 else 406. # end strips pass just under the long ones, so both reach their legs
  if k%2:p0,p1=p0-d*8,p1+d*8
  P=[(p0[0],p0[1],zr),(p1[0],p1[1],zr)]
  with part(f'low_rail{k}'):along('r',OW,rr(3.4,13,1.2,1),P,(nx,ny,0),tol=.4,least=(2,5),dens=1.5)
  if lod<3:
   for e,q in((0,p0+d*11),(1,p1-d*11)):
    f=Fr((q[0]+m[0]*1.7,q[1]+m[1]*1.7,zr),(-m[1],m[0],0),(0,0,1))
    if f.z@np.array([nx,ny,0.])<0:f=Fr(f.o,-f.x,(0,0,1))
    bolt(f'tab_screw{k}{e}',f,7,3.4,True,ZN,0)
def handles():
 for s in(-1,1):
  ya,yb=((-167,166) if s<0 else (-167,153));f=Fr((s*535.5,-1.5 if s<0 else -4.5,1084.5),(0,1,0),(0,0,1)) # f.z = +x
  n=3
  with part(f'grip{s}'):along('g',GR,rr(29,31,8,n),[f(-181,0,0),f(181,0,0)],(0,0,1),tol=.6,least=(2,5),dens=1.5)
  if lod<3:
   for e in(-1,1):
    with part(f'grip_cap{s}{e}',1):plate('c',GR,rr(32,30,8.6,n),4.6,Fr(f(e*181,0,0),(-e,0,0),(0,0,1)) if e<0 else Fr(f(181,0,0),(1,0,0),(0,0,1)),1.4,tol=.6,dens=1.4) if 0 else plate('c',GR,rr(32,30,8.6,n),4.6,Fr(f(e*181,0,0),(-e,0,0),(0,0,1)),1.4,tol=.6,dens=1.4)
  for y in(ya+10,yb-10) if 0 else (ya,yb):
   C=[(400,1011.6),(452,1011.6),(494,1071),(531,1076)];Q=[np.array(C[0],float)]
   for a,b,c in zip(C[:-2],C[1:-1],C[2:]):
    a,b,c=(np.array(q,float) for q in(a,b,c));u,v=unit(a-b),unit(c-b);g=np.arccos(np.clip(u@v,-1,1));d=22/np.tan(g/2);Q+=[(1-t)**2*(b+u*d)+2*t*(1-t)*b+t*t*(b+v*d) for t in np.linspace(0,1,5)]
   Q.append(np.array(C[-1],float));P=np.array([(s*q[0],y,q[1]) for q in Q])
   with part(f'arm{s}{y}',3):along('a',RD,ring(12,12,5.99,3),P,(0,1,0),caps=True,tol=(.4,.8,1.4,2)[lod],least=(4,(8,6,4,4)[lod]),dens=1.4)
   if lod<3:
    with part(f'arm_foot{s}{y}',1):plate('f',RD,rr(64,24,9,2),3.1,W.at(s*380,y,1017.6,0),.5,tol=.6)
    for m in(-1,1):screw(f'arm_screw{s}{y}{m}',Fr((s*(372+m*13),y,1017.6),(1,0,0),(0,-1,0)).at(turn=(y+m*40)%90),4.6,2.2)
    if 1:
     with part(f'grommet{s}{y}',0):turn('g','black',[(6.2,-.2),(10.5,-.2),(10.5,1.4),(9,2.2),(6.2,2.2)],Fr((s*440,y,1011.6),(0,s,0),(0,0,1)),16,tol=.8)
    screw(f'handle_screw{s}{y}',Fr((s*535.5,y,1069.),(1,0,0),(0,-1,0)).at(turn=(y*7)%90),4.4,1.,'rod')
def caster(n,x,y,turned,brake):
 "Swivel caster with stem, 80 mm wheel, trailing 24."
 f=W.at(x,y,0,turned);T=24.;R=40.;wx=Fr(f(-T,0,R),-f.x,(0,0,1))
 with part(f'cup{n}',3):turn('c',ZN,[(8,96),(17,97),(20.4,99),(20.4,104),(16,105.6),(0,105.6)],f,14,tol=1.2)
 with part(f'race{n}',3):turn('r',ZN,[(0,85.4),(23,86),(27,88),(27.6,91),(25,94),(20,96.6),(0,96.6)],f,18,tol=(1.4,1.4,.6,.35)[lod])
 with part(f'bridge{n}',2):plate('b',ZN,rounded([(24,-17.6),(24,17.6),(-22,17.6),(-22,-17.6)],[9,9,2,2],2),2.4,f.at(0,0,83),0,tol=.8)
 for s in(-1,1):
  a=np.linspace(-.5,pi+.1,6);e=[(-T+11*cos(t),R-11*sin(t)) for t in a];L=[(24,85),(24,80),(8,64)]+e+[(-T-9,64),(-22,85)]
  L=np.array(L+[L[0]],float)
  if (L[:-1,0]*L[1:,1]-L[1:,0]*L[:-1,1]).sum()<0:L=L[::-1]
  H=[rr(3.6,11,1.7,2)[::-1]+[-T+7,63]] if lod<2 else []
  with part(f'cheek{n}{s}',3):plate('c',ZN,L,2.3,Fr(f(0,s*17+1.15,0),f.x,(0,0,1)),.4,holes=H,tol=.5)
  bolt(f'axle{n}{s}',Fr(f(-T,s*18.1,R),f.x*s*-1.,(0,0,1)),13,6 if s>0 else 5,s>0,ZN,0)
 with part(f'wheel{n}'):turn('w','tread',[(0,-15.2),(9.6,-15.2),(10,-6.4),(26,-5.4),(29.4,-12),(38.2,-11.2),(40,-6),(40,6),(38.2,11.2),(29.4,12),(26,5.4),(10,6.4),(9.6,15.2),(0,15.2)],wx,(24,24,24,84)[lod],tol=(.8,1.6,1.,.5)[lod],shape=None if lod<3 else (lambda t,r:1.),dens=1.4) # twelve sides far away, never six
 if brake:
  P=[(12,0,88),(30,0,86),(44,0,78),(58,0,75)]
  with part(f'brake{n}',3):along('b','red' if 0 else 'black',rr(26,3.4,1.4,1),np.array([f(*q) for q in P]),f.y,tol=.6,least=(3,4),dens=1.2)
def marks():
 if 1:
  with part('name',3):plate('n','name',rr(52,15,1.4,2),.25,Fr((0,-W_/2,1010.6),(1,0,0),(0,0,1)),0,tol=(1.,.1,.04,.015)[lod],dens=2.4)
def model():
 shelf(0,1022.,23.,False);shelf(1,339.,19.,True);legs();rails();handles();marks()
 for i,((x,y),t,b) in enumerate(zip(LEG,(-31,64,171,12),(1,0,1,0))):caster(i,x,y,t,b)
