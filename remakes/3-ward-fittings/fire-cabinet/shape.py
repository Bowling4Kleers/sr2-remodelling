"""Wall case of the ward's extinguisher (SR2 objects 1476 and 1477). Millimetres, z 0 at the lower edge, x 0 in the middle, wall at y 134, front toward -y.
Size, wide lower rail, narrow upper rail, pane place and the high floor are the game's. Folded box with its own front frame, hinged glazed door, rubber round the pane, square pull and roller catch follow the photographed
JL Industries Ambassador 1013F10; the red sticker follows the photographed Strike First case."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
M0='Body';PIECE=3000;EN='enamel';IN='inner';RB='rubber';CH='chrome'
nn=lambda *v:v[min(lod,len(v)-1)]
HW,HT,DP=216.,739.,267.;YB=134.;ZF=87. # half width, height, depth, wall, inner floor
FR=Fr((0,YB,0),(1,0,0),(0,0,1)) # c runs from the wall to the front
def rect(x0,x1,z0,z1,r=.8,n=1):q=rr(x1-x0,z1-z0,r,n) if lod<1 else box(x1-x0,z1-z0);return q+[(x0+x1)/2,(z0+z1)/2]
def flat(name,kind,fr,L,z=0,dens=1.,holes=(),mat='Body'):q=np.asarray(L,float);poly(name,kind,fr(q[:,0],q[:,1],z),q,[(fr(np.asarray(h)[:,0],np.asarray(h)[:,1],z),np.asarray(h)) for h in holes],mat=mat,dens=dens)
cr=lambda q:np.delete(q,-2,0)[:-1] if lod<1 else q[:-1] # corners only, without the spare middle point of the lower side
OX,OZ0,OZ1=192.,24.,733. # hole of the frame; the door stands in it with 2 mm air
def case():
 O=rect(-HW,HW,0,HT,1.);b=1.8;ins=lambda q,d:q*[(HW-d)/HW,(HT-2*d)/HT]+[0,d];I=rect(-OX,OX,OZ0,OZ1,.6)
 with part('case',orient=False):
  a=np.linspace(0,pi/2,4) if lod<1 else [0,pi/2] if lod<2 else [pi/2];R=[(O,0.)]+[(ins(O,b-b*cos(t)),DP-b+b*sin(t)) for t in a] if lod<2 else [(O,0.),(O,DP)]
  c=loops('side',EN,R,FR,corners=True,least=(len(R),5))
  if 1:
   f=R[-1][0];flat('front',EN,FR,f[c[:-1]],DP,holes=[cr(I)])
   if lod<3:loops('return',EN,[(I,DP),(I,DP-17.)],FR,least=(2,5),dens=.7)
 with part('inside',orient=False):
  J=rect(-HW+1.2,HW-1.2,ZF,HT-1.2,.01,1) if lod<2 else rect(-HW+3,HW-3,ZF,HT-3)
  loops('walls',IN,[(J,DP-1.2),(J,1.2)],FR,least=(2,5),dens=.42);flat('back',IN,FR,cr(J),1.2,dens=.42)
 if 1:
  with part('sill',3,face=(0,-1,0)):flat('s',IN,FR,box(2*HW-2.4,ZF-20,0,ZF/2+10)[:-1],DP-19,dens=.55) # folded front of the raised floor, behind the door rail
def door():
 D=rect(-OX+2,OX-2,OZ0+2,OZ1-2,1.);N=rect(-164,164,90,719,.8);cx,cz=0.,(OZ0+OZ1)/2;ins=lambda q,d:(q-[cx,cz])*[(190-d)/190,(352.5-d)/352.5]+[cx,cz];b=1.6
 with part('door',orient=False):
  if lod>2:flat('face',EN,FR,D[:-1],DP+.3,holes=[cr(N)]);loops('hole',EN,[(N,DP+.3),(N,DP-5.)],FR,least=(2,5))
  a=np.linspace(0,pi/2,4) if lod<1 else [0,pi/2];R=[(D,DP-15.8)]+[(ins(D,b-b*cos(t)),DP+.3-b+b*sin(t)) for t in a] if lod<2 else [(D,DP-15.8),(D,DP+.3)]
  if lod<3:c=loops('edge',EN,R,FR,least=(len(R),5));f=R[-1][0];flat('face',EN,FR,f[c[:-1]],DP+.3,holes=[cr(N)]);loops('hole',EN,[(N,DP+.3),(N,DP-9. if lod<2 else DP-5.)],FR,least=(2,5))
  if lod<2:flat('rear',IN,FR,cr(D)[::-1],DP-15.8,holes=[cr(N)],dens=.25);loops('hole_in',IN,[(N,DP-9.),(N,DP-15.8)],FR,least=(2,5),dens=.6)
 # rubber channel round the pane, butted in the middle below
 G=lambda d:rect(-164+d,164-d,90+d,719-d,.8+.0*d)
 with part('gasket',3,orient=False):
  R=[(G(0),DP-5.2),(G(1.),DP-4.4),(G(3.8),DP-4.4),(G(5.),DP-5.4),(G(5.),DP-6.2)] if lod<1 else [(G(0),DP-4.6),(G(5.),DP-4.6),(G(5.),DP-6.2)] if lod<2 else [(G(0),DP-5.),(G(5.),DP-5.)] if lod<3 else [(G(0),DP-5.),(G(5.),DP-5.)]
  loops('g',RB,R,FR,tol=.2,least=(len(R),5));
  if lod<1:loops('g2',RB,[(G(5.),DP-9.2),(G(5.),DP-10.4),(G(0),DP-11.)],FR,tol=.2,least=(3,5))
def pane():
 q=rect(-161,161,93,716,.5)[:-1] if lod<3 else rect(-164,164,90,719)[:-1];PZ=DP-6.2
 with part('pane'):flat('front','pane',FR,q,PZ,mat='Clear')
 if lod<3:
  with part('pane_rear',2,face=(0,1,0)):poly('rear','pane_in',FR(q[::-1][:,0],q[::-1][:,1],DP-9.2),q[::-1]*[-1,1],mat='Clear',dens=.35)
 if 1:
  g=FR.at(6,152,PZ+nn(.12,.2,.4,.9),-1.4)
  with part('sign',3,face=(0,-1,0)):flat('s_top','sign',g,rr(200,66,3,nn(3,1))[:-1],0,dens=1.25)
def fittings():
 if 1:
  # piano hinge: one long barrel in the gap at the left
  with part('hinge',3):turn('h',EN,[(0,-352),(2.6,-352),(2.6,352),(0,352)],Fr((-OX+.4,YB-DP-1.2,(OZ0+OZ1)/2),(1,0,0),(0,1,0)),12,tol=.8,least=(6,5,4,4)[lod],dens=1.2)
 # square bent pull on two feet
 g=FR.at(177,370,DP+.3);e=51.;H=27.
 q=7.;tt=np.linspace(0,pi/2,nn(5,3,2,2));PP=[g(0,-e,-.2)]+[g(0,-e+q-q*cos(t),H-4-q+q*sin(t)) for t in tt]+[g(0,e-q+q*sin(t),H-4-q+q*cos(t)) for t in tt]+[g(0,e,-.2)] # one bar, bent at both ends
 if lod>2:PP=[g(0,-e,-.2),g(0,-e,H-4),g(0,e,H-4),g(0,e,-.2)]
 sq=ring(9,8,1.2 if lod<1 else .01,2 if lod<1 else 1);sq=np.delete(sq,-2,0)
 with part('pull',3):along('p',CH,sq,PP,[(1,0,0)]*len(PP),caps=False,tol=.001,least=(len(PP),len(sq)))
 for s in(-1,1) if lod<3 else ():
  with part(f'pull_foot{s}',2,face=(0,-1,0) if lod>1 else None):
   if lod<2:plate('f',CH,rr(14,17,2,nn(2,1)),1.6,g.at(0,s*e,0),.5)
   else:L_=box(14,17)[:-1];poly('f_top',CH,g.at(0,s*e,0)(L_[:,0],L_[:,1],1.6),L_)
  screw(f'pull_screw{s}',Fr((177,YB-DP+15.6,370+s*e),(1,0,0),(0,0,-1)),3.5,2.4)
 if lod<3:
  with part('catch',2,face=(0,1,0) if lod>1 else None):
   k_=Fr((177,YB-DP+17.2,385),(1,0,0),(0,0,-1))
   if lod<2:plate('c','zinc',rr(22,34,2,1),1.4,k_,.3)
   else:L_=box(22,34)[:-1];poly('c_top','zinc',k_(L_[:,0],L_[:,1],1.4),L_)
  with part('catch_arm',2):along('a','zinc',box(12,1.),[(186,YB-DP+18.2,385),(180,YB-DP+20,385),(170,YB-DP+22.8,385)],(0,0,1),tol=.2,least=(3,5))
  with part('roller',2):turn('r','roller',[(0,-7),(4.2,-7),(4.2,7),(0,7)],Fr((170,YB-DP+20.8,385),(1,0,0),(0,1,0)),12,tol=.8)
  for i,(x,z) in enumerate(((-150,150),(150,150),(-150,676),(150,676))):
   g=Fr((x,YB-1.2,z),(1,0,0),(0,0,1)).at(turn=(17,64,-31,8)[i])
   with part(f'washer{i}',2):turn('w','zinc',[(9.5,-.1),(9.2,1.6),(0,1.6)],g,16,tol=1.4)
   screw(f'wall_screw{i}',g.at(0,0,1.5),4.75,3.2)
  with part('mat',2):plate('m',RB,rr(300,180,10,nn(3,1)),4,Fr((6,YB-124,ZF+.2),(1,0,0),(0,1,0)).at(turn=1.5),.8)
 if lod>2:q=box(300,180)[:-1];g=Fr((6,YB-124,ZF+.2),(1,0,0),(0,1,0)).at(turn=1.5);h=part('mat',3,face=(0,0,1))
 if lod>2:
  with h:poly('m_top',RB,g(q[:,0],q[:,1],1.2),q)
def model():case();door();pane();fittings()
