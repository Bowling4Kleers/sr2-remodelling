"""Tall garden gate leaf of square bar iron, 3044 x 4663 mm. Millimetres, x right, y away, z up, longest foot on 0; diamonds and lock cover on the far side as on the old model.
Two stiles (the right one with a longer foot), two inner uprights, four levels of rails, six thin bars (one bent out near its foot), three stepped diamond plates riveted over two bars, a lock case with a cover whose lower edge is bent off.
Places, sizes, bend and foot lengths are the old model's. New: worked edges, welds at every joint, packing strips and rivets that hold the diamonds, a real case behind the lock cover, key plates and a drop ring."""
PIECE=2400
G0=2258. # the old model's middle above its longest foot
CY=-18.
def tidy(L):
 "Closed outline without points in the middle of straight edges."
 L=np.array(L,float);L=L[:-1] if np.allclose(L[0],L[-1]) else L;a_,b_=L-np.roll(L,1,0),np.roll(L,-1,0)-L;L=L[np.abs(a_[:,0]*b_[:,1]-a_[:,1]*b_[:,0])>1e-6];return np.r_[L,L[:1]]
def sec(w,h,r=5.):return tidy(ring(w,h,(r,r*.9,0,0)[lod],(2,1,1,1)[lod]))
def bead(name,w,d,fr,o,h):
 "Weld round the end of a bar: fr stands on the face it meets, c out along the bar."
 if lod>0:return
 k=[tidy(ring(w+2*q,d+2*q,5+q,1)) for q in(o-.6,o,o*.45,-.8)];z=(-.6,1.2,h*.62,h)
 sheet(name,'weld',np.array([fr(l[:,0],l[:,1],c) for l,c in zip(k,z)]),tol=.001,rows=[0,1,2,3],cols=list(range(len(k[0]))),even=True)
def up(name,x,w,d,z0,z1,y=CY,ends='',share=None,o=6.):
 "Upright bar; ends: b and t get a weld where they meet a rail."
 with part(name,share=share):
  along('b','iron',sec(w,d),[(x,y,z0+G0-(.3 if 'b' in ends else 0)),(x,y,z1+G0+(.3 if 't' in ends else 0))],(1,0,0),tol=.001,dens=.85 if z1-z0>4000 else 1.)
  if 'b' in ends:bead('wb',w,d,Fr((x,y,z0+G0)),o,8.)
  if 't' in ends:bead('wt',w,d,Fr((x,y,z1+G0),(1,0,0),(0,-1,0)),o,8.)
def rail(name,z,h,d,x0,x1,o):
 with part(name):
  along('b','iron',sec(d,h),[(x0-.3,CY,z+G0),(x1+.3,CY,z+G0)],(0,1,0),tol=.001)
  bead('wb',d,h,Fr((x0,CY,z+G0),(0,1,0),(0,0,1)),o,9.);bead('wt',d,h,Fr((x1,CY,z+G0),(0,-1,0),(0,0,1)),o,9.)
STILE=(-1486.5,1486.5);INNER=(-645.5,611.5);HALF=35.5
def frame():
 up('stileleft',STILE[0],71,78,-2104,2405);up('stileright',STILE[1],71,78,-2258,2405)
 for n,x in zip(('innerleft','innerright'),INNER):up(n,x,71,77,-2105,2333.5,ends='t',o=2.,share='inner')
 rail('railtop',2369.3,71.4,73,STILE[0]+HALF,STILE[1]-HALF,2.4)
 X=[STILE[0]+HALF,INNER[0]-HALF,INNER[0]+HALF,INNER[1]-HALF,INNER[1]+HALF,STILE[1]-HALF]
 for i in range(3):
  rail(f'railhigh{i}',1670.5,71,70,X[2*i],X[2*i+1],3.5);rail(f'raillow{i}',-2015.5,71,73,X[2*i],X[2*i+1],2.4)
 rail('railmid',-102.5,71,68,X[2],X[3],4.)
LOW,HIGH=-1980.,1635.
def push(z):
 "How far the bent bar is out of line, 0 to 1: pushed most 360 mm above the bottom rail."
 q=np.arange(LOW-600,HIGH+600,10.);t=np.where(q>-1620,(HIGH-q)/(HIGH+1620),(q-LOW)/(-1620-LOW));g=np.exp(-(np.arange(-20,21)*10/75.)**2/2);t=np.convolve(t,g/g.sum(),'same');v=np.interp(z,q,t);return v-np.interp(z,(LOW,HIGH),(np.interp(LOW,q,t),np.interp(HIGH,q,t)))
def thin_bars():
 y=-18.5
 up('thin0',-1249,42,49,LOW,HIGH,y,'bt');up('thin4',889,42,49,LOW,HIGH,y,'bt');up('thin5',1230,42,49,LOW,HIGH,y,'bt')
 for i,x in((2,-173.5),(3,167.)):up(f'thin{i}low',x,42,49,LOW,-138,y,'bt',share='thinlow');up(f'thin{i}high',x,42,49,-67,HIGH,y,'bt',share='thinhigh')
 z=np.r_[LOW-.3,np.arange(LOW+45,-1150,45.),HIGH+.3];k=push(z);k[0]=k[-1]=0;P=np.stack([-908-26.*k,y-27.*k,z+G0],1)
 with part('thin1'):
  along('b','iron',sec(42,49),P,(1,0,0),tol=(1.5,1.2,1.4,1.2)[lod]);bead('wb',42,49,Fr((-908,y,LOW+G0)),6.,8.);bead('wt',42,49,Fr((-908,y,HIGH+G0),(1,0,0),(0,-1,0)),6.,8.)
