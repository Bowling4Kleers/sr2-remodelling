"""Wall power box: folded steel box with a hinged, cross-broken door, caution plate, 4 inch conduit elbow into the wall and 3 inch conduit with an offset down to the floor.
Millimetres, front toward -y, wall at y 111, origin on the floor under the middle of the old model. Outline and places are the old model's; new: round pipes, hubs, couplings, hinges, handle, lock, strut with pipe strap, floor flange."""
PIECE=1000
CX,CZ,BW,BH=160.5,1656.5,443.,733. # box
FY,WY=-126.,111. # front of the box, wall
DX,DZ,DW,DH=141.,1742.,264.,418. # door
SX,SZ,SW,SH=148.,1413.,255.,185. # caution plate
PX,PL,PU=38.,-26.5,24. # lower conduit: x, y at the floor, y at the box
RP,RE=44.45,57.15 # outside of 3 inch and 4 inch conduit
EY,EZ=11.5,1872. # elbow
def shell(name,kind,cx,cz,w,h,R,rows,front=1.,back=1.,n=2):
 "Upright pan from rounded outlines: rows are (inset, y) from front to rear."
 P=np.array([np.stack([cx+q[:,0],q[:,0]*0+y,cz+q[:,1]],1) for i,y in rows for q in[ring(w-2*i,h-2*i,max(R-i,.6),n)]])
 r,c=sheet(name+'_s',kind,P,grain='u',tol=.8,even=True)
 for nm,k,d in(('f',0,front),('b',-1,back)):
  if d:q=P[k][c[:-1]];poly(name+'_'+nm,kind,q,np.stack([q[:,0]-cx,q[:,2]-cz],1),dens=d)
