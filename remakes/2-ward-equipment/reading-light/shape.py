"""Wall reading light over the ward beds. Millimetres, centred like SR2's own overBED_light_A04: x to the wall (77.7 = plaster), -x faces the bed, y along, z up.
Measured on the unmirrored mesh: 155.4 x 1744.8 x 186.4, framed lit panel towards the bed, 48 mm top board and 58 mm end blocks behind it, open at the bottom.
The plan had front and back swapped; the object's own turn against its bed (1489 and 117) settles it: the frame faces the bed. Simkar 101 with real wood ends and rails, two F32T8 tubes."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
PIECE=1700. # longest strip of texture, mm
CA='Case';LA='Lamp';FI='Fittings';Y0=814.3;Y1=872.4;XF=-77.7;XB=77.7;ZT=93.2
@contextmanager
def onto(m):
 "Turned parts go on this texture sheet."
 global M0
 a,M0=M0,m;yield;M0=a
def run_y(name,kind,sec,y0,y1,mat,steps=9,**k):along(name,kind,sec,[(0,y,0) for y in np.linspace(y1,y0,steps)],(1,0,0),mat=mat,**k)
def frame():
 "Top board and bottom rail with the bevel round the opening and the groove the lens stands in."
 for s,name,back,inn in((1,'top',XB,44.9),(-1,'rail',-27.8,46.4)):
  if 1:
   q=[(back,ZT),(back,inn),(-59,inn),(-59,50.6),(-63.4,50.6),(-63.4,46.4),(-67.7,46.4),(XF,58.4),(XF,ZT)];r=[1.6,1.,.3,.3,.3,.5,.9,1.4,11.]
   L=rounded(q,r,6)
  with part(name):run_y('b','wood',L*[1,s],-Y0,Y0,CA,grain='v',tol=(.6,.6,.9,.4)[lod],least=(2,5),caps=False)
def ends():
 n=(5,3,2,1)[lod];a=np.linspace(0,pi/2,n+1) if n else A(0.)
 R=11.;zf=ZT-R
 def outline(d=0.):
  "From the front lower edge round underneath, up the back and over the top to the front upper edge."
  r=max(R-d,.4);b=max(1.6-d,.3);x0,x1,z=XF+d,XB-min(d,1.4),ZT-d
  if not n:return np.array([(x0,-z),(x1,-z),(x1,z),(x0,z)])
  low=[(x0+r-r*cos(t),-z+r-r*sin(t)) for t in a];hi=[(x0+r-r*sin(t),z-r+r*cos(t)) for t in a];m=max(1,n//2)
  return np.array(low+[(x1-b+b*sin(t),-z+b-b*cos(t)) for t in np.linspace(0,pi/2,m+1)]+[(x1-b+b*cos(t),z-b+b*sin(t)) for t in np.linspace(0,pi/2,m+1)]+hi)
 for s in(-1,1):
  with part(f'end{(s+1)//2}'):
   P=lambda x,y,z:np.stack(np.broadcast_arrays(np.asarray(x,float),s*np.asarray(y,float),np.asarray(z,float)),-1)
   o=outline();ys=[Y0,Y1-10] if n else [Y0,Y1];sheet('wall','wood',np.array([P(o[:,0],y,o[:,1]) for y in ys]),CA,.01,'u',1.,(2,len(o)),even=True)
   f=lambda q:poly_at(q)
   z=o[-1,1];top=ys[-1]
   F=np.array([(Y0,58.4),(835.2,58.4),(835.2,-58.4),(Y0,-58.4),(Y0,-z),(top,-z),(top,z),(Y0,z)]);poly('front','wood',P(XF,F[:,0],F[:,1]),F*[s,1],mat=CA,grain='v')
   if n:
    rows=[];
    for t in a:c=outline(10*(1-cos(t)));c=np.vstack([c,c[:1]]);rows.append(P(c[:,0],Y1-10+10*sin(t),c[:,1]))
    sheet('round','wood',np.array(rows),CA,.01,'u',1.,(n+1,len(o)+1),even=True)
   c=outline(10. if n else 0.);poly('face','wood',P(c[:,0],Y1,c[:,1]),c,mat=CA,grain='v')
   I=np.array([(XF,58.4),(-67.7,46.4),(-59,46.4),(-59,-46.4),(-67.7,-46.4),(XF,-58.4)]) if lod<3 else np.array([(XF,58.4),(-66,46.4),(-66,-46.4),(XF,-58.4)])
   q=np.vstack([I,o]);poly('inner','wood',P(q[:,0],Y0,q[:,1]),q,mat=CA,grain='v')
   d=-59. if lod<3 else -66.
   for m,k in((1,'t'),(-1,'l')):
    b=[P(XF,A(Y0,835.2),m*58.4),P(-67.7,A(Y0,821.4),m*46.4)]+([P(d,A(Y0,821.4),m*46.4)] if lod<3 else []);sheet('lip'+k,'wood',np.array(b),CA,.01,'u',1.,(len(b),2))
   b=[P(XF,835.2,A(-58.4,58.4)),P(-67.7,821.4,A(-46.4,46.4))]+([P(d,821.4,A(-46.4,46.4))] if lod<3 else []);sheet('bevel','wood',np.array(b),CA,.01,'u',1.,(len(b),2))
   b=np.array([(Y0,-46.4),(821.4,-46.4),(821.4,46.4),(Y0,46.4)]);poly('stop','wood',P(d,b[:,0],b[:,1]),b,mat=CA)
  if lod<3:
   for i,(x,z) in enumerate(((-34,69),(42,69),(-52,-70))):
    with part(f'plug{(s+1)//2}{i}',1),onto(CA):turn('p','plug',[(5.,-1.),(5.,.12),(4.7,.4),(0,.4)],Fr((x,s*Y1,z),(1,0,0),(0,0,1) if s<0 else (0,0,-1)),tol=.7)
def lens():
 "White acrylic, 3 mm, standing in the grooves of rail and top board."
 y=np.linspace(-820.8,820.8,9);l=((-50.2,49.6) if lod<2 else (-46.4,45.6))
 for x,k,m in((-63.,'lens',-1),(-60.,'lens_in',1)):
  if 0:continue
  with part(k,3,face=(m,0,0)):sheet('s',k,np.array([np.stack([y*0+x,y,y*0+z],1) for z in l]),LA,1.,'u',1.,(2,2))
def channel():
 "White steel channel on the wall; its cover laps 14 mm round both corners."
 q=[(XB,39.1),(50,39.1),(50,40),(36,40),(36,-55),(50,-55),(50,-54.1),(XB,-54.1)];L=rounded(q,[.3,.3,.3,2.4,2.4,.3,.3,.3],3)
 with part('channel'):run_y('c','white',L,-813.,813.,FI,grain='u',tol=.9 if lod<2 else 1.,least=(2,4),dens=.8)
 if lod<3:
  for s in(-1,1):
   with part(f'tab{(s+1)//2}',1):plate('t','white',rr(34,46,3,3),1.3,Fr((56,s*813.,-64),(1,0,0),(0,0,-s)),.3,mat=FI)
   for i,x in enumerate((47,65)):
    with onto(FI):screw(f'tab_screw{(s+1)//2}{i}',Fr((x,s*813.,-76),(1,0,0),(0,0,s)),3.9,2.3)
  for i,y in enumerate((-520,520)):
   with onto(FI):screw(f'cover_screw{i}',Fr((36,y,-46),(0,1,0),(0,0,-1)),3.6,2.2)
TZ=(17.,-33.);TX=7.
def tubes():
 for i,z in enumerate(TZ):
  f=Fr((TX,-603.,z),(1,0,0),(0,0,-1));n=1206.
  with part(f'tube{i}',3),onto(LA):
   turn('a','cap',[(0,0),(11.6,0),(12.9,1.4),(12.9,15.4),(12.5,16.2)],f,tol=(1.4,1.4,1.4,3.)[lod]);turn('b','cap',[(12.5,n-16.2),(12.9,n-15.4),(12.9,n-1.4),(11.6,n),(0,n)],f,tol=(1.4,1.4,1.4,3.)[lod])
   turn('g','tube',[(12.7,15.),(12.7,n-15.)],f,tol=(1.4,1.4,1.4,3.)[lod])
  if 1:
   for s in(-1,1):
    t=np.linspace(-pi/2,-3*pi/2,(9,9,9,5)[lod]);o=np.vstack([[(29,-10.5)],np.stack([12*np.cos(t),12*np.sin(t)],1),[(29,10.5),(29,-10.5)]])
    with part(f'socket{i}{(s+1)//2}',3):plate('s','socket',o,13.,Fr((TX,s*604.,z),(1,0,0),(0,0,-s)),1.2,mat=FI)
CX=57.;CORD=((-318.,-331.),(-352.,-268.))
def cords():
 for i,(y,end) in enumerate(CORD):
  z0=-54.1;f=Fr((CX,y,z0),(1,0,0),(0,-1,0))
  if 1:
   with part(f'bush{i}',3),onto(FI):turn('n','nickel',[(6.4,-.4),(6.4,2.8),(5.4,3.4),(3.9,3.4),(3.9,8.4),(4.8,10.2),(4.4,11),(1.9,10.4),(0,9.4)],f,(24,32,32,48)[lod],tol=(.7,.25,.4,.3)[lod],shape=lambda t,r:1.)
  zc=z0-10-20*4.3
  if 1:
   with part(f'chain{i}',3):
    t=np.linspace(0,2*pi,7);rows=[(z0+.4,.6)]
    for b in range(20):
     z=z0-9.6-b*4.3;rows+=[(z,.6),(z-1.1,1.55),(z-3.2,1.55)]
    rows.append((zc,.55));sheet('b','nickel',np.array([[(CX+r*cos(a),y+r*sin(a),z) for a in t] for z,r in rows]),FI,.01,'v',1.,(2,4),even=True,rows=range(len(rows)) if lod<1 else (0,3,len(rows)-2,len(rows)-1),cols=range(7) if lod<1 else (0,2,4,6))
   with part(f'link{i}',0),onto(FI):turn('l','nickel',[(0,-1),(2.2,-.6),(2.5,.6),(2.5,7.4),(2.1,8.4),(0,8.6)],Fr((CX,y,zc+1),(1,0,0),(0,-1,0)),tol=.5)
  a=zc-6;m=25;s=np.linspace(0,1,m);w=np.sin(s*pi*(3.2+i))*s*(1-s)*4*3.
  P=np.stack([CX+w*.6,y+w,a+(end+13-a)*s],1);P[0,2]+=(0,0,0,8.)[lod];sec=circle(1.15,n=6)
  with part(f'cord{i}',3):along('c','cord',sec,P,(1,0,0),tol=.35 if lod<1 else 1.,least=((9,7,7,5)[lod],7 if lod<1 else 4),dens=1.4,caps=False,mat=FI)
  if 1:
   e=Fr((P[-1,0],P[-1,1],end+15),(1,0,0),(0,-1,0))
   with part(f'bell{i}',3),onto(FI):turn('b','ivory',[(0,0),(1.9,0),(2.4,1.2),(2.8,5),(4.4,10.5),(4.6,13.2),(3.9,14.4),(0,14.4)],e,tol=(.7,.7,.7,.5)[lod],shape=None if lod<3 else (lambda t,r:1.),n=(48,48,48,30)[lod])
 if 1:
  y,end=CORD[0];z=end+66;x=CX-2.2
  with part('knob',3),onto(FI):f=Fr((CX,-276.,-54.1),(1,0,0),(0,-1,0));turn('n','ivory',[(8.6,-.4),(8.6,2.6),(8.,3.),(4.6,3.)],f,(24,32,32,48)[lod],tol=(.7,.25,.4,.3)[lod],shape=lambda t,r:1.);turn('k','black',[(4.6,2.6),(4.6,4.2),(6.9,4.6),(7.2,5.6),(7.2,14.2),(6.4,15.2),(0,15.4)],f,(24,32,32,48)[lod],tol=(.7,.35,.4,.3)[lod],shape=lambda t,r:1.)
  with part('tag',3):plate('t','tag',rr(12,24,2,3),1.,Fr((x,y+.5,z-9),(0,-1,0),(0,0,1)),.25,tol=(1.,1.,.2,.08)[lod],mat=FI)
  with part('knot',0),onto(FI):turn('k','cord',[(0,-3.4),(2.3,-2.6),(3.4,-.6),(3.,1.8),(1.6,3.2),(0,3.4)],Fr((CX+.4,y+.4,z+1.6),(1,0,0),(0,1,.2)),tol=.6)
def small():
 with part('rating',3,face=(0,0,-1)):l=box(25.2,74);poly('r','rating',np.stack([64+l[:-1,0],140+l[:-1,1],l[:-1,0]*0-(54.3,54.7,54.3,54.3)[lod]],1),l[:-1]*[1,-1],mat=FI)
 for i,y in enumerate((-300,300)):
  with part(f'clip{i}',1):along('c','spring',ring(18,1.,.2,1),[(-27.2,y,-79),(-27.2,y,-45.8),(-54.5,y,-45.8),(-59.4,y,-31)],(0,1,0),tol=.3,least=(3,4),mat=FI)
  with onto(FI):screw(f'clip_screw{i}',Fr((-26.7,y,-68),(0,1,0),(0,0,1)),3.4,2.1)
def model():
 frame();ends();lens()
 channel();tubes()
 cords()
 small()
