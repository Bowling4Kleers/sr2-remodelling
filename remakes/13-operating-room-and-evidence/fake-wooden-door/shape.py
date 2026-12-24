"""Shut wooden door in a wood trim, with a tread plate, a thumb latch handle, a square lock plate and a blank board on a string. Millimetres, front toward -y. Built straight in the trim's own frame and turned at the end, because the game stores it turned and leaning by about one degree.
Sizes and places are the old model's, also the leaf that sits deeper on the handle side and the board that hangs a little crooked. New: rounded trim with the head board on top of the side boards, a grip bent from one bar, a thumb piece on a neck, a lock cylinder, screws, a nail with a head and a real string."""
PIECE=900
EX,EY,EZ,O_=A(.999733,-.022314,.005959),A(.022405,.999627,-.015625),A(-.005608,.015755,.99986),A(7.96,-56.22,9.536)
def turned(P):P=np.asarray(P,float);return O_+P[...,:1]*EX+P[...,1:2]*EY+P[...,2:3]*EZ
def way(v):return v[0]*EX+v[1]*EY+v[2]*EZ
def fr(o,x,y):return Fr(turned(A(*o)),way(x),way(y))
def box(w,h,x=0,y=0):return A((x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2),(x-w/2,y-h/2),(x+w/2,y-h/2))
IN,OUTER,TOP,HEAD,DEEP=669.5,740.5,2367.,2438.,71.
LEAF=fr((0,27.,0),(1,.0214,0),(0,-.0025,1)) # across, up, out toward the viewer
def shift(f,o,x,y):return Fr(f(*o),f.x*x[0]+f.y*x[1]+f.z*x[2],f.x*y[0]+f.y*y[1]+f.z*y[2])
def trim():
 q=[(0,DEEP),(0,3.)]+[(3-3*cos(a),3-3*sin(a)) for a in np.linspace(0,pi/2,4)[1:]]+[(65.,0.)]+[(65+6*sin(a),6-6*cos(a)) for a in np.linspace(0,pi/2,5)[1:]]+[(OUTER-IN,DEEP),(0,DEEP)]
 # section: first direction outward, second direction is path x outward; the depth runs along +y
 S=np.array([(a,-b) for a,b in q])
 for n,P,o in(('trim_l',[(-IN,0,0),(-IN,0,TOP+.4)],(-1,0,0)),('trim_r',[(IN,0,TOP+.4),(IN,0,0)],(1,0,0)),('trim_h',[(-OUTER,0,TOP),(OUTER,0,TOP)],(0,0,1))):
  with part(n):along('t','trim',S,turned(np.array(P,float)),way(o),tol=.5)
def panel(kind,L,t,F,b,back,edge=1.):
 "Flat plate whose hidden back takes little room on the texture."
 L=np.asarray(L,float);b=b if lod<1 else 0;I=inset(L,b) if b else L;R=[(L,0.)]+([(L,t-b)] if b else [])+[(I,t)]
 _,c=sheet('p_e',kind,np.array([F(q[:,0],q[:,1],z) for q,z in R]),grain='u',dens=edge,least=(len(R),4),even=True);k=c[:-1]
 poly('p_low','raw',F(L[k,0],L[k,1],0.),L[k],dens=back);poly('p_top',kind,F(I[k,0],I[k,1],t),I[k])
def leaf():
 with part('leaf'):panel('leaf',box(2*IN+4,TOP-1.,0,TOP/2+2.5),26.,LEAF.at(0,0,-26.),0,.45,.45)
 with part('kick'):panel('tread',rounded([(664,10),(664,350),(-664,350),(-664,10)],[4]*4,3),3.,LEAF.at(0,0,-.4),.9,.42)
 L=[(x,z) for z in(21.,339.) for x in np.linspace(-651,651,8)]+[(s*652.,z) for s in(-1,1) for z in(127.,233.)]
 for i,(x,z) in enumerate(L):dome(f'kick_screw{i}','screw',LEAF.at(x,z,2.5,turn=13+61*i%360),4.6,1.8,'kick_screw')
def dome(n,kind,f,r,h,share=None,k=(12,6)):
 stamp_(n,f,r,kind)
 with part(n,share=share,face=f.z if lod>1 else None):
  if lod>1:q=circle(r,n=4)[:-1];poly('f',kind,f(q[:,0],q[:,1],.2),q);return
  q=circle(r,n=k[lod]);i=q*.6;sheet('e',kind,np.array([f(a[:,0],a[:,1],z) for a,z in((q,-.4),(q,h*.3),(i,h))]),grain='u',tol=.001,rows=(0,1,2) if lod<1 else (0,2),cols=range(k[lod]+1),even=True);poly('t',kind,f(i[:-1,0],i[:-1,1],h),i[:-1])
