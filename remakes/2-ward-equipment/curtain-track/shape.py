"""Overhead track, end post and drop rod of the ward's folding partitions (SR2 accordion_tracks_A03..A08). Millimetres: x along the track with the end post at the wall side (+x), y across from the middle, z up from the floor.
Outline measured on accordion_tracks_A04: housing x -2417..1075, 148 wide, z 2396..2439; post x 948..1075; rod at x -1434.5 up to 3565. In the game mesh y is 22 mm lower and z starts at -1345."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
PIECE=4000. # every length is one strip of texture: a cut in the middle costs triangles that show nothing
WH='white';RL='rail';IN='inner';ML='mill';ZN='zinc';RB='rubber'
X0,X1,XJ,XP=-2417.,1075.,-1365.,948.;ZB,ZT=2396.,2439.
def headed(name,fr,r,h,drive=True,upto=2):
 "Low round head as on the photos and in the section: domed, never a flat disc."
 stamp_(name,fr,r,ZN,drive)
 if lod>upto:return
 with part(name,upto):
  if lod>1:o=circle(r*.95,n=6)[:-1];poly('top',ZN,fr(o[:,0],o[:,1],min(h*.8,.5)),o*.84,dens=1.5);return
  turn('h',ZN,[(r,-.2),(r*.93,h*.4),(r*.68,h*.78),(r*.36,h),(0,h)] if lod<1 else [(r,-.2),(r*.7,h*.8),(0,h)],fr,12,tol=.1,least=(2,3))
def run(name,kind,sec,a,b,right,step=260,tol=.3,least=None,dens=1.,caps=True,scale=None):
 a,b=A(*a),A(*b);n_=max(1,int(np.ceil(np.linalg.norm(b-a)/PIECE))) # same cuts at every level, so the paint fits all of them
 P=np.array([a+(b-a)*i/n_ for i in range(n_+1)]);along(name,kind,sec,P,right,caps=caps,tol=tol,least=least or (2,4),dens=dens)
GB=ZB+3.1 # underside of the guard; only the round lips of the track hang lower, as in the maker's section
def arc(cx,cy,r,a,b,n):t=np.radians(np.linspace(a,b,n+1));return [(cx+r*np.cos(q),cy+r*np.sin(q)) for q in t]
def housing():
 "Steel header, and below it the maker's ceiling contact guard: one sheet that runs up round the track and ends in a rolled hem on both sides."
 n=(3,2,1,1)[lod];w=74.;t=1.6;H=GB-ZT
 o=[(-w+1.2,H+4.9),(-w+1.2,0),(w-1.2,0),(w-1.2,H+4.9)];i=[(w-2.6,H+4.9),(w-2.6,-1.4),(-w+2.6,-1.4),(-w+2.6,H+4.9)]
 L=rounded(o+i,[.2,2.2,2.2,.2,.2,.8,.8,.2],(2,2,1,1)[lod])[::-1]
 with part('header'):run('h',RL,L,(X0+1.4,0,ZT),(X1-1.4,0,ZT),(0,1,0),step=1300,tol=(.2,.2,.2,.1)[lod])
 # half of the guard, from the middle of its top round to the return of the hem; sizes off the section on page 14 (the wing is as wide as the game's rail)
 # closed outline: visible underside first, then the upper side back
 vis=[(w-9.2,4.8)]+arc(w-2.4,2.4,2.4,90,-90,2*n)+arc(18.4,2.4,2.4,270,180,n)[0:]+arc(14.0,30.2,2.0,0,90,n)
 up=arc(14.0,30.2,3.6,90,0,n)+arc(18.6,2.6,1.0,180,270,n)+[(w-2.4,1.6)]+arc(w-2.4,2.4,.8,-90,90,n)[1:]+[(w-9.2,3.2)]
 L=np.array(vis+[(-a,b) for a,b in vis[::-1]]+[(-a,b) for a,b in up[::-1]]+up)
 if lod>1:L=np.array([(w,0),(w,4.8),(17.6,4.8),(17.6,33.8),(-17.6,33.8),(-17.6,4.8),(-w,4.8),(-w,0),(-16,0),(-16,32.2),(16,32.2),(16,0)]) # far away the wings are closed bars
 L=np.vstack([L,L[:1]])
 ar=.5*np.sum(L[:-1,0]*L[1:,1]-L[1:,0]*L[:-1,1]);L=L if ar<0 else L[::-1]
 with part('guard'):run('g',RL,L,(X0+1.4,0,GB),(X1-1.4,0,GB),(0,1,0),step=1300,tol=(.1,.2,.4,.6)[lod],least=(2,4))
 # cap slid over the free end: folded from one sheet, slit at its corners, held by a screw through the round hole of each side
 c=1.2;q=[(-w-c,-44),(-w-c,c),(w+c,c),(w+c,-44)];b=[(w+.1,-44),(w+.1,.1),(-w-.1,.1),(-w-.1,-44)];K_=rounded(q+b,[.2,1.6,1.6,.2,.2,.4,.4,.2],(2,1,1,1)[lod])[::-1]
 with part('cap',2):
  if lod<3:run('c',WH,K_,(X0-c,0,ZT),(X0+99,0,ZT),(0,1,0),step=1300,tol=.2)
  a,q_=w-.3,w-1.6;F_=[(-q_,-21.3),(q_,-21.3),(q_,-1.6),(a,-1.6),(a,21.3),(-a,21.3),(-a,-1.6),(-q_,-1.6)] if lod<2 else box(2*w-.6,42.6,0,0) # its corners stand open over the lower half
  plate('f',WH,F_,c,Fr((X0,0,ZT-21.9),(0,-1,0),(0,0,1)),.2)
 for s_ in(-1,1):headed(f'cap_screw{(s_+1)//2}',Fr((X0+26,s_*(w+c),ZT-22),(1,0,0),(0,0,-s_)),3.7,2.2)
def track():
 "No. 5 aluminium track, 1-1/4 x 1-1/4 in: the maker's section, bead for bead."
 n=(3,2,1,1)[lod];z=lambda v:35.9-v # mm above the underside of the guard
 o=[(9.4,z(36.2))]+[(a,z(b)) for a,b in((9.6,35.8),(10.2,35.4),(12.8,35.4))]+[(a,z(b)) for a,b in((14.2,35.1),(15.4,33.9),(15.9,32.3))]+[(15.9,z(4.8)),(15.3,z(4.1))]
 bead=[(9.4,36.2),(8.9,37.8),(8.0,38.6),(6.6,39.0),(5.2,38.5),(4.7,37.8),(5.1,37.1),(6.0,37.2),(7.2,37.2),(8.0,36.4),(7.6,35.4),(6.5,34.9),(5.2,35.4),(4.6,34.7),(4.9,34.1),(6.7,33.4)]
 if lod==1:bead=bead[:1]+[(8.0,38.6),(5.2,38.5),(4.7,37.6),(7.2,37.2),(7.6,35.4),(5.0,35.3),(4.9,34.1),(6.7,33.4)]
 if lod>1:bead=[(9.4,36.2),(7,39.0),(4.7,37.8),(4.7,34.2),(6.7,33.4)]
 inner=[(11.2,33.4),(12.7,31.9),(12.9,29.5),(13.7,28.8),(14.0,28.4),(14.0,7.7),(12.5,6.2)] if lod<2 else [(12.7,33.4),(14.0,28.8),(14.0,6.2)]
 half=[(a,b) for a,b in o[::-1]]+[(a,z(b)) for a,b in bead[1:]]+[(a,z(b)) for a,b in inner] # from the top corner down the outside, round the lip and back up the inside
 L=np.array(half+[(-a,b) for a,b in half[::-1]]);L=np.vstack([L,L[:1]]);ar=.5*np.sum(L[:-1,0]*L[1:,1]-L[1:,0]*L[:-1,1]);L=L if ar<0 else L[::-1]
 with part('ctrack',2):run('c',ML,L,(X0+2,0,GB),(X1-2,0,GB),(0,1,0),step=1300,tol=(.05,.1,.3,.5)[lod],least=(2,6))
def track_screws():
 "Slotted round head screws through the top of the track into the header, as the section shows; one under each hanger clip, 36 in apart."
 for i,x in enumerate(np.arange(X0+300,XP-100,914.4)):headed(f'track_screw{i}',Fr((x,0,GB+29.7),(1,0,0),(0,-1,0)),3.9,3.3,'slot',1)
def post():
 "Folded end post; its shallow recess takes the fixed post of the partition, screwed through its back to the wall."
 o=[(XP,-51.5),(XP,-74),(X1,-74),(X1,74),(XP,74),(XP,51.5),(XP+15,42.5),(XP+15,-42.5)];L=rounded(o,[.8,1.8,1.8,1.8,1.8,.8,1.,1.],2)
 with part('post'):run('p',WH,L,(0,0,0),(0,0,GB-.2),(1,0,0),step=1200,tol=.2 if lod<1 else 1.)
 for i_,z in enumerate((150,850,1550,2250)):
  for s_ in(-1,1):headed(f'post_screw{i_}{(s_+1)//2}',Fr((XP+15,s_*28,z),(0,1,0),(0,0,1)) if 0 else Fr((XP+15,s_*28,z),(0,-1,0),(0,0,1)),3.7,2.2)
def drop():
 x,y=-1434.5,0.;q=ring(25,25,1.6,2)
 with part('rod'):run('r',WH,q,(x,y,ZT),(x,y,3563),(1,0,0),step=1200,tol=.2,caps=False)
 U=[(-15.7,0),(15.7,0),(15.7,34.3),(12.8,34.3),(12.8,3.2),(-12.8,3.2),(-12.8,34.3),(-15.7,34.3)] # folded channel: tube of 25 drops in, one screw through both legs (maker's sheet: 9623 flange, 9624 socket)
 for n,z,s in(('low',ZT,1),('top',3565.,-1)):
  f=Fr((x,y,z),(1,0,0),(0,s,0)) # c points away from the seat
  if n=='top':
   with part('top_plate',2):plate('p',WH,rr(64,64,1,1),4.,f,.4)
  h=4. if n=='top' else 0.
  L=np.array(U+U[:1],float)[::-1];P=[f(14.3,0,h),f(-14.3,0,h)] # legs stand to both sides across the rail, open along it
  with part(f'{n}_channel',1):along('u',WH,L*[-1,1],P,-f.y,caps=True,tol=.1,least=(2,8))
  b=Fr(f(0,-15.7,h+17.2),(1,0,0),np.cross(f.y,(1,0,0))*1.);b=b if b.z@f.y<0 else Fr(b.o,b.x,-b.y)
  headed(f'{n}_screw',b,5.9,4.)
  d=Fr(f(0,15.7,h+17.2),(1,0,0),np.cross(f.y,(1,0,0)));d=d if d.z@f.y>0 else Fr(d.o,d.x,-d.y);bolt(f'{n}_nut',d,11.1,5.6,False,ZN)
  with part(f'{n}_cap',1):turn('c',ZN,[(5.2,5.3),(5.2,7.4),(4.6,9.7),(3.1,11.3),(1.4,11.85),(0,11.9)],d,tol=.35 if lod<1 else .8)
def model():
 housing();track();track_screws();post();drop()