def tube(name,C,T,X,r,keep,dens=1.,ends=(1,1)):
 "Round pipe through the points C with directions T; X is the fixed side direction. keep: rows left at this level."
 N=24;f=np.linspace(0,2*pi,N+1);G=[]
 for o,t in zip(C,T):y=np.cross(t,X);G.append(o+r*(np.outer(np.cos(f),X)+np.outer(np.sin(f),y)))
 G=np.array(G);c=list(range(0,N+1,N//(24,12,8,6)[lod]));sheet(name,'conduit',G,tol=.001,rows=keep,cols=c,even=True,dens=dens)
 for e,k in((0,0),(1,-1)):
  if ends[e]:poly(f'{name}_e{e}','conduit',G[k][c[:-1]],r*np.stack([np.cos(f),np.sin(f)],1)[c[:-1]],dens=.42)
def elbow():
 R=100.;th=pi/2-np.arctan2(35.,114.);n=9;x0=-274.7+R*np.tan(th/2) # bend starts here
 C=[A(-52.,EY,EZ)];T=[A(-1.,0,0)]
 for k in range(n+1):a=th*k/n;C.append(A(x0-R*sin(a),EY+R-R*cos(a),EZ));T.append(A(-cos(a),sin(a),0))
 l=(139.-C[-1][1])/T[-1][1];C.append(C[-1]+l*T[-1]);T.append(T[-1])
 with part('elbow'):tube('t',C,T,A(0,0,1.),RE,[0]+[1+k for k in range(0,n+1,(1,3,3,9)[lod])]+[n+2])
 q=C[-1]-T[-1]*((C[-1][1]-108.)/T[-1][1])
 with part('rose'):turn('r','conduit',[(44,-3),(82,-3),(82,1.),(79,5),(66,9),(44,9)],Fr((q[0],108.,EZ),(1,0,0),(0,0,1)))
 X=Fr((-60.,EY,EZ),(0,0,1),(0,1,0)) # z of this frame looks to -x
 with part('hub_e'):turn('h','conduit',[(44,-1),(74,-1),(74,7),(71,9),(67,10),(67,25),(63,29),(44,29)],X)
 with part('coup_e'):turn('c','conduit',[(44,62),(61,62),(63.5,64.5),(63.5,115.5),(61,118),(44,118)],X)
def drop():
 R=110.;th=np.arccos(1-50.5/2/R);n=5;z0=1020-R*sin(th)
 C=[A(PX,PL,2.)];T=[A(0,0,1.)]
 for k in range(n+1):a=th*k/n;C.append(A(PX,PL+R-R*cos(a),z0+R*sin(a)));T.append(A(0,sin(a),cos(a)))
 for k in range(1,n+1):a=th*(1-k/n);C.append(A(PX,PU-R+R*cos(a),1020+R*(sin(th)-sin(a))));T.append(A(0,sin(a),cos(a)))
 C.append(A(PX,PU,1296.));T.append(A(0,0,1.));m=len(C)
 with part('drop'):tube('t',C,T,A(1.,0,0),RP,[[i for i in range(m) if i!=6],[0,1,3,6,9,11,12],[0,1,6,11,12],[0,1,11,12]][lod],ends=(0,1))
 with part('hub_d'):turn('h','conduit',[(34,-29),(50,-29),(54,-25),(54,-10),(58,-9),(61,-7),(61,1),(34,1)],Fr((PX,PU,1289.)))
 with part('coup_d'):turn('c','conduit',[(34,412),(48.5,412),(51,414.5),(51,485.5),(48.5,488),(34,488)],Fr((PX,PL,0.)))
 with part('flange'):turn('f','conduit',[(0,0),(78,0),(78,6),(75,9),(56,9),(52,11),(50,24),(34,24)],Fr((PX,PL,0.)))
 for i in range(4):a=pi/4+i*pi/2;rivet(f'anchor{i}',Fr((PX+65.5*cos(a),PL+65.5*sin(a),9.)),6.5,4.5,'steel')
def strut():
 "Slotted channel on the wall with a strap that holds the conduit."
 z=1185.;s=20.6;t=2.7;k=11.;i=7.
 sec=[(-s,-s),(s,-s),(s,s),(k,s),(k,s-i),(k+t,s-i),(k+t,s-t),(s-t,s-t),(s-t,-s+t),(-s+t,-s+t),(-s+t,s-t),(-k-t,s-t),(-k-t,s-i),(-k,s-i),(-k,s),(-s,s),(-s,-s)] # open side is +second direction
 with part('strut',2):
  x0,x1=PX-88,PX+88;P=np.array([[(x,WY-s-b,z+a) for a,b in sec] for x in(x0,x1)]);c=range(len(sec));sheet('s','steel',P,tol=.001,rows=(0,1),cols=c,even=True)
  for nm,q in(('a',P[0]),('b',P[1])):poly('s_'+nm,'steel',q[:-1],np.array(sec[:-1]))
 r=RP+1.7;y1=WY-2*s-1.6;h=[]
 for a in np.linspace(pi/2,pi,4):h.append((r+5+5*cos(a),y1-5+5*sin(a)))
 half=[(80.,y1)]+h;arc=[(r*cos(a),PU+r*sin(a)) for a in np.linspace(0,-pi,13)];L=half+arc+[(-x,y) for x,y in half[::-1]]
 keep=range(len(L)) if lod<1 else [0,2,5,8,11,14,17,20,22] 
 with part('strap',2):
  Q=np.array([(PX+x,y,z) for x,y in L]);d=np.gradient(Q,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];nn=np.stack([-d[:,1],d[:,0],d[:,2]],1)
  sc=[(-1.5,-16),(1.5,-16),(1.5,16),(-1.5,16),(-1.5,-16)];P=np.array([[q+a*m+A(0,0,b) for a,b in sc] for q,m in zip(Q,nn)]);sheet('b','steel',P,tol=.001,rows=keep,cols=range(5),even=True)
  for nm,q in(('a',P[0]),('z',P[-1])):poly('b_'+nm,'steel',q[:-1],np.array(sc[:-1]))
 for i,x in enumerate((-67.,67.)):rivet(f'strapbolt{i}',Fr((PX+x,y1-1.5,z),(1,0,0),(0,0,1)),7.,5.,'steel')
def box():
 with part('body'):shell('body','enamel',CX,CZ,BW,BH,4.,[(8-8*sin(a),FY+8-8*cos(a)) for a in np.linspace(0,pi/2,4)]+[(0,WY)],1.,.4)
 with part('frame',3,face=(0,-1,0)):
  rows=[(0,FY+.6),(0,FY-1.7),(.8,FY-2.5),(4.2,FY-2.5),(4.6,FY+.6)];P=np.array([np.stack([DX+q[:,0],q[:,0]*0+y,DZ+q[:,1]],1) for i,y in rows for q in[ring(DW+12-2*i,DH+12-2*i,5-min(i,3),2)]])
  sheet('ring','enamel',P,tol=.8,even=True,rows=(None,None,(0,2,3,4),(0,2,4))[lod],cols=None if lod<2 else (0,3,6,9,12))
 with part('door'):
  y0=-139.;rows=[(0,FY+.5),(0,y0+3.5)]+[(3.5-3.5*cos(a),y0+3.5-3.5*sin(a)) for a in np.linspace(0,pi/2,4)[1:]]
  P=np.array([np.stack([DX+q[:,0],q[:,0]*0+y,DZ+q[:,1]],1) for i,y in rows for q in[ring(DW-2*i,DH-2*i,max(5-i,1.5),2)]])
  r,c=sheet('edge','enamel',P,grain='u',tol=.8,least=(2,5),even=True);q=P[-1][c];key=island('face',DW,DH,'enamel','u',1.,M0);uv=np.stack([q[:,0]-DX+DW/2,q[:,2]-DZ+DH/2],1);m=len(q)
  add(np.vstack([q,[(DX,-156.,DZ)]]),[(j,j+1,m) for j in range(m-1)],np.vstack([uv,[(DW/2,DH/2)]]),key)
 k=17/132;S_=lambda x,z:Fr((x,-156+k*(x-DX),z),(1,k,0),(0,0,1)) # the right field of the cross-broken door
 with part('grip'):plate('b','handle',ring(60,48,5,2),3.4,S_(235.,1733.).at(0,0,-.6),b=1.)
 with part('pull'):plate('p','handle',ring(50,20,4,2),9.,S_(235.,1743.).at(0,0,2.4),b=2.2)
 with part('lock'):turn('l','handle',[(0,-.6),(12,-.6),(12,2.),(10.5,3.4),(0,3.4)],S_(232.,1798.))
 for i,z in enumerate((1853.,1637.)):
  with part(f'barrel{i}',share='barrel'):turn('b','handle',[(0,-50),(4.7,-50),(5.6,-49.),(5.6,49.),(4.7,50),(0,50)],Fr((3.2,-133.4,z)))
  with part(f'leaf{i}',share='leaf'):plate('l','enamel',ring(27,96,2.5,2),2.9,Fr((-11.5,FY+.6,z),(1,0,0),(0,0,1)),b=.5)
  for j,d in enumerate((-32.,32.)):rivet(f'leafrivet{i}{j}',Fr((-14.,FY-2.3,z+d),(1,0,0),(0,0,1)),4.2,2.2,'enamel')
 with part('sign'):plate('s','sign',ring(SW,SH,4,2),1.9,Fr((SX,FY+.5,SZ),(1,0,0),(0,0,1)),b=.4)
 for i,(a,b) in enumerate(((-1,-1),(1,-1),(-1,1),(1,1))):rivet(f'signrivet{i}',Fr((SX+a*121.5,FY-1.4,SZ+b*86.5),(1,0,0),(0,0,1)),3.,1.6,'steel')
def model():box();elbow();drop();strut()
