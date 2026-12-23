"""Cubicle desk set: cross of eight panels, nine tops, six pedestals. Millimetres, centre of the cross at 0 0, floor at 0."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
S_,T_,L_,H_,B_='Steel','Tiles','Tops','Fittings','Under'
UP=A(0,0,1)
def wallfr(x,y,n,z=0.):
 "Frame on a face whose outward normal is n: a runs right, b up, c outward."
 n=unit(A(*n,0));return Fr((x,y,z),np.cross(UP,n),UP)
# panels: middle, direction along the run -------------------------------------------------------------------------
RUN=[((-2950,0),(1,0)),((-950,0),(1,0)),((950,0),(1,0)),((2950,0),(1,0)),((0,-2950),(0,1)),((0,-950),(0,1)),((0,950),(0,1)),((0,2950),(0,1))]
OUTLETS={(0,1):-1,(1,0):1,(2,1):1,(3,1):1,(4,0):1,(5,0):1,(6,1):-1,(7,1):-1} # panel and face that carry an outlet
LX,LZ,UZ,TW,TH=1651,412,1191,1651,730;TOP=1575.
def tile(name,kind,fr,share,hole=None,TH=TH):
 "Tile that rolls over its edge into the dark gap. c = 0 is the frame face; it stands 16 proud as on the original."
 with part(name,share=share):
  t=np.linspace(0,pi/2,3);d=12 if kind=='tile' else 16;b=3. if kind=='tile' else 6.;rr=(lambda w,h,*_:box(w,h)) if lod>2 else globals()['rr'] # square corners far away need no seam point in the middle of a side
  R=[(rr(TW,TH,3,1),-3.),(rr(TW,TH,3,1),d-b)]+[(rr(TW-2*b*(1-cos(a)),TH-2*b*(1-cos(a)),3,1),d-b+b*sin(a)) for a in t[1:]]
  c=loops('edge',kind,R,fr,T_,tol=.8,corners=False,keep=None if lod<1 else (0,3),least=(2,5 if lod<1 else 2));l=R[-1][0][c[:-1]];h=[]
  if hole is not None and lod<2:h=[(fr(hole[:-1,0],hole[:-1,1],d),hole[:-1])]
  poly('face',kind,fr(l[:,0],l[:,1],d),l,h,T_)
def panel(i,m,u):
 u=A(*u,0);m=A(*m,0);HW=900;w=i%2;a=np.linspace(0,pi/2,5)
 with part(f'frame{i}',orient=False,share=f'frame{w}'):
  for s in(0,1):
   n=np.cross(u,UP)*(1 if s==0 else -1);f=Fr(m+n*50,np.cross(UP,n),UP);X,Y=(TW+6)/2,(TH+6)/2;e=HW-14.;g=lambda nm,q,d=1.:poly(nm+str(s),'steel',f(A(*q)[:,0],A(*q)[:,1],0),A(*q),mat=S_,grain='v' if nm[0]=='u' else 'u',dens=d)
   ys=[12,LZ-Y,LZ+Y,UZ-Y,UZ+Y,TOP]
   if lod>2:g('ur',[(X,TOP),(X,12),(e,12),(e,TOP)]);g('ul',[(-e,TOP),(-e,12),(-X,12),(-X,TOP)])
   else:g('ur',[(X,y) for y in ys[::-1]]+[(e,12),(e,TOP)]);g('ul',[(-e,TOP),(-e,12)]+[(-X,y) for y in ys])
   [g(f'r{k}',[(-X,ys[k]),(X,ys[k]),(X,ys[k+1]),(-X,ys[k+1])]) for k in(0,2,4)]
   if lod<2:
    for k,zc in enumerate((LZ,UZ)):h=rr(2*X,2*Y,0,1)+(0,zc);g=rr(TW,TH,3 if lod<1 else 0,1)+(0,zc);sheet(f'gap{k}{s}','dark',np.array([f(h[:,0],h[:,1],0),f(g[:,0],g[:,1],-3.)]),S_,1.,'u',.6,(2,5))
  for e in(-1,1): # rounded ends of the frame, one skin from face to face
   g_=Fr(m+u*e*(HW-14),u*e,np.cross(UP,u*e));p=[(14*sin(t),-36-14*cos(t)) for t in a]+[(14*cos(t),36+14*sin(t)) for t in a];sheet(f's{e}','steel',np.array([[g_(x,y,z) for x,y in p] for z in(12,TOP)]),S_,.9,'v',1.,(2,4 if lod<3 else 2),cols=None if lod<3 else (0,len(p)-1))
  l=A((HW-14,-50),(HW,-36),(HW,36),(HW-14,50),(14-HW,50),(-HW,36),(-HW,-36),(14-HW,-50))[[0,3,4,7] if lod>2 else slice(None)];poly('foot','dark',np.array([m+u*x-np.cross(UP,u)*y+UP*12 for x,y in l]),l,mat=S_,dens=.6)
 for s in(0,1):
  n=np.cross(u,UP)*(1 if s==0 else -1);f=Fr(m+n*50,np.cross(UP,n),UP);o=OUTLETS.get((i,s));v=(2*i+s)%4
  z=0 if lod<3 else .5
  tile(f'upper{i}{s}','fabric',f.at(0,UZ,z),f'upper{v}')
  with part(f'trim{i}{s}',share=f'trim{v%2}'):slab('t','steel',TW,97,0,2,17,f.at(0,95.5,14),S_) if lod<3 else poly('tface','steel',f.at(0,95.5,14)(box(TW,97)[:-1,0],box(TW,97)[:-1,1],0),box(TW,97)[:-1],mat=S_) # painted steel base strip below the cloth, as on every photographed panel
  if o:
   q=len([1 for k in OUTLETS if k<(i,s)]);tile(f'lower{i}{s}','tile',f.at(0,463,z),f'lowerout{q%2}',box(188,152,PLATE[(i,s)],320-463),628);outlet(f'outlet{i}{s}',f.at(PLATE[(i,s)],320,12 if lod<3 else 12.5),q%2)
  else:tile(f'lower{i}{s}','tile',f.at(0,463,z),f'lower{v%2}',None,628)
 for e in(-1,1):
  if lod<3:
   for s in(-1,1):glide_(f'glide{i}{e}{s}',m+u*e*840+np.cross(UP,u)*s*24)
 with part(f'cap{i}',share=f'cap{w}'):
  g=Fr(m+(0,0,TOP),np.cross(UP,u),UP);b=np.linspace(0,pi/2,4) if lod<2 else [0,pi/2];r=5. if lod<2 else 2.;z1=1603-TOP
  p=([(-49,0),(-49,2.2),(-52,2.2)] if lod<1 else [(-52,0)])+[(-52+r-r*cos(t),z1-r+r*sin(t)) for t in b]+[(52-r+r*sin(t),z1-r+r*cos(t)) for t in b]+([(52,2.2),(49,2.2),(49,0)] if lod<1 else [(52,0)])
  sec=lambda x:np.array([g(y,z,0)+u*x for y,z in p]);k=2 if lod<1 else 0
  if k: # black seal under the cap
   for q,(c0,c1) in enumerate(((0,1),(len(p)-2,len(p)-1))):sheet(f'seal{q}','black',np.array([sec(-900)[[c0,c1]],sec(900)[[c0,c1]]]),S_,.01,dens=.5)
   for q,(c0,c1) in enumerate(((1,2),(len(p)-3,len(p)-2))):sheet(f'lip{q}','steel',np.array([sec(-900)[[c0,c1]],sec(900)[[c0,c1]]]),S_,.01,dens=.5)
  sheet('top','steel',np.array([sec(-900)[k:len(p)-k],sec(900)[k:len(p)-k]]),S_,.6,'u',1.,(2,4))
  for e in(-1,1):P=sec(900*e);keep=thin(P[:,None],TOL[lod]*.6)[:] if lod else np.arange(len(p));poly(f'end{e}','steel',P[keep],np.array(p)[keep],mat=S_)
def glide_(name,at):
 with part(name,2,share='glide'):lathe('g','black',[(16,0),(16,8),(6,13)] if lod<1 else [(16,0),(13,13)],Fr((at[0],at[1],0)),(10,5,4)[lod],tol=.9 if lod<1 else 3.,least=(10,5,4)[lod],dens=.6)
def channel(j,m,u):
 "Wide connector between two panels: beads along both edges, sunk middle, black end cap."
 u=A(*u,0);m=A(*m,0);a=np.linspace(0,pi,5) if lod<2 else [0.,pi]
 for s in(-1,1):
  n=np.cross(u,UP)*s
  with part(f'post{j}{s}',share=f'post{int(j in(0,3))}',face=n):
   f=Fr(m,np.cross(UP,n),UP);p=[(-100,14.)]+[(-93-6*cos(t),19+6*sin(t)) for t in a]+[(-86,18.),(86,18.)]+[(93-6*cos(t),19+6*sin(t)) for t in a]+[(100,14.)] if lod<2 else [(-100,25.),(-87,25.),(-86,19.),(86,19.),(87,25.),(100,25.)] if lod<3 else [(-100,22.),(100,22.)]
   sheet(f'c{s}','steel',np.array([[f(x,z,c) for x,c in p] for z in(4,1600)]),S_,.5,'v',1.,(2,2))
 with part(f'post{j}cap',share=f'post{int(j in(0,3))}'):
  g=Fr(m+(0,0,1600),u,np.cross(UP,u));l=box(200,52)
  if lod<1:loops('capedge','black',[(l,0),(l,3)],g,S_,corners=False)
  poly('cap','black',g(l[:-1,0],l[:-1,1],3 if lod<1 else 0),l[:-1],mat=S_)
def square(name,x,y,w,r,top,black):
 with part(name):
  R=rr(w,w,r if lod<2 else 3,4);loops('s','steel',[(R,3),(R,top)],W.at(x,y),S_,tol=.9,corners=False)
  if black:l=box(w+2,w+2);loops('e','black',[(l,top),(l,top+3)],W.at(x,y),S_,corners=False) if lod<2 else 0;poly('c','black',W(x+l[:-1,0],y+l[:-1,1],top+(3 if lod<2 else 0)),l[:-1],mat=S_)
  else:
   q=rr(w+2,w+2,r,4) if lod<2 else R;c=loops('e','steel',[(q,top-1),(q,top+2),(inset(q,2),top+4)],W.at(x,y),S_,tol=.9,corners=False) if lod<2 else thin(np.array([R]).transpose(1,0,2),2.);l=inset(q,2)[c[:-1]] if lod<2 else R[c[:-1]];poly('c','steel',W(x+l[:,0],y+l[:,1],top+(4 if lod<2 else 0)),l,mat=S_)
# outlets ---------------------------------------------------------------------------------------------------------
PLATE={(0,1):None}
for (i,s),o in OUTLETS.items(): # distance of the plate from the panel middle, measured on the original
 PLATE[(i,s)]=-208 # all eight, checked against the original mesh corner by corner
def outlet_screws(name,f):
 if lod<3:
  for gx in(-50,50):
   with part(f'{name}_screw{gx}',2,orient=False,share='oscrew'):
    g=f.at(gx,0,5.2);l=circle(5.2,n=8 if lod<1 else 6 if lod<2 else 4);i=l*.81;_=loops('h','ivory',[(l,-.2),(i,1.)],g,H_,corners=False) if lod<2 else 0;poly('t','ivory',g(i[:-1,0],i[:-1,1],1. if lod<2 else .3),i[:-1],mat=H_) # its slot is painted with depth
def outlet(name,f,v):
 "Ivory plate with two duplex outlets. Openings are real NEMA 5-15 shapes at the room's 1.46 scale, 24 deep."
 k=1.46;outlet_screws(name,f)
 with part(name,orient=False,share=f'outlet{v}'):
  def dface(x,y):
   r=17.1*k;h=14.3*k;a=np.arccos(h/r);n=(6,5,4,2)[lod];p=[(r*sin(t_),r*cos(t_)) for t_ in np.linspace(a,pi-a,n)]+[(-r*sin(t_),-r*cos(t_)) for t_ in np.linspace(a,pi-a,n)];return np.array(p[::-1])+(x,y)
  R=[(rr(200-2*d,164-2*d,8-d,2),c) for d,c in((0,0),(0,1.5),(1.6,4.1),(5.,5.2))]
  if lod:
   c=loops('e','ivory',R,f,H_,tol=(1.,1.4,1.4,.6)[lod],keep=(None,(0,2,3),(0,3),(0,3))[lod]);q=R[-1][0][c[:-1]];poly('p','ivory',f(q[:,0],q[:,1],5.2),q,mat=H_)
   for j,(gx,gy) in enumerate(() if lod>2 else ((-50,27.8),(-50,-27.8),(50,27.8),(50,-27.8))):q=dface(gx,gy);poly(f'f{j}','ivory',f(q[:,0],q[:,1],5.7),q,mat=H_)
   return
  c=loops('e','ivory',R,f,H_,tol=.6);l=R[-1][0][c[:-1]];holes=[];faces=[]
  for gx in(-50,50):
   for gy in(27.8,-27.8):faces.append((gx,gy,dface(gx,gy)))
  poly('p','ivory',f(l[:,0],l[:,1],5.2),l,[(f(q[:,0],q[:,1],5.2),q) for *_,q in faces],H_)
  for j,(gx,gy,q) in enumerate(faces):
   qc=np.vstack([q,q[:1]]);loops(f's{j}','dark',[(qc,5.2),(qc,4.2)],f,H_,corners=False,dens=.7);p=[]
   n_=6 if lod<1 else 4;hot=box(1.9*k,7.1*k,6.35*k,3.*k);neu=box(1.9*k,9.*k,-6.35*k,3.*k);er=2.9*k;ea=np.linspace(-pi*.78,-pi*.22,3);earth=np.array([(er*cos(t_),-9.*k+er*sin(t_)) for t_ in np.linspace(pi,2*pi,n_)]+[(er,-9.*k+1.6*k),(-er,-9.*k+1.6*k),(-er,-9.*k)])
   for m_,o in(('hot',hot),('neu',neu),('earth',earth)):
    o=o+(gx,gy)
    if lod<1:loops(f'{m_}{j}','dark',[(o,4.2),(o,-19.8)],f,H_,corners=False,dens=.5);poly(f'{m_}{j}_end','dark',f(o[:-1,0],o[:-1,1],-19.8),o[:-1],mat=H_)
    else:poly(f'{m_}{j}_end','dark',f(o[:-1,0],o[:-1,1],4.2),o[:-1],mat=H_)
    p.append((f(o[:-1,0],o[:-1,1],4.2),o[:-1]))
   poly(f'f{j}','ivory',f(q[:,0],q[:,1],4.2),q,p,H_)
# tops ------------------------------------------------------------------------------------------------------------
Z0,Z1=702.,751.
def board(name,L,soft,share,hole=None,turned=False,mir=(1,1)):
 "Top with flat ends and a rounded moulded strip on its soft edges. L runs counter-clockwise. mir lays the sheet of its twin the other way round, so the worn seat stays in front of the knee space."
 L=[A(*p) for p in L];n=len(L);r=12.;t=np.linspace(0,pi/2,4 if lod<1 else 3);pr=[(r-r*sin(a),Z0+r-r*cos(a)) for a in t]+[(r-r*cos(a),Z1-r+r*sin(a)) for a in t] if lod<2 else [(0,Z0),(0,Z1)]
 pr=pr if lod>1 else pr
 def ringat(d):
  o=[]
  for i in range(n):
   a,b,c=L[i-1],L[i],L[(i+1)%n];e,g=unit(b-a),unit(c-b);n1,n2=A(-e[1],e[0]),A(-g[1],g[0]);d1,d2=(d if (i-1)%n in soft else 0),(d if i in soft else 0);M=np.array([n1,n2]);o.append(np.linalg.solve(M,[n1@b+d1,n2@b+d2]))
  return np.array(o)
 Q=[(ringat(d),z) for d,z in pr]
 tex=(lambda g:np.stack([-g[:,1],g[:,0]],1)) if turned else (lambda g:g) # a top that runs the other way wears the sheet of its twin, turned
 with part(name,share=share):
  k=[*soft,(soft[-1]+1)%n];sheet('front','edgev',np.array([[(*q[i],z) for i in k] for q,z in Q]),L_,.4,'u',1.,(2,len(k))) # one strip runs round the whole front, bends included
  for i in range(n):
   if i in soft:continue
   j=(i+1)%n;u=unit(L[j]-L[i]);P=[(*q[i],z) for q,z in Q]+[(*q[j],z) for q,z in Q[::-1]];P=[P[k] for k in range(len(P)) if np.linalg.norm(A(*P[k])-A(*P[k-1]))>1e-6];P=np.array(P);poly(f'edge{i-(len(soft)-1 if i>soft[-1] else 0)}','edgev',P,np.stack([(P[:,:2]-L[i])@u,P[:,2]],1),mat=L_)
  g=ringat(pr[-1][0]);h=[]
  if hole is not None and lod<2:c=circle(40,*hole,n=24 if lod<1 else 8)[:-1];h=[(W(c[:,0],c[:,1],Z1),tex(c))]
  poly('top','laminate',W(g[:,0],g[:,1],Z1),tex(g)*mir,h,L_);g=ringat(pr[0][0]);h=[(W(c[:,0],c[:,1],Z0),tex(c))] if h else []
  poly('under','backer',W(g[:,0],g[:,1],Z0),tex(g),h,B_)
  if h:c=np.vstack([c,c[:1]]);loops('hole','black',[(c,Z1),(c,Z0)],W,L_,corners=False,dens=.5)
def ring_part(name,x,y,turn_):
 "Cable ring with a cap that leaves a round mouth toward the wall, as on the photographed grommet and the original's notched disc."
 with part(name,2,orient=False,share='ring'):
  g=W.at(x,y,Z1,turn_);a=np.linspace(0,2*pi,25);o=lambda r,k=1:np.stack([r*np.cos(a[::k]),r*np.sin(a[::k])],1)
  m=[(37,0)];mouth=np.linspace(pi,0,(9,4,3,3)[lod]);q=np.array([(16*cos(t),38.4) for t in(pi,)]+[(16*cos(t),17+0*t-16*sin(t)+0.) for t in mouth]+[(16,38.4)]) # U-shaped cable mouth
  R=[(o(43),0),(o(43),1.2),(o(41.8),2.4),(o(38.6),2.4),(o(38.6),-4)]
  loops('rim','black',R,g,H_,tol=(.3,1.,.95)[min(lod,2)],keep=(None,(0,2,3,4),(0,2))[min(lod,2)])
 if lod<3:
  with part(name+'_cap',2,orient=False,share='ringcap'):cap_(g,o((37.9,36.5,38.6)[lod],(1,2,3)[lod]),1.6 if lod<2 else 2.4,q)
def cap_(g,c,z,q):
  r=np.hypot(*c[0]);c=c[:-1];e=np.arctan2(c[:,1],c[:,0]);cut=np.arcsin(16/r);keep=[p for p,t in zip(c,e) if abs((t-pi/2+pi)%(2*pi)-pi)>cut+.02];s=np.array(sorted(keep,key=lambda p:(np.arctan2(p[1],p[0])-pi/2)%(2*pi)))
  side=np.sqrt(r*r-256);l=np.vstack([[(-16,side)],s,[(16,side)],q[1:-1][::-1]]);poly('cap','black',g(l[:,0],l[:,1],z),l,mat=H_)
  if lod<2:poly('capunder','black',g(l[::-1,0],l[::-1,1],z-3.4),l[::-1]*(-1,1),mat=H_,dens=.8)
  if lod<2:k=np.vstack([l,l[:1]]);sheet('capside','black',np.array([g(k[:,0],k[:,1],z-3.4),g(k[:,0],k[:,1],z)]),H_,.01,dens=.6)
# legs, brackets --------------------------------------------------------------------------------------------------
def wscrew(name,fr,turn_=0.):
 "No. 10 pan head wood screw, 9.6 wide, Phillips recess painted with depth."
 screw(name,Fr(fr.o,fr.x*cos(turn_)+fr.y*sin(turn_),fr.y*cos(turn_)-fr.x*sin(turn_)),4.8,2.9,'zinc')
def hexbolt(name,fr,turn_=0.):
 "1/4 inch hex washer head: thin flange 14 across under an 11 mm hex."
 if lod>2:return
 with part(name,2,orient=False,share='hexbolt'):
  if lod>1:x=box(11,11)[:-1];poly('t','zinc',fr(x[:,0],x[:,1],3.),x,mat=H_);return
  t=np.linspace(0,2*pi,7)+turn_;x=np.stack([6.35*np.cos(t),6.35*np.sin(t)],1)
  if lod<1:o=circle(7.6,n=12);loops('w','zinc',[(o,-.2),(o,1.),(o*.8,1.)],fr,H_,corners=False)
  loops('s','zinc',[(x,0.),(x,5.)],fr,H_,corners=False,tol=.01);poly('t','zinc',fr(x[:-1,0],x[:-1,1],5.),x[:-1],mat=H_)
def legs(k,x,y,u):
 u=A(*u,0);m=A(x,y,0)
 for s in(-1,1):
  c=m+u*249*s
  with part(f'leg{k}{s}',share='leg'):lathe('t','steel',[(50,1),(50,5),(26,18),(25,699)],Fr(c,-s*u,np.cross(UP,-s*u)),18,tol=(1.,2.4,1.6,1.)[lod],least=(18,8,6,4)[lod])
 if lod<3:
  for z in(162,242):
   with part(f'rod{k}{z}',share='rod'):v=np.linspace(0,2*pi,(11,6,4)[lod]);g=Fr(m+(0,0,z),np.cross(UP,u),UP);sheet('r','steel',np.array([[g(6.8*cos(t),6.8*sin(t),0)+u*e for t in v] for e in(-225,225)]),S_,.6,'v',1.,(2,4))
 if lod<3:
  with part(f'legplate{k}',2,share='legplate',face=(0,0,-1)):
   l=box(550,90);g=Fr(m+(0,0,Z0),u,-np.cross(UP,u));loops('e','steel',[(l,0),(l,3)],g,S_,corners=False,dens=1.);poly('p','plategrey',g(l[:-1,0],l[:-1,1],3),l[:-1],mat=S_)
  for i,(a_,b_) in enumerate(((-205,-29),(-205,29),(205,-29),(205,29))):wscrew(f'lscrew{k}{i}',Fr(g(a_,b_,3),g.x,g.y),i*.8+.2)
  for i,a_ in enumerate((-70,70)):hexbolt(f'lbolt{k}{i}',Fr(g(a_,0,3),g.x,g.y),i*.35)
def bracket(k,f):
 "Steel support hooked in the panel: upright flange, arm flange under the top, tapering web between. f stands on the panel face, b up."
 if lod>2:return
 with part(f'bracket{k}',2,share='bracket'):
  z=Z0;g=[(0,-150),(3,-150),(240,-26),(240,-3),(3,-3),(0,-3)];P=lambda x:np.array([f(x,z+b,c) for c,b in g]);uv=np.array(g,float)
  for x in(-1.5,1.5):poly(f'web{x}','blacksteel',P(x),uv,mat=S_)
  sheet('low','blacksteel',np.array([[f(x,z-150,3.),f(x,z-26,240.),f(x,z-3,240.)] for x in(-1.5,1.5)]),S_,.01,'u',1.)
  l=box(50,240,0,120);h=Fr(f(0,z-3,0),f.x,f.z) ;poly('arm','blacksteel',np.array([f(a,z-3,b) for a,b in l[:-1]]),l[:-1],mat=S_);l2=box(50,150,0,-75);poly('flange','blacksteel',np.array([f(a,z+b,3.) for a,b in l2[:-1]]),l2[:-1],mat=S_)
  if lod<2:sheet('armedge','blacksteel',np.array([[f(a,z-c_,b) for a,b in((-25,0),(-25,240),(25,240),(25,0))] for c_ in(0,3)]),S_,.01,'u',1.);sheet('flangeedge','blacksteel',np.array([[f(a,z+b,c_) for a,b in((-25,-3),(-25,-150),(25,-150),(25,-3))] for c_ in(0,3)]),S_,.01,'u',1.)
 for i,(a_,b_) in enumerate(((14,65),(-14,185))):wscrew(f'kscrew{k}{i}',Fr(f(a_,Z0-3,b_),f.x,f.z),i*.9+.3)
def brace(k,x,y,u):
 if lod>2:return
 u=A(*u,0);g=Fr(A(x,y,Z0),np.cross(UP,u),-UP);p=[(-24,0),(-24,1.5),(-13,1.5),(-10,16),(10,16),(13,1.5),(24,1.5),(24,0)] if lod<2 else [(-24,0),(-10,16),(10,16),(24,0)]
 with part(f'brace{k}',2,share='brace'):
  P=[np.array([g(a,-b if g.y[2]>0 else b,0)+u*e for a,b in p]) for e in(-430,430)];sheet('s','blacksteel',np.array(P),S_,.01,'v',.8)
  for e,q in zip('ab',P):poly('end'+e,'blacksteel',q,np.array(p),mat=S_)
 n_=np.cross(UP,u)
 for i,e in enumerate(np.linspace(-385,385,7)):wscrew(f'bscrew{k}{i}',Fr(A(x,y,Z0-1.5)+u*e+n_*(18.5 if i%2 else -18.5),u,-n_),.4+i*1.1)
# pedestals -------------------------------------------------------------------------------------------------------
def pedestal(k,x,y,n):
 "x, y: middle of the front face plane of the case. n points out of the drawers."
 f=wallfr(x,y,n);v=k%2;D_=700.;w=600.;top=701.
 with part(f'ped{k}',share=f'ped{v}'):
  o=box(w-6,top-12,0,(top+12)/2);holes=[box(560,312,0,172.5),box(560,312,0,512.5)] if lod<2 else []
  poly('front','steel',f(o[:-1,0],o[:-1,1],0),o[:-1],[(f(h[:-1,0],h[:-1,1],0),h[:-1]) for h in holes],S_)
  if lod<2:
   for i,h in enumerate(holes):loops(f'in{i}','dark',[(h,0),(h,-14)],f,S_,corners=False,dens=.5);poly(f'ine{i}','dark',f(h[:-1,0],h[:-1,1],-14),h[:-1],mat=B_)
  a=np.linspace(0,pi/2,3 if lod<2 else 2)
  for s in(-1,1):
   l=box(D_-6,top-12)[:-1];poly(f'side{s}','steel',np.array([f(s*w/2,(top+12)/2+b,-D_/2+a_*-s) for a_,b in l]),l,mat=S_)
   for e,c0 in(('f',0),('r',-D_)):q=[(s*(w/2-3+3*sin(t)),c0+(1 if e=='f' else -1)*(-3+3*cos(t))) for t in a];sheet(f'round{e}{s}','steel',np.array([[f(x_,z,c) for x_,c in q] for z in(12,top)]),S_,.5,'v',1.,(2,2))
  l=box(w,D_)[:-1]
  poly('foot','dark',np.array([f(a_,12,-D_/2+b) for a_,b in l]),l,mat=B_)
  l=box(w-6,top-12)[:-1];poly('back','steel',np.array([f(-a_,(top+12)/2+b,-D_) for a_,b in l]),l,mat=S_)
 for i,zc in enumerate((172.5,512.5)):
  z=17 if lod<3 else 4;g=f.at(0,zc,z)
  with part(f'drawer{k}{i}',share=f'drawer{v}{i}'):
   hw,hh=115,29;ho=[(rr(2*hw,2*hh,6,3) if lod<1 else rr(2*hw,2*hh,6,1) if lod<2 else box(2*hw,2*hh),15.,'dark')];slab('d','steel',579,319,4,2.5,16 if lod<2 else z,g,S_,ho if lod<3 else ())
  with part(f'pull{k}{i}',3,orient=False,share='pull'):
   if lod<3:
    q=[(rr(2*hw+10-2*d,2*hh+10-2*d,8-d,2),c) for d,c in((0,-.2),(0,1.2),(1.2,2.),(4.,2.),(5.2,-3))];loops('rim','alu',q,g,H_,tol=(.4,.5,.7)[lod],keep=(None,(0,2,4),(1,3))[lod],least=(2,(5,3,2)[lod]))
    t=np.linspace(-1,1,(6,4,3)[lod]);P=np.array([g(a_*(hw-.4),4,(3.5*(1-a_*a_))-4. if lod<2 else 1.) for a_ in t]);along('bar','alu',rr(30,4,0,1),P,g.y,caps=False,tol=.5,least=((6,4,2)[lod],5),mat=H_)
   else:t=np.linspace(-1,1,6);sheet('bar','alu',np.array([[g(a_*(hw-6),4+y,.8) for y in(15,-15)] for a_ in t]),H_,rows=(0,5),cols=(0,1)) # the bar alone, on the painted recess
 lock_(f'plock{k}',f.at(256,635,17))
 with part(f'badge{k}',2,share='badge'):l=box(52,11);g=f.at(-225,686,0);loops('e','alu',[(l,0),(box(51,10),.8)],g,H_,corners=False);q=box(51,10)[:-1];poly('p','badge',g(q[:,0],q[:,1],.8),q,mat=H_)
 if lod<3:
  for sx in(-1,1):
   for sy in(-40,-660):glide_(f'pglide{k}{sx}{sy}',f(sx*270,0,sy))
def lock_(name,f):lock(name,f,9.5,4.)
def lathe(*a,**k):
 "Turned part on the steel sheet."
 global M0
 M0=S_
 try:turn(*a,**k)
 finally:M0=H_
# overhead boxes and shelves --------------------------------------------------------------------------------------
def bin_(k,x,y,n):
 "x, y on the panel face; closed cabinet 1100 x 305 x 346 with its underside at 1169."
 f=wallfr(x-1.8*n[0],y-1.8*n[1],n,1169.);d=305.
 with part(f'bin{k}',share=f'bin{k%2}'):
  for s in(-1,1):
   l=box(d-16.6,346,0,173)[:-1];poly(f'cheek{s}','pale',np.array([f(s*550,b,(d+16.6)/2-a_*s) for a_,b in l]),l,mat=S_)
   if lod<1:P=np.array([[f(s*550,b,c) for b,c in((0,d),(346,d))],[f(s*548,b,c) for b,c in((0,d),(346,d))],[f(s*548,b,c) for b,c in((0,d-12),(346,d-12))]]);sheet(f'lip{s}','pale',P,S_,.01,'v',1.)
  e_=(d-12 if lod<1 else d);t=box(1100,e_-16.6)[:-1];q=(e_+16.6)/2;poly('top','pale',np.array([f(a_,346,q-b) for a_,b in t]),t,mat=S_);poly('low','pale',np.array([f(a_,0,q+b) for a_,b in t]),t,mat=S_)
  if lod<1:sheet('lipt','pale',np.array([[f(a_,b,c) for b,c in((346,d-12),(346,d),(344,d),(344,d-12))] for a_ in(-550,550)]),S_,.01,'u',1.)
  if lod<1:l=box(1100,346,0,173)[:-1];poly('behind','dark',np.array([f(a_,b,d-12) for a_,b in l]),l,mat=B_)
 with part(f'bindoor{k}',share=f'bindoor{k%2}'):
  if lod<2:slab('d','pale',1091,318,3,2.5,13,f.at(0,184,d+2),S_);G_=[(24.5,d-6),(8,d-6),(5.17,d-4.83),(4,d-2),(4,d+6),(6,d+8),(7.6,d+7.4),(6,d+5),(6,d-1),(6.88,d-3.12),(9,d-4),(24.5,d-4),(24.5,d-6)];sheet('grip','pale',np.array([[f(a_,b,c) for b,c in G_] for a_ in(-540,540)]),S_,.5,'u',1.,(2,3));[poly(f'gripend{a_}','pale',np.array([f(a_,b,c) for b,c in G_[:-1]]),A(*G_[:-1]),mat=S_) for a_ in(-540,540)]
  else:l=box(1100,346,0,173)[:-1];poly('face','pale',f(l[:,0],l[:,1],d),l,mat=S_)
 lock_(f'binlock{k}',f.at(0,44,d+2 if lod<2 else d))
def shelf(k,x,y,n):
 "Pressed shelf 1100 x 330 with three long rolled slots, on two brackets hooked in the panel."
 f=wallfr(x-2.8*n[0],y-2.8*n[1],n,1153.);d=330.
 with part(f'shelf{k}',share=f'shelf{k%2}'):
  g=Fr(f(0,40,d/2),f.x,-f.z);a=np.linspace(0,pi/2,4);o=rr(1100,d,4,2);R=[(inset(o,4*(1-sin(t))) if t<1.5 else o,-4*(1-cos(t))) for t in a]+[(o,-40.),(inset(o,.8),-40.)]
  c=loops('lip','pale',R,g,S_,corners=False,tol=(1.,1.,.9,.6)[lod],keep=(None,(0,3,4,5),(0,4,5),(0,4))[lod],least=(2,5 if lod<1 else 2));l=R[0][0][c[:-1]];S=[]
  if lod<3:
   for i in range(3):q=rr(830,26,13,4)+(0,(i-1)*82);p=inset(q,.8);e=loops(f'slot{i}','pale',[(q,0),(p,-1.6),(p,-6)],g,S_,corners=False,tol=(1.,3.4,1.6)[lod],keep=(None,(0,2),(0,2))[lod],least=(2,5 if lod<1 else 3 if lod<2 else 2));S.append((q[e[:-1]],p[e[:-1]]))
  poly('top','pale',g(l[:,0],l[:,1],0),l,[(g(q[:,0],q[:,1],0),q) for q,_ in S],S_)
  i_=inset(o,.8) if lod<2 else rr(1100-9.6,d-9.6,.3,2) if lod<3 else o;l=i_[c[:-1]];z=-6. if lod<3 else -40.;poly('under','pale',g(l[:,0],l[:,1],z),l,[(g(q[:,0],q[:,1],z),q) for _,q in S],S_,dens=.5)
  if lod<3:sheet('inlip','pale',np.array([g(i_[:,0],i_[:,1],z),g(*(inset(o,.8).T),-40)]),S_,.8,'u',.5,rows=(0,1),cols=c)
 if lod<3:
  for s in(-1,1):
   with part(f'shelfarm{k}{s}',share='shelfarm'):l=box(35,270,s*531,144);loops('e','pale',[(l,14.),(l,25.)],f,S_,corners=False);poly('p','slotarm',f(l[:-1,0],l[:-1,1],25.),l[:-1],mat=S_)
def model():
 for i,(m,u) in enumerate(RUN):panel(i,m,u)
 for j,(m,u) in enumerate((((-1950,0),(1,0)),((1950,0),(1,0)),((0,-1950),(0,1)),((0,1950),(0,1)))):channel(j,m,u)
 square('endpost',3900,0,100,14,1597,False);square('middle',0,0,96,3,1598,True)
 e=50.;q=1950.;s=1956.;w=3850.
 # corner tops: two wall sides, two 900 ends, straight 45 degree front (edge index 2)
 for k,(sx,sy) in enumerate(((-1,-1),(1,-1),(1,1))):
  K_=(6,4,2,1)[lod];ar=[(q-160*sin(t),1110-160*cos(t)) for t in np.linspace(0,pi/4,K_+1)];L=[(e,e),(q,e)]+ar+[(b,a) for a,b in ar[::-1]]+[(e,q)];L=[(sx*a,sy*b) for a,b in L]
  if sx*sy<0:L=[L[0]]+L[1:][::-1]
  h=(sx*298,sy*302);board(f'corner{k}',L,tuple(range(2,2*K_+3)),f'corner{k}',h);ring_part(f'ring{k}',*h,np.degrees(np.arctan2(-sy,-sx))-90)
  for j,(a,n) in enumerate(((620,0),(1420,0),(1020,1))):
   if n==0:bracket(f'c{k}{j}',wallfr(sx*a,sy*50,(0,sy)))
   else:bracket(f'c{k}{j}',wallfr(sx*50,sy*a,(sx,0)))
 # straight tops: along x (front edge away from the panel) and along y
 for k,(ax,s1,s2) in enumerate((('x',-1,-1),('y',-1,-1),('y',-1,1),('x',1,-1),('x',1,1),('y',1,1))):
  a0,a1=sorted((s1*s,s1*w));b0,b1=sorted((s2*e,s2*950))
  L=[(a0,b0),(a1,b0),(a1,b1),(a0,b1)] if ax=='x' else [(b0,a0),(b1,a0),(b1,a1),(b0,a1)];front={('x',-1):0,('x',1):2,('y',-1):3,('y',1):1}[(ax,s2)]
  if k==4:L=[(a0,b1),(a0,b0),(a1,b0),(a1,b1)];front=3
  board(f'straight{k}',L,(front,),f'straight{k%3}',turned=k==4,mir=((-1,1),(1,-1),(1,-1),(1,1),(1,1),(1,1))[k]);mid_=s1*2630;brace(k,*((mid_,s2*520) if ax=='x' else (s2*520,mid_)),(1,0) if ax=='x' else (0,1))
  for j,a in enumerate((2330,2900)):bracket(f's{k}{j}',wallfr(s1*a,s2*50,(0,s2)) if ax=='x' else wallfr(s2*50,s1*a,(s2,0)))
  for j,a in enumerate((1800,2100)):legs(2*k+j,*((s1*a,s2*448) if ax=='x' else (s2*448,s1*a)),(0,1) if ax=='x' else (1,0))
 for k,(x,y,n) in enumerate(((-3402,-824,(0,-1)),(-836,-3464,(-1,0)),(836,3424,(1,0)),(850,-3417,(1,0)),(3388,-824,(0,-1)),(3506,855,(0,1)))):pedestal(k,x,y,n)
 for k,(x,y,n) in enumerate(((-51,-2799,(-1,0)),(51,-2800,(1,0)),(51,2799,(1,0)))):bin_(k,x,y,n)
 for k,(x,y,n) in enumerate(((-2900,-51,(0,-1)),(2900,-51,(0,-1)),(2900,51,(0,1)))):shelf(k,x,y,n)