def pin(name,o,x,r=11.):
 f=Fr(o,x,(0,0,1));q=[(r+2,-.5),(r+1.2,3.4),(r*.72,7.),(0,8.4)] if lod==0 else [(r+2,-.5),(r*.75,6.),(0,8.4)]
 with part(name,2,share='pin',face=f.z):
  if lod>1:c=circle(r+1,n=(4,4,8,4)[lod])[:-1];poly('flat','pin',f(c[:,0],c[:,1],.5),c,dens=1.4)
  else:turn('r','pin',q,f,n=12,shape=lambda t,r:1.,dens=1.4)
def diamond(i,z):
 "Raised plate with a sloping edge and a sunk field; it stands off the bars on two packing strips."
 f=Fr((1048.5,0,z+G0),(-1,0,0),(0,0,1)) # c points away from the viewer, to the far side
 R_=[(372.5,284.3,27.3),(372.5,284.3,32.),(322.,246.,66.),(318.,242.8,68.3),(276.,210.5,68.3),(270.,206.,62.5)];k=[[0,1,2,3,4,5],[0,1,3,4,5],[0,3,5],[0,3,5]][lod];c=lambda a,b:np.array([(a,0),(0,b),(-a,0),(0,-b)],float)
 L=[c(a,b) for a,b,_ in R_];l=np.r_[0,[np.hypot((R_[j][0]-R_[j+1][0])*.606,R_[j][2]-R_[j+1][2]) for j in range(5)]].cumsum()
 with part(f'diamond{i}'):
  for s in range(4):
   e=unit(L[0][(s+1)%4]-L[0][s]);P=np.array([[f(*L[j][m],R_[j][2]) for m in(s,(s+1)%4)] for j in range(6)]);T=np.array([[(L[j][m]@e,l[j]) for m in(s,(s+1)%4)] for j in range(6)]);sheet(f's{s}','plate',P,flat=T,rows=k,cols=[0,1])
  q=L[5];poly('field','plate',f(q[:,0],q[:,1],62.5),q);q=L[0];poly('rear','plate',f(q[:,0],q[:,1],27.3),q)
  for m,x in(('a',889),('b',1230)):along('strip'+m,'plate',tidy(ring(40,196,.001,1)),[(x,5.7,z+G0),(x,27.6,z+G0)],(1,0,0),caps=False,tol=.001,least=(2,5))
 for m,x in enumerate((889,1230)):
  for n,h in enumerate((-62,62)):pin(f'pinf{i}{m}{n}',(x,-43.,z+h+G0),(1,0,0));pin(f'pinb{i}{m}{n}',(x,62.5,z+h+G0),(-1,0,0))
def lift(z):return 14.*np.clip((-1290.-z)/287.,0,1)**1.7
def keyplate(name,f):
 h=[(5.5*sin(t),12+5.5*cos(t)) for t in np.linspace(-2.6,2.6,9)]+[(2.4,-9),(-2.4,-9)];h=np.array(h+h[:1])[::-1]
 with part(name,2):
  if lod>1:c=rounded([(-20,-44),(20,-44),(20,44),(-20,44)],(6,)*4,1)[:-1];poly('p_top','key',f(c[:,0],c[:,1],.5),c,dens=1.4)
  else:plate('p','key',rounded([(-20,-44),(20,-44),(20,44),(-20,44)],(6,)*4,(3,1)[lod]),4.,f,b=.8,holes=[h] if lod<1 else (),dens=1.4)
def lock():
 z0,z1=-1577.,-859.
 with part('case'):along('b','iron',tidy(ring(181.6,35.7,(2.,0,0,0)[lod],1)),[(-1360.5,3.15,z0+22+G0),(-1360.5,3.15,z1-14+G0)],(1,0,0),tol=.001)
 z=np.r_[z0,z0+45,z0+95,z0+150,z0+215,z0+287,z1];P=np.stack([0*z-1381,27.2+lift(z),z+G0],1)
 with part('cover'):along('b','plate',tidy(ring(264,12,(1.6,0,0,0)[lod],1)),P,(1,0,0),tol=(.5,1,1,1)[lod])
 for i,(x,h) in enumerate(((-1489,-884),(-1273,-884),(-1489,-1262),(-1273,-1262))):pin(f'pinc{i}',(x,33.2,h+G0),(-1,0,0),8.)
 keyplate('keyfar',Fr((-1381,33.2,-1130+G0),(-1,0,0),(0,0,1)));keyplate('keynear',Fr((-1360,-14.7,-1130+G0),(1,0,0),(0,0,1)))
 f=Fr((-1381,33.2,-985+G0),(-1,0,0),(0,0,1))
 with part('boss',2,face=f.z):
  if lod>1:c=circle(22,n=6)[:-1];poly('flat','key',f(c[:,0],c[:,1],.5),c,dens=1.4)
  else:turn('r','key',[(22.,-.4),(20.5,4.),(12.,6.),(11.,17.),(7.,20.5),(0,21.3)],f,n=16,shape=lambda t,r:1.,dens=1.4)
 n,m=((24,8),(14,6),(12,6),(6,3))[lod];g=f.at(0,-36,12.5);A_,B_=np.meshgrid(np.linspace(0,2*pi,n+1),np.linspace(0,2*pi,m+1),indexing='ij');r_=38+6.3*np.cos(B_)
 with part('dropring',2):sheet('t','key',g(r_*np.cos(A_),r_*np.sin(A_),6.3*np.sin(B_)),tol=.001,rows=list(range(n+1)),cols=list(range(m+1)),even=True,dens=1.4)
def model():
 frame();thin_bars()
 for i,z in enumerate((-1282.5,-221.,862.)):diamond(i,z)
 lock()
