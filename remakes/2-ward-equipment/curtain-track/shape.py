"""Overhead track, end post and drop rod of the ward's folding partitions (SR2 accordion_tracks_A03..A08). Millimetres: x along the track with the end post at the wall side (+x), y across from the middle, z up from the floor.
Outline measured on accordion_tracks_A04: housing x -2417..1075, 148 wide, z 2396..2439; post x 948..1075; rod at x -1434.5 up to 3565. In the game mesh y is 22 mm lower and z starts at -1345."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
PIECE=1800. # longest strip of texture, mm
WH='white';IN='inner';ML='mill';ZN='zinc';RB='rubber'
X0,X1,XJ,XP=-2417.,1075.,-1365.,948.;ZB,ZT=2396.,2439.
def run(name,kind,sec,a,b,right,step=260,tol=.3,least=None,dens=1.,caps=True,scale=None):
 a,b=A(*a),A(*b);n_=max(1,int(np.linalg.norm(b-a)//(step*(1.3 if lod<1 else 4)))) if lod<2 else 1;P=np.array([a+(b-a)*i/n_ for i in range(n_+1)]);along(name,kind,sec,P,right,caps=caps,tol=tol,least=least or (2,4),dens=dens)
def housing():
 "Folded guard, open below between two turned-in, hemmed edges."
 o=[(-52,-43),(-74,-43),(-74,0),(74,0),(74,-43),(52,-43)];i=[(52,-40.4),(72.8,-40.4),(72.8,-1.2),(-72.8,-1.2),(-72.8,-40.4),(-52,-40.4)]
 if lod<1:L=rounded(o+i,[1,1.6,1.6,1.6,1.6,1,1,.4,.4,.4,.4,1],2)
 elif lod<2:L=np.array(o+i+o[:1],float)
 elif lod<3:L=np.array([(-51,-43),(-74,-43),(-74,0),(74,0),(74,-43),(51,-43),(51,-18),(-51,-18),(-51,-43)],float)
 else:L=box(148,43,0,-21.5)
 L=L[::-1]
 S=((X0+1.4,XJ-.5,0.,0.),(XJ+.5,X1-1.4,.35,-.35)) if lod<2 else ((X0,X1,0,0),)
 for k,(a,b,dy,dz) in enumerate(S):
  with part(f'housing{k}'):run('h',WH,L,(a,dy,ZT+dz),(b,dy,ZT+dz),(0,1,0),step=1300,tol=.2 if lod<2 else .05)
 if lod<2: # cover strip behind the joint, seen as a thin dark line only
  with part('joint',1):run('j',WH,box(140,1.,0,-1.9),(XJ-30,0,ZT),(XJ+30,0,ZT),(0,1,0),caps=True)
  for s,x in((-1,X0),(1,X1)):
   f=Fr((x,0,ZT-21.5),(0,-s*1.,0) if s>0 else (0,1.,0),(0,0,1));f=f if f.z[0]*s>0 else Fr(f.o,-f.x,f.y)
   n_=(3,1)[lod];t=np.linspace(0,pi/2,n_+1);rows=[(rr(150.4-4*(1-cos(q)),45.4-4*(1-cos(q)),1.2,1),-2+2*sin(q)) for q in t];rows=[(rr(150.4,45.4,1.2,1),-14.)]+rows
   with part(f'cap{(s+1)//2}',1):
    c=loops('side',WH,rows,f,tol=.3,least=(3,5));l=rows[-1][0];poly('face',WH,f(l[c[:-1],0],l[c[:-1],1],0),l[c[:-1]]);l=rows[0][0];poly('rim',WH,f(l[c[:-1],0],l[c[:-1],1],-14.),l[c[:-1]],dens=.4)
   with part(f'cap_foot{(s+1)//2}',1):plate('p',WH,rr(101.6,29,1,1),1.2,Fr((x-s*15.5,0,ZB+.6),(0,1,0),(1,0,0)).at(0,0,0) if 1 else W,.3)
   for q in(-1,1):screw(f'cap_screw{(s+1)//2}{q}',Fr((x-s*8.5,q*75.2,ZT-21.5),(1,0,0),(0,0,-q)),3.7,2.2)
def track():
 "Aluminium C track in the middle of the housing, clips and end stop."
 if lod>1:return
 h=[(0,0),(16,0),(16,-26),(17.4,-27.2),(17.4,-31),(16.4,-32),(5.5,-32),(5.5,-28.4),(7.3,-28.4),(8.2,-30),(14,-30),(14,-2),(0,-2)]
 if lod>0:h=[(0,0),(16,0),(17,-32),(5.5,-32),(5.5,-30),(14,-30),(14,-2),(0,-2)]
 L=np.array(h[1:-1]+[(-a,b) for a,b in h[1:-1]][::-1]);L=np.vstack([L,L[:1]])[::-1]
 for k,(a,b) in enumerate(((X0+6,XJ-.4),(XJ+.4,X1-6))):
  with part(f'ctrack{k}',1):run('c',ML,L,(a,0,ZT-1.4),(b,0,ZT-1.4),(0,1,0),step=1300,tol=.15)
 if lod>0:return
 for k in range(4):
  x=500-914*k
  for s in(-1,1):
   P=[(x,s*17.6,ZT-9),(x,s*17.6,ZT-13),(x,s*70.8,ZT-13),(x,s*70.8,ZT-27)]
   with part(f'clip{k}{s}',0):along('c',WH,ring(28,1.8,.4,1),P,(1,0,0),tol=.3,least=(4,5))
   screw(f'clip_screw{k}{s}',Fr((x,s*44,ZT-13.9),(1,0,0),(0,-1,0)),3.7,2.3)
 with part('stop',0):plate('b',RB,rounded([(-9,-12),(9,-12),(12,-8),(12,8),(9,12),(-9,12),(-12,8),(-12,-8)],[1.5]*8,2),27,Fr((X0+60,0,ZT-32.6),(1,0,0),(0,1,0)),1.2)
 with part('stop_plate',0):plate('b',ZN,rr(26,30,2,2),2,Fr((X0+60,0,ZT-35.6),(1,0,0),(0,1,0)),.4)
 screw('stop_screw',Fr((X0+60,0,ZT-35.6),(1,0,0),(0,-1,0)),4,2.2)
def post():
 "Folded end post; its shallow recess takes the fixed post of the partition."
 o=[(XP,-51.5),(XP,-74),(X1,-74),(X1,74),(XP,74),(XP,51.5),(XP+15,42.5),(XP+15,-42.5)];L=rounded(o,[.8,1.8,1.8,1.8,1.8,.8,1.,1.],2) if lod<1 else np.array(o+o[:1],float) if lod<3 else box(X1-XP,148,(XP+X1)/2,0)
 with part('post'):run('p',WH,L,(0,0,0),(0,0,ZB-1.),(1,0,0),step=1200,tol=.2)
 if lod>1:return
 for s in(-1,1):
  g=face_y((XP+X1)/2,s*74,ZB-1.,s)
  with part(f'fish{s}',1):plate('p',WH,rr(76,64,4,2),1.6,g.at(0,0,0),.4,tol=.5)
  for a in(-26,26):
   for b in(-20,20):screw(f'fish_screw{s}{a}{b}',g.at(a,b,1.6),3.7,2.2)
  # foot angle and its anchor
  P=[((XP+X1)/2,s*(74+40),1.6),((XP+X1)/2,s*76.6,1.6),((XP+X1)/2,s*75.6,42)]
  with part(f'foot{s}',1):along('a',WH,ring(50,3,.6 if lod<1 else 0,1),P,(1,0,0),tol=.4,least=(3,5))
  bolt(f'anchor{s}',Fr(((XP+X1)/2,s*97,3.1),(1,0,0),(0,1,0)),13,6.5,True,ZN)
  with part(f'anchor_end{s}',1):turn('s',ZN,[(4,6),(4,16.4),(3.4,17),(0,17)],Fr(((XP+X1)/2,s*97,3.1)),tol=.7)
  screw(f'foot_screw{s}',Fr(((XP+X1)/2+14,s*77.2,27),(1,0,0),(0,0,-s)),3.9,2.3)
def face_y(x,y,z,s):"Frame on a side face, looking out along y.";return Fr((x,y,z),(-s,0,0) if s>0 else (1,0,0),(0,0,1))
def drop():
 x,y=-1434.5,0.;q=ring(25,25,1.6,2) if lod<1 else box(25,25)
 with part('rod'):run('r',WH,q,(x,y,ZT),(x,y,3563),(1,0,0),step=1200,tol=.2,caps=False)
 if lod>2:return
 for n,z,w,s in(('low',ZT,60,1),('top',3565.,64,-1)):
  f=Fr((x,y,z),(1,0,0),(0,s,0)) # c points away from the plate's seat
  with part(f'{n}_plate',2):plate('p',WH,rr(w,w,3,2) if lod<2 else box(w,w),3,f,.5)
  if lod>1:continue
  S=ring(31.4,31.4,2,2) if lod<1 else box(31.4,31.4)
  with part(f'{n}_sleeve',1):
   g=[(S,2.8),(S,45.)];c=sheet('s',WH,np.array([f(l[:,0],l[:,1],z_) for l,z_ in g]),M0,.2,'u',1.,(2,5),even=True)[1];i=(ring(25.2,25.2,1.6,2) if lod<1 else box(25.2,25.2));poly('e',WH,f(S[c[:-1],0],S[c[:-1],1],45.),S[c[:-1]],[(f(i[c[:-1],0],i[c[:-1],1],45.),i[c[:-1]])])
  if lod<1:
   B=ring(33.6,33.6,3,2);P=np.array([f(a,b,4.3) for a,b in B])
   with part(f'{n}_weld',0):along('w','weld',circle(2.3,n=6),P,f.z,tol=.3,least=(5,7),dens=1.3)
  bolt(f'{n}_bolt',Fr(f(0,-15.7,26),(1,0,0),np.cross((0,-s,0),(1,0,0)) if 1 else W),10,4.,True,ZN)
  g=Fr(f(0,15.7,26),(1,0,0),np.cross(f.y,(1,0,0)));bolt(f'{n}_nut',g,10,5.,False,ZN)
  with part(f'{n}_bolt_end',1):turn('e',ZN,[(3,4.),(3,8.4),(2.5,9),(0,9)],g,tol=.6)
  c=w/2-8
  for i,(a,b) in enumerate(((-c,-c),(c,c),(-c,c),(c,-c))[:4 if n=='top' else 2]):screw(f'{n}_screw{i}',f.at(a,b,3.,i*31),4.7 if n=='top' else 4,2.8)
def model():
 housing();track();post();drop()
