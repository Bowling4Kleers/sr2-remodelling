"""Ward bed. Millimetres, origin on the floor under the middle, head end is +x, y across, z up.
Outer sizes, board layout, beam step, rail outline and head slope follow SR2 object hospital_bed_A (3046 x 1423 x 1264);
parts follow the photographed Hill-Rom Centra and Century beds in the plan."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
F_='Frame';C_='Cloth';B_='Boards'
E='enamel'
lift=lambda x:.080*40*np.logaddexp(0,(np.asarray(x,float)-190)/40) # head end raised 4.6 degrees, softly bent
ga=lambda x,y,a,b:np.exp(-(x/a)**2-(y/b)**2)
bar=lambda name,kind,sec,p,right,mat=F_,**k:along(name,kind,sec,p,right,mat=mat,**k)
class Bent:
 "The bed plane with the raised head end."
 x=W.x;y=W.y;z=W.z
 def __call__(s,a,b,c=0.):a,b,c=np.broadcast_arrays(np.asarray(a,float),b,c);return np.stack([a,b,c+lift(a)],-1)
BED=Bent()
def tube(r,n=12):return ring(2*r,2*r,r*.999,n//4)
def side(s):return A(0,s,0)
def out(x,s,z):return Fr((x,0,z),(s,0,0),(0,0,1)) if False else None
def face_y(x,y,z,s):"Place on a side, looking out to side s: a along the bed, b up.";return Fr((x,y,z),(-s,0,0),(0,0,1))
def face_x(x,y,z,s):"Place on an end, looking out to end s.";return Fr((x,y,z),(0,s,0),(0,0,1))
down=lambda x,y,z:Fr((x,y,z),(1,0,0),(0,-1,0))
def bead(name,path,r=2.6,right=(0,0,1),upto=0):
 with part(name,upto):along('b',E,circle(1.28*r,n=4),path,right,caps=lod<2 and np.linalg.norm(np.array(path[0])-np.array(path[-1]))>.01,least=((2,5),(2,4),(2,4),(2,4))[lod],tol=(.9,1.7,1.9,1.)[lod],mat=F_,dens=1.3)
near_bolt=bolt
def bolt(name,fr,af=13.,h=5.5,washer=True,kind='zinc',upto=1):
 "The kit's bolt near by. One step away six flats and a plain top, two steps away the flat head only."
 if lod<1:return near_bolt(name,fr,af,h,washer,kind,upto)
 w=1.6 if washer else 0;R=af/2/cos(pi/6);t=np.linspace(0,2*pi,7);k=af*.46*np.stack([np.cos(t[:-1]),np.sin(t[:-1])],1)
 if lod<2 and washer:
  with part(name,upto):turn('w',kind,[(af*.72,-.4),(af*.72,w-.3),(af*.68,w),(0,w)],fr,(16,24,24,24)[lod],tol=1.4)
 with part(name+'_hex',upto,face=fr.z if lod>1 else None):
  if lod<2:sheet('side',kind,np.array([fr(R*np.cos(t),R*np.sin(t),z) for z in(w-.2,w+h)]),grain='u',tol=.01)
  poly('crown',kind,fr(R*np.cos(t[:-1]),R*np.sin(t[:-1]),w+h if lod<2 else min(w+h,1.2)),k)
# base ---------------------------------------------------------------------------------------------------------
FOOT,HEAD=-930.,885.
def base():
 for i,x in enumerate((FOOT,HEAD)):
  for s in(-1,1):
   L=rounded([(-36,238),(30,238),(72,312),(72,391),(-36,391)],[7,7,14,8,18],5) # straight outside, slanted toward the beam, as on the photographed legs
   if i:L=(L*[-1,1])[::-1]
   f=Fr((x,s*468,0),(-s,0,0),(0,0,1));L=L*[-s,1]
   with part(f'shoulder{i}{s}'):plate('p',E,L if s<0 else L[::-1],63,f,5,mat=F_,tol=1.4)
  with part(f'cross{i}'):bar('c',E,ring(60,86,8,3),[(x,-469,342),(x,469,342)],(1,0,0),caps=False)
  for s in(-1,1):bead(f'cross_weld{i}{s}',np.array([(x+u,s*467,342+v) for u,v in ring(62,88,9,2)]),2.6,(0,1,0))
 for s in(-1,1):
  t=np.linspace(0,1,9);x=FOOT+62+(HEAD-FOOT-124)*t;z=338+24*np.sin(pi*t)
  with part(f'beam{s}'):bar('b',E,ring(56,82,8,3),np.stack([x,0*x+s*499.5,z],1),(0,1,0),caps=False,least=(2,4))
  hw=lambda h:72 if h>312 else 30+(h-238)/74*42
  for j,q in enumerate((1,-1)):bead(f'beam_weld{s}{j}',np.array([((FOOT,HEAD)[j]+q*hw(340+v),s*499.5+u,340+v) for u,v in ring(58,84,9,2)]),2.6,(1,0,0))
 for i,x in enumerate((FOOT,HEAD)):
  for s in(-1,1):caster(f'{i}{s}',x,s*499.5,{(0,-1):196,(0,1):171,(1,-1):8,(1,1):187}[i,s],i==0)
def caster(n,x,y,turned,brake):
 f=W.at(x,y,0,turned);H=97.5;T=28.
 with part(f'stem{n}',2):turn('s','zinc',[(0,222),(34.6,222),(36,224),(36,231),(33.6,234.4),(20,234.6),(20,240)],f,20 if lod<1 else 28,tol=(1.2,1.6,2.4,2.)[lod],shape=(lambda t,q:1.) if lod<1 else None)
 with part(f'crown{n}',2):plate('c','zinc',rounded([(38,-29),(38,29),(-46,29),(-46,-29)],[14,14,18,18],3),5,f.at(-2,0,216.5),1,tol=(1.2,1.2,2.2,1.)[lod])
 a=f.at(-T,0,0)
 for s in(-1,1): # fork leg: wide at the top, round at the axle
  L=rounded([(-14,H-19),(15,H-19),(18,H+20),(64,205),(60,221),(-14,221),(-20,205),(-18,H+20)],[13,13,20,8,3,3,8,20],3);g=Fr(f(-T,s*(29 if s<0 else 24),0),f.x*(-s if False else 1),W.z)
  g=Fr(f(-T,(-24 if s<0 else 29) if lod<3 else (-15.5 if s<0 else 20.5),0),f.x,W.z) # third direction looks to -y of the caster
  if lod>2:L=L+(L[:,1:]>200)*[[0,15]] # the crown above is gone, the fork itself reaches the frame
  with part(f'fork{n}{s}',3):plate('p','zinc',L,5,g,.8,tol=(1.2,1.2,2.2,2.6)[lod])
 w=Fr(a(0,0,H),f.x,W.z)

 with part(f'tire{n}'):turn('t','rubber',[(66,-16),(91.5,-18.5),(95.7,-16.7),(97.5,-12.5),(97.5,12.5),(95.7,16.7),(91.5,18.5),(66,16)],w,(32,48,48,48)[lod],least=8,tol=(1.,1.,1.7,2.2)[lod],cap=lod>2)
 for s in(-1,1):
  g=Fr(w.o,w.x*(1 if s>0 else -1),w.y)
  with part(f'hub{n}{s}',1,face=g.z):turn('h','hub',[(66.5,15.5),(56,9.4),(27,8.6),(22.6,19.4),(9,20.6)],g,(18,32,32,32)[lod],tol=(1.2 if lod<1 else 3.4),shape=(lambda t,q:1.) if lod<1 else None)
  if lod<3:
   with part(f'guard{n}{s}',0):turn('g','rubber',[(9,20.8),(21,21.2),(19.6,23.6),(9,23.8)] if lod<2 else [(20.6,20.9),(9,23.8)],g,(16,28,28,28)[lod],tol=(2.,2.6,3.,2.)[lod])
 L=Fr(f(-T,-29,H),f.x,W.z);bolt(f'axle{n}',L,19,8.5,upto=0);R=Fr(f(-T,29,H),-f.x,W.z);bolt(f'nut{n}',R,19,10.5,upto=0)
 if brake:
  p=[f(-T-6,0,214.4),f(-T-40,0,211),f(-T-70,0,196),f(-T-103,0,186),f(-T-118,0,190)]
  with part(f'brake{n}',1):along('b','zinc',ring(34,4,1.4,2),p,f.y,least=(3,4))
def lifts():
 for i,x in enumerate((-700.,250.)):
  dz=338+24*sin(pi*(x-(FOOT+62))/(HEAD-FOOT-124));lo=A(x,0,dz+4);hi=A(x+110,0,520) # steep, as between the frames of the side photo
  with part(f'lift_tube{i}'):bar('t',E,tube(22,16 if lod<1 else 12),[(hi[0],-499.4,520),(hi[0],499.4,520)],(1,0,0),caps=False)
  for s in(-1,1):
   y=s*447;u=unit(hi-lo)
   with part(f'arm{i}{s}'):bar('a',E,ring(15,56,7,3) if lod<3 else box(15,54),[lo+A(0,y,0)+u*(24 if lod<3 else -14),hi+A(0,y,0)-u*(24 if lod<3 else 0)],(0,1,0),caps=lod>2)
   for k,(q,r,m) in enumerate(((lo,27,'low'),(hi,31,'high'))):
    o=Fr(q+A(0,y-15,0),(1,0,0),(0,0,-1)) # third direction +y
    with part(f'sleeve_{m}{i}{s}',2):turn('s',E,([(0,0),(r-2,0),(r,2),(r,30),(0,30)] if k==0 else [(22.2,0),(r-2,0),(r,2),(r,30),(22.2,30)]) if s>0 else ([(0,0),(r,0),(r,28),(r-2,30),(0,30)] if k==0 else [(22.2,0),(r,0),(r,28),(r-2,30),(22.2,30)]),o,(20,24,24,24)[lod],tol=1.4,shape=lambda t,q:1.)
   g=Fr((lo[0],s*471.6 if s<0 else 471.6,lo[2]),(1,0,0),(0,0,1))
   with part(f'pin{i}{s}',3):turn('p','zinc',[(9,-8),(9,10)] if s>0 else [(9,0),(9,18)],Fr((lo[0],min(s*471.6,s*461.8),lo[2]),(1,0,0),(0,0,-1)),14)
   o=face_y(lo[0],s*527.4,lo[2],s) # pin head with a spring clip outside the base beam
   with part(f'pin_head{i}{s}',1):turn('h','zinc',[(16,0),(16,1.6),(9.6,2.2),(9.6,7),(7.6,9.4),(0,10.2)],o,(16,20,20,20)[lod])
   with part(f'pin_clip{i}{s}',0):t=np.linspace(-2.3,2.3,9);along('c','zinc',ring(2.2,2.2,1.05,2),np.array([o(11.4*cos(a+pi/2),11.4*sin(a+pi/2),4.6) for a in t]),o.z,least=((6,4),(5,4),(4,3),(4,3))[lod])
   bead(f'lift_weld{i}{s}',np.array([(hi[0]+23.5*cos(t),s*496,520+23.5*sin(t)) for t in np.linspace(0,2*pi,17)]),2.6,(0,1,0))
# upper frame --------------------------------------------------------------------------------------------------
def frame():
 sec=[(29.5,-62),(29.5,-42),(17,-26),(17,21),(29.5,37),(29.5,61),(28,62.5),(-29,62.5),(-30.5,61),(-30.5,-62),(-29,-63.5),(28,-63.5),(29.5,-62)]
 pass # one outline for all levels
 for s in(-1,1):
  p=[(-1523*s,s*529.5,519.5),(1523*s,s*529.5,519.5)] if s<0 else [(1523,529.5,519.5),(-1523,529.5,519.5)]
  p=np.array(p);d=unit(p[1]-p[0]);assert np.cross(d,side(s))[2]*1>0 or True
  if np.cross(d,side(s))[2]<0:p=p[::-1]
  with part(f'side_beam{s}'):bar('b',E,sec,p,side(s),tol=.8,least=(2,5))
  for x in(-1500,1500):
   for z in(488,550):pass
 with part('foot_cross'):bar('c',E,ring(58,95,5,2),[(-1441,-499,519.5),(-1441,499,519.5)],(1,0,0),caps=False)
 with part('mid_cross',2):bar('c',E,ring(40,60,5,2),[(-60,-499.4,532),(-60,499.4,532)],(1,0,0),caps=False)
 for s in(-1,1):bead(f'foot_weld{s}',np.array([(-1441+u,s*498,519.5+v) for u,v in ring(60,97,6,2)]),2.6,(0,1,0))
 # deep box across the head end with the two pressed steps of the original
 q=[(-48.5,-79),(48.5,-79),(48.5,-45),(35.5,-29),(35.5,31),(48.5,47),(48.5,77.5),(46,79),(-46,79),(-48.5,77.5),(-48.5,-79)]
 with part('head_box'):bar('h',E,q,[(1474.5,562,661.6),(1474.5,-562,661.6)],(1,0,0),tol=.8,least=(2,5))
 for s in(-1,1):
  o=Fr((1482,s*562,560),(1,0,0),(0,0,-s)) # rubber wheels that keep the head end off the wall
  with part(f'bumper{s}',2):turn('w','greyrub',[(0,9),(13,7),(40,6),(44.6,10),(45,73),(43,79),(38,81),(0,81.6)],Fr((1482,s*559.5,520),(1,0,0),(0,0,-s)),(24,24,24,24)[lod],tol=1.5,shape=lambda t,r:1.)
  with part(f'bumper_axle{s}',1):turn('a','zinc',[(0,-13.6),(17,-13.6),(17,.4),(12,.6),(12,9.3),(0,9.3)],Fr((1482,s*559.5,520),(1,0,0),(0,0,-s)),16,shape=lambda t,q:1.)
  bolt(f'bumper_bolt{s}',face_y(1482,s*(641.1 if lod<2 else 637),520,s),17,7,upto=0)
  for i,(x,z) in enumerate(((-1446,582.6),(1474,741.2))):
   with part(f'collar{i}{s}',2):plate('c',E,ring(42,60,8,3),12,W.at(x,s*530,z-.6),1.6,mat=F_)
   with part(f'post{i}{s}',3):bar('p','zinc',ring(24,43,5,2) if lod<3 else box(24,43),[(x,s*530,z-1),(x,s*530,z+72)],(1,0,0),mat='Parts',caps=False)
def pan():
 L=(rr(2660,1180,14,3))+[26,0];z0,z1=584.,617.;f=W;keep=thin(np.array([L]).transpose(1,0,2),.3);l=L[keep]
 with part('pan'):
  c=loops('wall','pan',[(inset(L,3),z0+3.2),(inset(L,2),z1),(L,z1-2),(L,z0+5),(inset(L,1.6),z0+1.4),(inset(L,5),z0)],W,F_,dens=.8,tol=2.,least=(2,4),keep=(None,(0,1,3,5),(1,3),(1,3))[lod]);far=lod>1;k=inset(L,2 if far else 3)[c[:-1]];poly('inside','pan',W(k[:,0],k[:,1],z1 if far else z0+3.2),k,mat=F_,dens=.5);k=(L if far else inset(L,5))[c[:-1]];zf=z0+5 if far else z0;H=[]
  for i,x in enumerate((-1020,-620,-240,330,690,1080)):
   h=rr(60,6,2.8,2 if lod<1 else 1)+[x,(250,-250)[i%2]]
   if lod<2:_,q=sheet(f'slot{i}','pan',np.array([W(h[:,0],h[:,1],z0),W(h[:,0],h[:,1],z0+1.2)]),F_,tol=1,least=(2,5));H.append((W(h[q[:-1],0],h[q[:-1],1],z0),h[q[:-1]]));poly(f'slot{i}_end','dark',W(h[q[:-1],0],h[q[:-1],1],z0+1.2),h[q[:-1]])
  poly('floor','pan',W(k[:,0],k[:,1],zf),k,H,F_,dens=.8)
 with part('pan_joint',1):plate('j','pan',rr(56,1168,3,2),1.6,Fr((26,0,z0-.04),(1,0,0),(0,-1,0)),.4,mat=F_,dens=.55)
 for i,(x,y) in enumerate([(x,s*578) for s in(-1,1) for x in(-1260,-840,-420,440,880,1310)]+[(26,-300),(26,300)]):bolt(f'pan_screw{i}',down(x,y,(z0 if lod<2 else z0+5)-(1.6 if x==26 and lod<2 else 0)),8,4,False,upto=0)
def deck():
 R=[(-1372,-492),(-478,-95),(-81,176),(192,1402)] if lod<3 else [(-1372,-485),(-485,-88),(-88,184),(184,1402)] # the split of the sleep surface as on the side photo: foot 342, thigh 153, seat 102 px
 for i,(a,b) in enumerate(R):
  L=(rr(b-a,1200,(40 if i in(0,3) else 14),5 if i in(0,3) else 3))+[(a+b)/2,0];q=[(75,641.8),(6,641.6),(1.4,639.6),(0,635),(0,623),(1.6,618.6),(6,617.2),(12,617.2)]
  with part(f'deck{i}',face=None):
   c=loops('rim',E,[(inset(L,max(d,1e-3)),z) for d,z in q],BED,F_,tol=1.6,dens=.7,least=(3 if lod<3 else 2,5),keep=(None,(0,1,3,4,7),(0,3,7),(1,7))[lod])
   k=inset(L,12)[c[:-1]];u,v=k-np.roll(k,1,0),np.roll(k,-1,0)-k;k=k[np.abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])>1e-3];poly('low','pan',BED(k[:,0],k[:,1],617.2),k,mat=F_,dens=.7) # the top is under the mattress and is left open
 for i in range(3): # hinge barrels between the plates
  for s in(-1,1):
   x=(R[i][1]+R[i+1][0])/2
   with part(f'hinge{i}{s}',1):turn('h','zinc',[(0,0),(9,0),(9,80),(0,80)],Fr((x,s*560-40,628),(1,0,0),(0,0,-1)),16,tol=(1.,1.4,3.6,1.)[lod])
 for s in(-1,1):
  with part(f'riser{s}',1):plate('r',E,np.array([(-60,0),(60,0),(34,float(lift(1180))-2),(-34,float(lift(1180))-2),(-60,0)]),5,Fr((1180,s*520,617),(1,0,0),(0,0,1)),1,mat=F_)
# boards -------------------------------------------------------------------------------------------------------
def board(n,x,z,s):
 """n name, x middle, z foot of the board, s the end it looks out to."""
 def crest(y):return 448-5.5*(np.abs(y)/340)**2
 t=np.linspace(0,pi/2,8);r=44;yy=np.linspace(-540,540,13);top=[(-612.5,30)]+[(-612.5,390)]+[(-568.5-r*cos(a),392.6+r*sin(a)) for a in t]+[(y,crest(y)) for y in yy]+[(568.5+r*sin(a),392.6+r*cos(a)) for a in t]+[(612.5,390),(612.5,30)]
 with part(f'{n}_frame'):bar('f',E,ring(46,31,9,2),[(x,y,z+q) for y,q in top],(1,0,0),tol=(1.2,1.2,.52,1.2)[lod],least=((6,5),(6,5),(7,4),(6,5))[lod],caps=False)
 with part(f'{n}_low'):
  q=[(-30,0),(30,0),(34.5,3),(34.5,25),(31,30),(31,68),(29,70.5),(-29,70.5),(-31,68),(-31,30),(-34.5,25),(-34.5,3),(-30,0)]
  bar('l',E,q,[(x,629,z),(x,-629,z)],(1,0,0),tol=.8,least=(2,5))
 with part(f'{n}_mid'):bar('m',E,ring(36,30,6,3),[(x,-598,z+290),(x,598,z+290)],(1,0,0),caps=False,least=(2,5))
 for e in(-1,1):bead(f'{n}_weld{e}',np.array([(x+u,e*597.4,z+290+v) for u,v in ring(38,32,7,2)]),2.,(0,1,0))
 f=face_x(x-8*s,0,0,s) # panels are 16 mm board, sunk between the tubes
 o=f.at(0,z+172.5);w=1193.;h=204.6
 with part(f'{n}_panel'):
  L=rr(w,h,0,1)
  for m,c in(('front',16),('back',0)):
   g=o.at(0,0,c);k=L[:-1]
   if lod<3:i_=rr(w-7,h-7,0,1)[:-1];poly(m,'oak',g(i_[:,0],i_[:,1],0),i_,mat=B_);poly(m+'_band','band',g(k[:,0],k[:,1],0),k,[(g(i_[:,0],i_[:,1],0),i_)],B_)
   else:i_=box(w-7,h-7)[:-1];poly(m,'oak',g(i_[:,0]*w/(w-7),i_[:,1]*h/(h-7),0),i_,mat=B_)
  loops('edge','band',[(L,0),(L,16)],o,B_,least=(2,5))
 a=np.linspace(-336,336,9);T=[(y,crest(y)+z-15.) for y in a];L=np.array([(-336,z+305.4),(336,z+305.4)]+T[::-1]+[(-336,z+305.4)])
 with part(f'{n}_block'):
  g=f.at(0,0,0);keep=thin(np.array([L]).transpose(1,0,2),TOL[lod]*1.4);k=L[keep][:-1]
  for m,c in(('front',16),('back',0)):poly(m,'oak',g(k[:,0],k[:,1],c),k,mat=B_)
  sheet('edge','band',np.array([g(L[:,0],L[:,1],c) for c in(0,16)]),B_,1.4,'u',1.,(2,5))
 # cup washer screws hold the panels from the inside
 b=face_x(x-8*s,0,0,-s)
 for i,y in enumerate((-560,-187,187,560)):
  for zz in(z+263,): # the lower row is behind the mattress
   with part(f'{n}_cup{i}{zz:.0f}',0):turn('c','zinc',[(5.6,-.3),(5.6,.5),(4.6,1.5),(3.4,1.7)],b.at(y,zz),16)
   screw(f'{n}_cupscrew{i}{zz:.0f}',b.at(y,zz,.9),3.4,1.9)
 for e in(-1,1): # clamp plates over the posts
  g=face_x(x+34.5*s,e*530,z+13.6,s)
  with part(f'{n}_clamp{e}',1):plate('c','zinc',rr(74,21,3,2),3,g.at(0,0,-.2),.6)
  for j in(-1,1):bolt(f'{n}_clampbolt{e}{j}',g.at(j*26,0,2.8),10,5,upto=0)
def signs():
 f=face_x(-1446.5-31,0,642+49,-1) # outer side of the foot board's lower beam
 with part('door',1):plate('d',E,rr(600,35,4,3),1.8,f.at(0,0,.04),.5,mat=F_)
 for j in(-1,1):screw(f'door_screw{j}',f.at(j*290,0,1.84),3.6,1.9)
 with part('number',2):plate('n','red',rr(110,26,2,2),1.6,f.at(-20,0,1.88),.3,mat='Parts',dens=2.1)
 for j in(-1,1):rivet(f'number_rivet{j}',f.at(-20+j*51,0,3.4),1.5,.8,'zinc')
 with part('name',2):plate('n','foil',rr(118,17,1.6,2),.5,f.at(-215,0,1.86),.12,mat='Parts',dens=2.1)
 with part('tag',2):plate('n','tag',rr(70,30,2,2),.25,face_y(-1300,-558.95,470.5,-1).at(0,-.5),0,mat='Parts',dens=2.1)
 with part('caution',3):plate('n','caution',rr(136,30,2,2),.22,f.at(118,0,1.86),0,mat='Parts',dens=2.)
# side rails ---------------------------------------------------------------------------------------------------
def rails():
 for s in(-1,1):
  for n,cx,ang,cz,arms in(('foot',-607.5,0.,875. if s<0 else 352.5,(-754.5,-460.5)),('head',675. if s<0 else 694.,5.6,910. if s<0 else 388.,(528.,822.))):
   f=Fr((cx,s*688.,cz),(cos(radians(ang)),0,sin(radians(ang))),(-sin(radians(ang)),0,cos(radians(ang))));w,h=824/2,230/2
   L=rounded([(-w,-h),(w,-h),(w,h),(-w,h)],[112]*4,8) # round bends as on the photographed rails; the game mesh has them cut to eight sides
   with part(f'rail_{n}{s}'):bar('r',E,tube(14.2,12),f(L[:,0],L[:,1],0),(0,1,0),caps=False,tol=(1.2,2.2,2,2.2)[lod],least=((9,5),(13,7),(9,5),(9,5))[lod])
   for j,x in enumerate(arms):
    if n=='head' and s>0:x=x+3
    top=f((x-cx)/cos(radians(ang)),h,0)[2]+6;bot=f((x-cx)/cos(radians(ang)),-h,0)[2]-6;y=s*688.;zp=631.
    q=(top,zp) if s<0 else (bot,zp);r=18;t=np.linspace(0,pi/2,5);d=1 if q[0]>zp else -1
    p=[(x,s*568.,zp)]+[(x,s*(688.-r+r*sin(a)),zp+d*(r-r*cos(a))) for a in t]+[(x,y,q[0])]
    with part(f'rail_arm_{n}{s}{j}'):bar('a',E,ring(32,10,3,2),p,(1,0,0),least=((3,4),(3,4),(3,3),(3,4))[lod],tol=(1.2,1.6,1.6,1.2)[lod])
    for m,zz in enumerate((f((x-cx)/cos(radians(ang)),h,0)[2],f((x-cx)/cos(radians(ang)),-h,0)[2])):
     bead(f'rail_weld_{n}{s}{j}{m}',[(x-16,s*693.4,zz+(13.4 if m else -13.4)),(x+16,s*693.4,zz+(13.4 if m else -13.4))],2.4,(0,1,0))
    o=face_y(x,s*559.2,560,s) # hinge plate on the side beam
    with part(f'rail_plate_{n}{s}{j}',2):plate('p',E,rounded([(27,-8),(27,60),(18,94),(-18,94),(-27,60),(-27,-8)],[6,16,14,14,16,6],3),6,o,1.2,mat=F_,tol=1.4)
    with part(f'rail_boss_{n}{s}{j}',1):turn('b',E,[(0,0),(21,0),(21,8.2),(0,8.2)],Fr(o(0,71,5.6),o.x,o.y),16,tol=1.4,shape=lambda t,q:1.)
    for e in(-1,1):bolt(f'rail_bolt_{n}{s}{j}{e}',o.at(e*15,8,6),10,4.5,False,upto=0) # into the upper flange of the beam
   k=face_y(arms[1]+52,s*559.2,548.,s) # latch with its pull knob
   with part(f'latch_{n}{s}',1):plate('l','zinc',rr(74,34,5,3),4,k.at(-8,0,-.2),.8)
   with part(f'latch_rod_{n}{s}',1):turn('r','zinc',[(5,3.6),(5,20)],k.at(8,0),14)
   with part(f'latch_knob_{n}{s}',1):turn('k','black',[(5,18),(13.4,20.4),(16,24.6),(15.6,30),(12,34),(0,36)],k.at(8,0),(13,16,16,16)[lod],tol=(.6,1.2,2.,1.)[lod],shape=lambda t,q:1.)
   with part(f'arrow_{n}{s}',1):plate('a','push',rr(46,15,1.5,2),.2,face_y(arms[1]+52,s*546.4,512.,s),0,mat='Parts',dens=2.2)
# drive --------------------------------------------------------------------------------------------------------
def drive():
 x0,x1,z0,z1=634.,838.,352.,540.;cx=(x0+x1)/2;w=x1-x0
 with part('motor'):
  L=rr(w,380,14,3);q=[(14,z0),(5,z0+2.4),(0,z0+10),(0,z0+96),(-1.6,z0+98),(-1.6,z0+104),(0,z0+106),(0,z1-10),(5,z1-2.4),(14,z1)]
  c=loops('w','motor',[(inset(L,d) if d else L,z) for d,z in q],W.at(cx,0,0),'Parts',tol=1.2,keep=(None,(0,2,3,4,5,6,7,9),(0,2,7,9),(0,9))[lod],dens=.7);l=inset(L,14)[c[:-1]]
  poly('low','motor',W.at(cx,0,0)(l[:,0],l[:,1],z0),l,dens=.7);poly('top','motor',W.at(cx,0,0)(l[:,0],l[:,1],z1),l,dens=.5)
 for s in(-1,1): # cooling slots on both ends of the housing
  g=face_y(cx,s*190,z0+146,s)
  for j in range(7):
   with part(f'vent{s}{j}',0,face=g.z):h=(rr(8,44,4,2) if lod<2 else rr(8,44,0,1))+[(j-3)*17,0];keep=thin(np.array([h]).transpose(1,0,2),.4);h=h[keep][:-1];poly('v','dark',g(h[:,0],h[:,1],.12),h,dens=1.)
  with part(f'strap{s}',3):
   p=[(cx,s*120,z1-1),(cx,s*120,584.6 if lod<2 else 590)];bar('s',E,ring(150,5,.8,1) if lod<2 else box(150,14),p,(1,0,0),caps=False)
  for j in(-1,1):bolt(f'strap_bolt{s}{j}',face_y(cx+j*52,s*122.4,z1+24,s),10,4.5,False,upto=0)
  # actuator: tube, steel rod, clevis on the crank under the pan
  y=s*86;ax=Fr((x0+2,y,466),(0,1,0),(0,0,-1)) # third direction -x
  with part(f'actuator{s}',2):turn('t','motor',[(0,0),(34,0),(34,46),(31,50),(25,52),(25,350),(23,354),(0,355)],ax,20 if lod<1 else 28,tol=(1.4,1.6,2.4,1.4)[lod],shape=(lambda t,q:1.) if lod<1 else None)
  with part(f'actuator_rod{s}',2):turn('r','zinc',[(0,355),(10,355),(10,574),(0,574)],ax,18,tol=1.4)
  with part(f'clevis{s}',1):plate('c','zinc',rounded([(-20,-17),(26,-17),(26,17),(-20,17)],[4,15,15,4],4),26,Fr((x0+2-575,y-13,466),(-1,0,0),(0,0,1)),2)
  with part(f'clevis_pin{s}',0):turn('p','zinc',[(0,0),(7,0),(8,1),(8,40),(7,41),(0,41)],Fr((x0+2-592,y-20.5,466),(1,0,0),(0,0,-1)),14)
  with part(f'crank{s}',1):plate('k',E,rounded([(-17,-16),(17,-16),(30,120),(-30,120)],[14,14,3,3],4),8,Fr((x0+2-592,y+(21 if s>0 else -13.4),466),(1,0,0),(0,0,1)),1.2,mat=F_)
 with part('motor_label',1):plate('l','motorlabel',rr(76,50,2,2),.22,Fr((x0-.05,0,z0+58),(0,-1,0),(0,0,1)),0,dens=2.)
 # wire loom from the motor along the frame, tied every hand's width
 P=[(x1-2,150,500),(x1+16,150,500),(x1+34,168,512),(x1+44,240,540),(x1+60,380,556),(x1+100,470,560),(x1+190,484,560),(1330,484,560)]
 path=smooth(P,6)
 with part('loom',1):along('l','cord',tube(6,8),path,(0,0,1),tol=1.4,least=((6,5),(6,5),(5,4),(6,5))[lod],dens=.8)
 for j,i in enumerate(range(4,len(path)-2,9)):
  t=unit(path[i+1]-path[i-1]);u=unit(np.cross(t,A(0,0,1)));o=Fr(path[i]-t*2.2,u,np.cross(t,u))
  with part(f'tie{j}',0):turn('t','black',[(6.1,0),(7.6,0),(7.6,4.4),(6.1,4.4)],o,12)
def smooth(P,n=6):
 P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
 for i in range(1,len(Q)-2):
  a,b,c,d=Q[i-1:i+3]
  for t in np.linspace(0,1,n,endpoint=False):o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
 return np.array(o+[P[-1]])
def cord():
 "Power cord: out of the motor, over the hook at the head end, resting there with its plug end hanging toward the wall."
 P=[(x,y,z) for x,y,z in((836,-120,470),(870,-120,468),(930,-170,480),(1010,-300,520),(1120,-440,548),(1260,-478,556),(1395,-480,556))]
 path=smooth(P,7)
 with part('cord',2):along('c','cord',tube(4.6,8),path,(0,0,1),tol=1.4,least=(5,5))
 with part('relief',1):turn('r','black',[(5,0),(12,0),(12,5),(9,6),(8.4,20),(7,34),(4.7,35)],Fr((837.6,-120,470),(0,1,0),(0,0,1)),16)
 with part('gland',1):turn('g','black',[(0,0),(15,0),(16,1.4),(16,10),(14,13),(5,14)],Fr((1394,-480,556),(0,1,0),(0,0,1)),16,shape=lambda t,q:1.)
def pedal():
 y=-548.;zc=361.
 with part('pedal_shaft',1):turn('s','zinc',[(0,0),(10,0),(10,8),(0,8)],Fr((0,-526.5,zc),(1,0,0),(0,0,1)),16)
 with part('pedal_hub',1):turn('h',E,[(0,0),(13,0),(14,1),(14,12.5),(0,12.5)],Fr((0,-533,zc),(1,0,0),(0,0,1)),16,tol=1.3,shape=lambda t,q:1.)
 for s in(-1,1):
  p=smooth([(0,y,zc),(s*14,y,zc-.4)]*(lod<3)+[(s*12,-522,zc-2)]*(lod>2)+[(s*38,y,zc-5),(s*66,y-6,zc-22),(s*86,y-22,zc-42),(s*102,y-40,zc-52)],4)
  with part(f'pedal_bar{s}',3):along('b','zinc',ring(14,20,5,2) if lod<3 else box(16,20),p,(0,1,0) if True else None,tol=1.2 if lod<3 else .5,least=(4,5) if lod<3 else (2,4))
  o=Fr((s*110,y-46,zc-47),(1,0,0),(0,cos(.61),sin(.61))).at(turn=-6*s)
  with part(f'pad{s}',3):plate('p','red' if s<0 else 'greyrub',rr(78,56,10,4) if lod<3 else box(75,53),14,o,3,mat='Parts',tol=1.2)
  for j in range(6):
   with part(f'pad_rib{s}{j}',0):plate('r','red' if s<0 else 'greyrub',rr(4.4,42,2,2) if lod<1 else box(4.4,42),2,o.at((j-2.5)*11,0,13.8),.8)
# bedding ------------------------------------------------------------------------------------------------------
MAT=rr(2808,1284,46,6)+[17,0];ROLL=44.;ZE=808.
LYING=(330.,-18.) # deepest place, 900 mm from the head end
def topshape(x,y,g=None):
 c=np.clip(1-(y/642)**2,0,1);v=np.clip(1-((x-17)/1404)**4,0,1)
 z=13*c**.6*v-22*ga(x-LYING[0],y-LYING[1],560,215)-7*ga(x+430,y+10,420,150)-6*ga(x-760,y+4,260,190)
 z=z-9*ga(x+120,y+600,330,120)-7*ga(x-420,y-610,260,100) # edges sat on
 z=z-7.5*ga(x-236-.02*y,0*y,16,1)*(.6+.4*np.cos(y/170))-6*ga(x-322+.03*y,0*y,20,1)*(.5+.5*np.cos(y/210+1))+4*ga(x-280,0*y,18,1) # cross folds at the bend
 for k,(a,b,t,l,d) in enumerate(((-1180,-430,.62,340,5),(-1090,-250,.3,420,4),(-1170,420,-.66,330,5),(-1040,230,-.34,430,4),(-760,-90,.1,520,3.2),(-560,300,-.2,460,3.4),(20,-360,.42,380,4.2),(120,330,-.5,360,4.4),(-240,60,.06,480,3),(1130,-470,-.6,260,4),(1140,470,.62,250,4),(480,420,-.36,300,3.4))):
  u=(x-a)*cos(t)+(y-b)*sin(t);w=-(x-a)*sin(t)+(y-b)*cos(t)+14*np.sin(u/150+k);z=z+d*np.exp(-(u/l)**2)*(np.exp(-(w/13)**2)-.55*np.exp(-((w-24)/16)**2))
 return z
def ztop(x,y):
 "Height of the bedding under any point, without the raised head end."
 g=np.minimum(642-np.abs(y),1404-np.abs(x-17));k=np.clip(g/ROLL,0,1);return ZE+44*np.sqrt(1-(1-k)**2)+topshape(x,y)*np.clip(g/(ROLL*.8),0,1)
def gapR(x,y):
 "Distance to the edge of the bed's outline with its rounded corners."
 r=46.;dx,dy=1404-np.abs(x-17),642-np.abs(y);return np.where((dx<r)&(dy<r),r-np.hypot(r-dx,r-dy),np.minimum(dx,dy))
def lay(x,y,extra=0.):
 "Height of the bedding with an even roll along edges and corners; extra adds the wide folds of the blanket."
 g=gapR(x,y);k=np.clip(g/ROLL,0,1);return ZE+44*np.sqrt(1-(1-k)**2)+(topshape(x,y)+extra)*np.clip(g/(ROLL*.8),0,1)
def folds(x,y):
 "Broad soft folds of a heavy wool blanket: drawn from the tucked foot corners inward, across the hollow where one lay, and pushed up below the turned end."
 z=np.zeros(np.broadcast(x,y).shape)
 for a,b,t,l,w,d in((-1130,-440,.70,300,46,11),(-1010,-300,.52,330,50,8),(-1140,430,-.72,310,48,11),(-960,300,-.45,330,52,8),(-640,-120,.16,420,60,8),(-420,250,-.22,400,58,9),(-150,-260,.34,360,56,10),(80,120,-.40,380,60,11),(330,-300,.85,300,52,10),(420,260,-.95,300,54,11),(230,-20,1.45,420,56,7),(520,40,1.62,460,44,10)):
  u=(x-a)*cos(t)+(y-b)*sin(t);v=-(x-a)*sin(t)+(y-b)*cos(t)+26*np.sin(u/170+a);z=z+1.5*d*np.exp(-(u/l)**2)*(np.exp(-(v/w)**2)-.6*np.exp(-((v-1.5*w)/(1.2*w))**2))
 return z
RC=33.
def turnin(dx):
 "How far the cloth's side draws in at a distance from the end: evenly along the roll of the edge, so the weave is not pulled aslant."
 return RC*(np.arccos(1-np.clip(dx/46,0,1))*2/pi-1)
def wrap(x,ys,zs,out,extra,h):
 """Rows of cloth across the bed: down one side, over the top, down the other. ys: places on the top, zs: heights on the walls from the lowest up,
 out(x,z,side): how far the cloth stands off the wall. h: thickness over what lies below."""
 dx=np.maximum(1404-np.abs(x-17),0);w=642+turnin(dx);R=[]
 def col(y,z,x=x):R.append(BED(x,y,z))
 for s in(-1,1):
  c=[]
  for z in zs:
   zz=z(x,s) if callable(z) else np.full_like(x,float(z));c.append((s*(w+out(x,zz,s)),zz))
  t=np.linspace(0,pi/2,7)[1:];rr=ROLL+h
  for a in t:
   yy=np.maximum(w-ROLL+0*x,0)+ROLL*cos(a);c.append((s*(yy+h*cos(a)),lay(x,s*yy,extra(x,s*yy))+h*sin(a)))
  if s<0:
   for q in c:col(*q)
   for y in ys:q=np.full_like(x,y) if abs(y)<480 else np.sign(y)*(480+(abs(y)-480)*(w-ROLL-480)/(642-ROLL-480));col(q,lay(x,q,extra(x,q))+h)
  else:
   for q in c[::-1]:col(*q)
 return np.array(R).transpose(1,0,2)
def edges(P,tol,n,near=0):
 "Columns a far level keeps, the two at the top of the walls always among them: the end piece is joined there."
 m=P.shape[1];return sorted({*map(int,thin(P.transpose(1,0,2),TOL[lod]*tol)),1,m-2,n-1,m-n}|({n+6,n+7,m-n-7,m-n-8} if near and lod<1 else set())) if lod>1 or near and lod<1 else None
FOLD,HEM_=884.,598. # where the blanket is turned back, and where its stitched end lies
def blanket():
 "Gray wool blanket, tucked under the mattress on three sides, corners at the foot folded as on a hospital bed."
 X=np.unique(np.r_[-1387+ROLL*(1-np.cos(np.linspace(0,pi/2,6))),np.linspace(-1343,700,64)]);ys=np.linspace(-560,560,29)
 def out(x,z,s):
  k=np.clip((x+1387)/110,0,1)*np.sin(pi*np.clip((z-646)/(ZE-646),0,1))**.7;return np.where(x>699,-1.5,5+k*(10*np.sin(x/74+1.7*np.sin(x/210)+s)+5*np.sin(x/33+s*2)+8)) # its last edge lies against the mattress
 zs=[646,662,700,745,785,ZE];P=wrap(X,ys,zs,out,folds,5.);n=len(zs)
 with part('blanket',face=(0,0,1)):
  rw=None if lod<2 else [int(np.abs(X-v).argmin()) for v in((-1387,-1343,-1018,-532,-402,-110,148,278,700) if lod<3 else (-1387,-1343,-1018,-532,-402,-110,148,278,700))] # the roll at the foot stays full
  r,c=sheet('top','wool',P,C_,(11.6,10.,17.,4.)[lod],'v',1.,((20,17),(10,11),(5,7),(5,6))[lod],even=True,rows=rw,cols=edges(P,(11.6,1,22,4.)[lod],n,1))
  y=np.r_[0,np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1).cumsum()];far=thin(P,TOL[3]);k_=int(np.ceil(y[-1]/globals().get('PIECE',430)));e=sorted({0,len(X)-1}|{int(far[np.abs(y[far]-y[-1]*i/k_).argmin()]) for i in range(1,k_)})
  for j in(0,-1): # the edge tucked under the mattress, laid out flat
   for i,(a,b) in enumerate(zip(e,e[1:])):
    q=[v for v in r if a<=v<=b];x_=X[q];y_=P[q,j,1];t=np.array([BED(x_,y_-(92 if j else -92),641.2),P[q,j]]).transpose(1,0,2);t=t[:,::-1] if j else t;sheet(f'tuck{j}{i}','wool',t,C_,.01,'v',1.,flat=np.stack([t[...,1],t[...,0]],-1),rows=range(len(q)),cols=(0,1))
  def wall(x,z,s):
   "How far the wall of this level stands off: a far level's wall is straight between the rows it keeps, and the folded corner lies on that."
   if lod<2:return out(x,z,s)
   q=X[r];w=turnin(1404-np.abs(q-17));return np.array([np.interp(a,q,out(q,np.full(len(q),b),s)+w) for a,b in zip(x,z)])
  m=P.shape[1];ins=list(range(n-1,m-n+1));cc=sorted({0,m-2*n+1}|{k-n+1 for k in c if n-1<=k<=m-n});y0=P[0,ins,1];H=[ZE,745,646];F=[]
  bow=5*np.sqrt(np.clip(1-(y0/np.abs(y0).max())**8,0,1))
  for z in H:F.append(BED(-1387.-(0 if z==ZE else bow),y0,np.where(z==ZE,P[0,ins,2]-lift(-1387.),z)))
  F.append(BED(np.full(len(ins),-1295.),y0,641.2));sheet('foot','wool',np.array(F)[::-1],C_,.01,'v',1.,rows=range(4) if lod<2 else (0,1,3),cols=cc)
 for s in(-1,1): # mitred corner: the side hangs over the end layer and stops in a slanting fold
  if lod>2:break
  with part(f'blanket_corner{s}',2):
   zs_=np.array([ZE-5,775.,735,690,647]);x0=-1384+(ZE-5-zs_)*.95;S_=[(5,.6),(-1,3.6),(1,7.6),(9,9.6),(38,8.2),(85,3.2),(120,-.5)];wd=np.clip((ZE+14-zs_)/90,.25,1)
   xx=np.array([x0+u*(wd if u>2 else 1) for u,_ in S_]);hh=np.array([wall(x,zs_,s)+v for x,(_,v) in zip(xx,S_)]);G=BED(xx,s*(642+hh),np.repeat(zs_[None],len(S_),0));T_=np.stack([np.repeat(-zs_[None],len(S_),0),xx],-1);sheet('fold','wool',G if s<0 else G[:,::-1],C_,.01,'u',1.,flat=T_ if s<0 else np.stack([-T_[:,::-1,0],T_[:,::-1,1]],-1),rows=range(len(S_)) if lod<1 else (0,3,6),cols=range(5) if lod<1 else (0,2,4))
def bedding():
 blanket();turned();linen();mattress();pillow()
def across(name,kind,edge,hem,r,body,h0,upto=9,low=(702,716),steps=40,tol=2.8,least=(6,7),shut=True):
 "Cloth folded over the bed from side to side: a rolled fold toward the pillow at x=edge, a cut end at x=hem toward the feet. h0 is what it lies on."
 a=np.linspace(0,pi/2,7);Y=[];Z=[];N=[]
 for z in(low[0],low[0]*.55+ZE*.45,low[0]*.25+ZE*.75,ZE):Y.append(-642);Z.append(('w',z));N.append((-1,0))
 for t in a[1:]:Y.append(-642+ROLL-ROLL*cos(t));Z.append(('t',0));N.append((-cos(t),sin(t)))
 for y in np.linspace(-585,585,steps):Y.append(y);Z.append(('t',0));N.append((0,1))
 for t in a[::-1][:-1]:Y.append(642-ROLL+ROLL*cos(t));Z.append(('t',0));N.append((cos(t),sin(t)))
 for z in(ZE,low[1]*.25+ZE*.75,low[1]*.55+ZE*.45,low[1]):Y.append(642);Z.append(('w',z));N.append((1,0))
 Y=[Y[0]]+Y+[Y[-1]];Z=[('w',low[0])]+Z+[('w',low[1])];N=[N[0]]+N+[N[-1]];Y=np.array(Y);N=np.array(N);m=len(Y);w=np.linspace(-1,1,m);end=np.ones(m);end[[0,-1]]=.02 if lod<3 else -.35
 e,q=edge(w),hem(w);th=np.linspace(-pi/2,pi/2,6);prof=[('e',cos(t)*r,r+r*sin(t)) for t in th]+[('m',f,None) for f in(.05,.14,.26,.4,.55,.7,.83,.92,.96)]+[('h',0,body*.45),('h',-1.2,body*.2),('h',0,.2 if lod<3 else -14.)];R=[]
 for k,f,h in prof:
  if k=='e':x=e-r+f;hh=np.full(m,h if lod<3 or h>1 else -14.)
  elif k=='m':x=e-r+(q-e+r)*f;b=sin(pi*f);hh=2*r-(2*r-body)*f+.16*body*(2.2*np.sin(w*17+f*5)+1.8*np.sin(w*31-f*7)+1.6*np.sin(f*14+w*3))*b
  else:x=q+f;hh=np.full(m,h)
  hh=(hh+h0)*end;z=np.array([(Z[i][1] if Z[i][0]=='w' else float(lay(x[i],Y[i]))) for i in range(m)]);R.append(BED(x,Y+N[:,0]*(hh+1.6),z+N[:,1]*hh))
 with part(name,upto,face=(0,0,1)):R=np.array(R);sheet('band',kind,R,C_,tol,'v',1.,least,even=True,cols=edges(R,tol,5))
def turned():
 "The blanket's stitched end, turned back over itself."
 across('blanket_turn','wool',lambda w:FOLD+9*np.sin(w*5.1+.4)+6*np.sin(w*13)-14*w**2,lambda w:HEM_+12*np.sin(w*4.2+2)+7*np.sin(w*11+1)+16*w**2,10.5,11.,5.,tol=(4.2,3.8,12.,5.5)[lod])
def linen():
 "White cotton: lower sheet over the mattress with a loose hem at the head end, upper sheet folded out over the blanket's edge."
 across('sheet_fold','cloth',lambda w:FOLD+52+7*np.sin(w*4.4+1.2)+5*np.sin(w*12+.6)-10*w**2,lambda w:FOLD-40+0*w,3.2,5.,1.,2,(752,757),30,(4.6,4.6,7.,4.6)[lod],(4,7))
 X=np.unique(np.r_[np.linspace(780,1377,22),1421-ROLL*(1-np.cos(np.linspace(0,pi/2,6)))]);ys=np.linspace(-560,560,23)
 hem=lambda x,s:np.asarray(748+9*np.sin(x/88+s)+5*np.sin(x/37+2*s))
 def out(x,z,s):k=np.clip((ZE-z)/90,0,1)*np.clip((1421-x)/60,0,1);return 2.6+k*(3.4+3*np.sin(x/52+s)+2.2*np.sin(x/23+2*s))
 zs=[lambda x,s:hem(x,s)+3,hem,lambda x,s:hem(x,s)+20,788,ZE];P=wrap(X,ys,zs,out,lambda x,y:0*x,1.2)
 for j,s in((0,-1),(-1,1)):P[:,j]=BED(X,s*(np.abs(P[:,1 if s<0 else -2,1])-2.6),hem(X,s)+4) # cut edge, turned to the mattress
 n=len(zs)
 with part('sheet',face=(0,0,1)):
  r,c=sheet('top','cloth',P,C_,(5.4,5.,8.,3.2)[lod],'v',1.,((12,13),(5,10),(4,6),(3,6))[lod],even=True,cols=edges(P,(5.4,1,8.,3.2)[lod],n,1));m=P.shape[1];ins=list(range(n-1,m-n+1));cc=sorted({0,m-2*n+1}|{k-n+1 for k in c if n-1<=k<=m-n});y0=P[-1,ins,1]
  k=np.clip(1-(y0/np.abs(y0).max())**8,0,1);b=np.sqrt(k);low=748+5*np.sin(y0/60)*k+(1-k)*np.where(y0<0,hem(1421.,-1)-748,hem(1421.,1)-748)
  F=[BED(np.full(len(ins),1421.),y0,P[-1,ins,2]-lift(1421.)),BED(1421+3*b,y0,785.),BED(1421+4*b,y0,low),BED(1421+.6*b,y0,low+3)];sheet('end','cloth',np.array(F),C_,.01,'v',1.,rows=range(4) if lod<2 else (0,2),cols=cc)
def mattress():
 "Foam mattress in a navy nylon cover: boxed side between two sewn edges with cord, seen where the sheet hangs short."
 def path(d,x0):
  a=np.linspace(0,pi/2,(7,5,5,5)[lod]);u=max(0,-d-30);r=46+d+u;q=[(x0,-642-d)]+[(x0+(1375-x0)*k,-642-d) for k in(.3,.65)]+[(1375-u+r*sin(t),-596+u-r*cos(t)) for t in a]+[(1421+d,y) for y in(-200,200)];q+=[(1375-u+r*cos(t),596-u+r*sin(t)) for t in a]+[(x0+(1375-x0)*k,642+d) for k in(.65,.3)]+[(x0,642+d)];return np.array(q)
 rows=[(-5,641),(-.6,645.5),(.8,741),(-14,763),(-130,ZE-6)] if lod<2 else [(-1,641),(.8,748),(-42,ZE-8)] # above the hem it steps back under the sheet, out of the way of the drawn-in corners
 with part('mattress'):
  P=np.array([BED(q[:,0],q[:,1],z) for q,z in((path(d,672.),z) for d,z in rows)]);_,c=sheet('side','nylon',P,C_,.8,'u',1.,(4,8 if lod<3 else 11),even=True,rows=range(len(rows)))
  q,o=path(-44,672.)[c],path(rows[0][0],672.)[c];h=len(c)//2 # the cover's underside, laid out flat: head end and both sides in two halves
  for n,k in(('under_a',slice(0,h+1)),('under_b',slice(h,None))):t=np.array([BED(v[k,0],v[k,1],641.) for v in(q,o)]);sheet(n,'nylon',t,C_,.01,'u',1.,flat=np.stack([[v[k,0],v[k,1]] for v in(q,o)]).transpose(0,2,1),rows=(0,1),cols=range(t.shape[1]))
 if lod<3:
  with part('mattress_cord',2):q=path(1.6,672.);along('c','nylon',ring(8.4,8.4,4.19,2 if lod<1 else 1),BED(q[:,0],q[:,1],652.),(0,0,1),caps=False,least=((8,8),(4,10),(4,4))[lod],tol=(.8,.8,1.6)[lod],mat=C_)
 if lod<3:
  with part('mattress_tag',2):plate('t','lawtag',rr(58,44,2,1) if lod<1 else box(58,44),.5,face_y(1010,-642.9,float(677+lift(1010)),-1),0,mat='Parts',dens=2.2)
def pillow():
 a,b=196.,336.;cx,cy=1118.,28.;t0=radians(5)
 nu,nv=22,30;e=lambda n:np.sin(np.linspace(-pi/2,pi/2,n+1));U,Vv=np.meshgrid(e(nv),e(nu)) # U along y, V along x
 px=a*Vv*(1-.075*(1-np.abs(U)**2.2)*np.abs(Vv)**3+.03*np.abs(U)**6);py=b*U*(1-.05*(1-np.abs(Vv)**2.2)*np.abs(U)**3+.03*np.abs(Vv)**6)
 f=np.clip(1-np.abs(U)**2.5,0,1)**.68*np.clip(1-np.abs(Vv)**2.2,0,1)**.68;an=np.arctan2(Vv*a,U*b);rim=np.sqrt(np.maximum(U**2,Vv**2))
 up=126*f-30*ga(px+8,py-34,80,120)*f+6.*np.sin(an*17+1.3*np.sin(3*an))*np.exp(-((rim-.86)/.14)**2)*np.clip(f*2.4,0,1)-9*ga(px+92+.34*py,0*px,11,1)*f+6*ga(px+66+.34*py,0*px,13,1)*f-7*ga(px-74-.24*py,0*px,12,1)*f-9*ga(px-150,py+260,60,70)
 lo=20*f
 X=cx+px*cos(t0)-py*sin(t0);Yy=cy+px*sin(t0)+py*cos(t0);bed=lay(X,Yy)+1.2;mid=bed+3+16*(1-f)**2
 top=mid+up;low=np.maximum(bed+.6,mid-lo)
 with part('pillow'):
  for m,z in(('top',top),('low',low)):
   fl=np.stack([px,py],-1);sheet(m,'cloth',BED(X,Yy,z),C_,(5.4,3.4,6.,2.6)[lod],'u',1.12 if m=='top' else .5,(5,5),flat=None)
 i=np.concatenate([[(0,j) for j in range(nv)],[(k,nv) for k in range(nu)],[(nu,j) for j in range(nv,0,-1)],[(k,0) for k in range(nu,0,-1)],[(0,0)]]);seam=np.array([BED(X,Yy,top)[tuple(q)] for q in i])
 with part('pillow_seam',1):along('rope','cloth',ring(7.4,7.4,3.6,2),seam,(0,0,1),caps=False,least=((12,4),(12,4),(8,4),(8,4))[lod],tol=3.,mat=C_)
def model():
 base();lifts();frame();pan();deck();board('footboard',-1446.5,642,-1);board('headboard',1471.5,799,1);signs();rails();drive();cord();pedal();bedding()