def smooth(P,n):
 "Even curve through points (Catmull and Rom)."
 P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
 for i in range(1,len(Q)-2):
  a,b,c,d=Q[i-1:i+3]
  for t in np.linspace(0,1,n+1)[:-1]:o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
 return np.array(o+[P[-1]])
def handle():
 F=LEAF.at(550.5,0,0)
 with part('plate_up'):
  h=[(0,881),(9,882.5),(15,889),(17,900),(24,925),(33,958),(35,980),(31,992),(18,997),(0,998)];h=smooth(h,3);L=np.vstack([h,h[::-1][1:]*A(-1,1)]);plate('p','iron',L,5.,F.at(0,0,-.4),1.6,under='raw',dens=1.8)
 with part('plate_low'):
  h=[(0,661),(15,663),(23,674),(24,690),(20,710),(13,727),(6,735),(0,736.5)];h=smooth(h,3);L=np.vstack([h,h[::-1][1:]*A(-1,1)]);plate('p','iron',L,5.,F.at(0,0,-.4),1.6,under='raw',dens=1.8)
 with part('grip'):
  c=smooth([(704,2),(712,20),(724,36),(741,44.5),(770,45.5),(805,43.5),(840,43.5),(864,44),(879,36),(887,20),(891,2)],5);b_=c[:,0];w=np.interp(b_,(704,724,741,800,860,880,891),(15,12.5,12.,14.,12.5,11,10));d=np.interp(b_,(704,724,741,800,860,880,891),(5,6,7,8.5,7,6,5));t=np.linspace(0,2*pi,21)
  along('g','iron',np.stack([np.cos(t),np.sin(t)],1),F(0*b_,c[:,0],c[:,1]),F.x,scale=lambda i,s:[(x*w[i],y*d[i]) for x,y in s],dens=1.8,tol=.5)
 with part('thumb'):
  G=shift(F,(0,923.,3.),(1,0,0),(0,.13,1));h=smooth([(5,0),(5,11),(8,16),(13,23),(13.2,30),(8,36),(0,38)],3);L=np.vstack([h,h[::-1][1:]*A(-1,1),h[:1]]);plate('p','iron',L,5.,G.at(0,0,-2.5),1.5,dens=1.8)
 for i,(x,z) in enumerate(((0,984.),(-22,961.),(22,961.),(-12.5,680.),(12.5,680.))):dome(f'latch_screw{i}','slot',F.at(x,z,4.4,turn=(17,74,-40,112,33)[i]),4.2,1.6,'latch_screw')
 K=LEAF.at(549.,1060.,0)
 with part('lock'):plate('p','iron',rounded([(28,-25.5),(28,25.5),(-28,25.5),(-28,-25.5)],[5]*4,4),5.,K.at(0,0,-.4),1.6,under='raw',dens=1.8)
 with part('cylinder'):turn('c','barrel',[(13.5,-.4),(13.5,4.),(12.4,5.),(0,5.)],K.at(0,0,4.5),24,dens=2.)
 for i,z in enumerate((-19.8,19.8)):dome(f'lock_screw{i}','slot',K.at(0,z,4.4,turn=(25,-52)[i]),3.4,1.3,'latch_screw')
def sign():
 B=LEAF.at(-13.2,1725.,.2,turn=-1.05)
 with part('board'):plate('p','board',box(495,191),19.,B,1.6,under='raw')
 N=LEAF.at(-8.,1916.,0);e=[]
 with part('nail'):turn('n','nail',[(3.,-3.),(3.,24.),(7.2,24.4),(7.2,26.),(5.4,27.),(0,27.2)],N,12)
 a,b=B(-222.,94.5,10.),B(222.,94.5,10.);r=5.3;inv=lambda p:A((p-N.o)@N.x,(p-N.o)@N.y,(p-N.o)@N.z);a,b=inv(a),inv(b);c0=13.
 def touch(p,s):
  d=np.hypot(*p[:2]);g=np.arctan2(p[1],p[0]);return g-s*np.arccos(r/d)
 g0,g1=touch(a,1),touch(b,-1);g0=g0%(2*pi);g1=g1%(2*pi);t=np.linspace(g0,g1,7);P=np.vstack([a[None],np.stack([r*np.cos(t),r*np.sin(t),c0+0*t],1),b[None]])
 u=np.linspace(0,2*pi,7);k=6
 with part('string'):along('s','string',2.2*np.stack([np.cos(u),np.sin(u)],1),N(P[:,0],P[:,1],P[:,2]),N.z,dens=1.2,tol=.4)
def model():trim();leaf();handle();sign()
