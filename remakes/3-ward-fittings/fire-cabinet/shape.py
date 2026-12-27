"""Wall case of the ward's extinguisher (SR2 objects 1476 and 1477). Millimetres, z 0 at the lower edge, x 0 in the middle, wall at y 134, front toward -y.
Size, wide lower rail, narrow upper rail, pane place and the high floor are the game's. Folded box with its own front frame, hinged glazed door, flat bar pull, glass clips and roller catch follow
the JL Industries Ambassador 1013F10 and its replacement parts sheet; the red sticker follows the photographed Strike First case."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
M0='Body';PIECE=3000;EN='enamel';IN='inner';CH='chrome'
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
  loops('walls',IN,[(J,DP-17.),(J,1.2)],FR,least=(2,5),dens=.42);flat('back',IN,FR,cr(J),1.2,dens=.42);x_,t_=abs(J[0,0]),J[:,1].max()
  if lod<3:flat('rim',IN,FR,[(-x_,ZF),(-x_,t_),(x_,t_),(x_,ZF),(OX,ZF),(OX,OZ1),(-OX,OZ1),(-OX,ZF)],DP-17.,dens=.42) # tub flange behind the frame
 if 1:
  with part('sill',3,face=(0,-1,0)):flat('s',IN,FR,box(2*HW-2.4,ZF-20,0,ZF/2+10)[:-1],DP-17,dens=.55) # folded front of the raised floor, behind the door rail
def door():
 D=rect(-OX+2,OX-2,OZ0+2,OZ1-2,1.);N=rect(-164,164,90,719,.8);cx,cz=0.,(OZ0+OZ1)/2;ins=lambda q,d:(q-[cx,cz])*[(190-d)/190,(352.5-d)/352.5]+[cx,cz];b=1.6
 W=rect(-175.5,175.5,80.5,725,.5) # inner walls of the folded channel round the door
 with part('door',orient=False):
  a=np.linspace(0,pi/2,4) if lod<1 else [0,pi/2];R=[(D,DP-15.8)]+[(ins(D,b-b*cos(t)),DP+.3-b+b*sin(t)) for t in a] if lod<2 else [(D,DP-15.8),(D,DP+.3)]
  if lod<3:c=loops('edge',EN,R,FR,least=(len(R),5));f=R[-1][0];f=f[c[:-1]]
  else:f=D[:-1]
  flat('face',EN,FR,f,DP+.3,holes=[cr(N)]);loops('hole',EN,[(N,DP+.3),(N,DP-.9)],FR,least=(2,5))
  if lod<2:loops('pan',IN,[(N,DP-.9),(W,DP-.9),(W,DP-15.8),(D,DP-15.8)],FR,least=(4,5),dens=.35)
def pane():
 q=(box(349,642,0,403) if lod<3 else box(328,629,0,404.5))[:-1];PZ=DP-1.
 with part('pane'):flat('front','pane',FR,q,PZ,mat='Clear')
 if lod<3:
  with part('pane_rear',2,face=(0,1,0)):poly('rear','pane_in',FR(q[::-1][:,0],q[::-1][:,1],PZ-2.3),q[::-1]*[-1,1],mat='Clear',dens=.35)
 g=FR.at(6,152,PZ+nn(.12,.2,.4,.7),-1.4)
 with part('sign',3,face=(0,-1,0)):flat('s_top','sign',g,rr(152.4,50.8,2,nn(3,1))[:-1],0,dens=1.6)
ZM=(OZ0+OZ1)/2 # the maker sets pull and catch at half height of the door
def fittings():
 # piano hinge: one long barrel in the gap at the left, half inch knuckles
 with part('hinge',3):turn('h',EN,[(0,-352),(2.2,-352),(2.2,352),(0,352)],Fr((-OX+.4,YB-DP-1.,ZM),(1,0,0),(0,1,0)),12,tol=.8,least=(6,5,4,4)[lod],dens=1.2)
 # flat bar pull on two square feet, 4 in between the screws, 7/8 in deep
 O=54.8;I=46.8;U=[(-O,0),(-I,0),(-I,14.2),(I,14.2),(I,0),(O,0),(O,22.2),(-O,22.2)]
 U=np.array(U+U[:1],float)
 with part('pull',3):plate('p',CH,U,9.,Fr((172.5,YB-DP-.3,ZM),(0,0,1),(0,-1,0)),.7 if lod<1 else 0,tol=.001)
 if lod>2:return
 B=YB-DP+15.8 # rear of the door channel
 for s in(-1,1):screw(f'pull_screw{s}',Fr((182.5,B,ZM+s*50.8),(1,0,0),(0,0,-1)),3.9,2.3)
 # zinc angles screwed to the rear of the channel; their long leg reaches forward and presses on the pane
 for i,(sx,z) in enumerate(((1,ZM-215),(1,ZM+215),(-1,ZM-215),(-1,ZM+215))):
  X=sx*173.9
  with part(f'clip{i}',2):along('c','zinc',box(26.,1.),[(sx*186.,B+.5,z),(X,B+.5,z),(X,YB-DP+3.35,z)],(0,0,1),tol=.001,least=(3,5))
  screw(f'clip_screw{i}',Fr((sx*180.5,B+1.,z),(1,0,0),(0,0,-1)),4.,2.4)
 # roller catch, as photographed: one folded sheet with slotted ears, two cheeks with round ends and a long slot, a short roof; the nylon roller rides on a pin in the slots
 k_=Fr((183,B,ZM),(1,0,0),(0,0,-1))
 with part('catch',2):
  for s in(-1,1):
   E_=np.array([(-9.5,7.6),(6.5,7.6),(6.2,16.4),(4.4,18.2),(-5.5,18.2),(-9.5,13.)] if lod<1 else [(-9.5,7.6),(6.5,7.6),(5.,18.2),(-6,18.2)])*[1,s];E_=E_[::s];E_=np.vstack([E_,E_[:1]])
   if lod<2:plate(f'ear{s}','zinc',E_,1.2,k_,.2 if lod<1 else 0,holes=[(rr(10.,3.8,1.8,3)+[-2.6,s*12.9])[::-1]] if lod<1 else [])
   else:L_=E_[:-1];poly(f'ear_top{s}','zinc',k_(L_[:,0],L_[:,1],1.2),L_)
   t=np.linspace(-pi/2,pi/2,nn(7,3,3));A_=np.array([(-9.5,.2),(6.2,.2)]+[(9.6+4.2*cos(q),7.3+4.2*sin(q)) for q in t]+[(-9.5,11.5)]);A_=np.vstack([A_,A_[:1]])
   q=Fr(k_(0,s*7.95+.55,0),k_.x,k_.z)
   if lod<2:plate(f'cheek{s}','zinc',A_,1.1,q,0,holes=[(rr(12.6,4.2,2.,3)+[5.4,7.3])[::-1]] if lod<1 else [])
   else:poly(f'cheek{s}','zinc',Fr(k_(0,s*8.5,0),k_.x*-s,k_.z)(-A_[:-1,0]*s,A_[:-1,1],0)[::-s],A_[:-1][::-s])
   if lod<1:q=Fr(k_(9.6,s*8.5,7.3),k_.x*-s,k_.z);c_=circle(1.9,n=8);sheet(f'pin{s}','zinc',np.array([q(c_[:,0]*w,c_[:,1]*w,z) for w,z in((1,-.3),(.8,.6))]),tol=.001,least=(2,9));poly(f'pin_top{s}','zinc',q(c_[:-1,0]*.8,c_[:-1,1]*.8,.6),c_[:-1])
  R_=np.array([(-9.5,-8.5),(1.,-8.5),(1.,8.5),(-9.5,8.5),(-9.5,-8.5)]);plate('roof','zinc',R_,1.1,Fr(k_(0,0,11.5),k_.x,k_.y),nn(.4,0,0))
 with part('roller',2):
  turn('r','roller',[(0,-6.5),(5.4,-6.5),(6.,-5.8),(5.5,0),(6.,5.8),(5.4,6.5),(0,6.5)] if lod<1 else [(0,-6.5),(6.,-6.5),(6.,6.5),(0,6.5)],Fr(k_(9.6,0,7.3),k_.z,k_.x),12,tol=.6)
  if lod<1:along('stem','roller',box(9.,6.),[k_(-7,0,7.3),k_(5.,0,7.3)],(0,0,1),tol=.001,least=(2,5)) # nylon tongue behind the roller
 for s in(-1,1):screw(f'catch_screw{s}',k_.at(-1.4,s*12.9,1.2),4.,2.4)
 for i,(x,z) in enumerate(((-150,150),(150,150),(-150,676),(150,676))):screw(f'wall_screw{i}',Fr((x,YB-1.2,z),(1,0,0),(0,0,1)).at(turn=(17,64,-31,8)[i]),4.6,2.7)
def model():case();door();pane();fittings()
