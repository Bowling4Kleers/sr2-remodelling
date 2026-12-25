"""Narrow chain link gate leaf: two round uprights with dome caps, top and bottom pipes, a flat middle rod and a crossed brace, slim inner bars holding the net, hinge straps on one side and a drop rod with a bent handle on the other.
Millimetres, y across the leaf, front (net) toward -x, ground at z 0. Places and sizes of every part are the old model's. New: round pipes, a net of two crossed layers of wire, folded straps with bolts, bands on the inner bars."""
YH,YF=639.,-659. # hinge upright, free upright
XU=-85. # uprights' line
def pipe(name,r,a,b,tol=1.,kind='zinc',cap=False,dens=1.):
 "Round pipe from a to b."
 a,b=A(*a),A(*b);L=np.linalg.norm(b-a);d=(b-a)/L;x=A(1,0,0) if abs(d[0])<.9 else A(0,1,0);y=np.cross(d,x);f=Fr(tuple(a),tuple(np.cross(y,d)),tuple(y))
 with part(name):turn('p',kind,[(r,0),(r,L)],f,16,tol=tol if lod<3 or r>19.5 and r<20 else tol*1.4,cap=cap,dens=dens)
UP=lambda x,y,z:Fr((x,y,z),(1,0,0),(0,1,0))
def uprights():
 for k,y in enumerate((YH,YF)):
  x=-87. if k<1 else -78.
  with part(f'up{k}'):turn('p','zinc',[(0,43),(45,43),(45,2284)],UP(x,y,0),24,tol=1.2)
  with part(f'cap{k}',share='cap'):turn('c','cast',[(45,2275.5),(56,2275.5),(57,2279),(57,2314)]+[(56*cos(q),2316+52*sin(q)) for q in np.radians(np.linspace(0,90,9))[1:-1]]+[(0,2368)],UP(x,y,0),24,tol=1.2 if lod<3 else .65)
def frame():
 pipe('rail0',30.,(-83,YF+26,60),(-83,YH-26,60));pipe('rail1',30.,(-83,YF+26,2175),(-83,YH-26,2175))
 pipe('slim0',20.,(-83,533,72),(-83,533,2164),dens=.8);pipe('slim1',20.,(-80,-547,74),(-80,-547,2162),dens=.8)
 pipe('brace',19.,(-84,-550,88),(-84,533,2168),dens=.8)
 with part('middle'):along('m','zinc',ring(17,26,3.*(lod<1),1) if lod<1 else ring(17,26,0,1),np.array([(-83,-559,1161),(-83,546,1161)],float),(1,0,0),least=(2,5),tol=.05,caps=lod<3)
Z0,ZM,Z1=72.,1167.5,2263.
def net():
 "One woven net on a clear sheet, seen from both sides; the upper half wears the same picture as the lower one."
 for h,(a,b) in enumerate(((Z0,ZM),(ZM,Z1))):
  for k,s in enumerate((-1,1)):
   q=A((-556,a),(545,a),(545,b),(-556,b));u=q-A(0,a);P=np.stack([np.full(4,-113.4+s*.3),q[:,0],q[:,1]],1)
   with part(f'net{h}{k}',share='net',face=A(float(s),0,0)):poly('n','wire',P,u,mat='Net')
def hull(R,r,d,n):
 "Closed outline of a strap pulled round a pipe R and pinched to r at distance d along +x."
 a=np.arccos((R-r)/d);k=max(3,int(np.ceil((2*pi-2*a)/(2*pi/n))));t=np.linspace(a,2*pi-a,k+1);L=[(R*cos(q),R*sin(q)) for q in t];m=(7,3,1,1)[lod];u=np.linspace(-a,a,m+1)
 L+=[(d+r*cos(q),r*sin(q)) for q in u];return np.array(L+L[:1])
def strap(name,f,R,r,d,h,share):
 with part(name,share=share):plate('s','band',hull(R,r,d,(24,16,9,5)[lod]),h,f,1.2)
def bolt(name,f,l,w=17.):
 "Square headed bolt through a strap: head on one side, nut on the other."
 q=A((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1))*w/2
 for j,(c,g) in enumerate(((l/2-.2,f),(l/2-.2,Fr(tuple(f.o),tuple(f.x),tuple(-f.y))))):
  with part(f'{name}{j}',2,share='bolt',face=g.z if lod>1 else None):
   if lod>1:h=g.at(0,0,c+.6);v=q[:-1];poly('b_t','bolt',h(v[:,0],v[:,1],v[:,0]*0),v)
   else:plate('b','bolt',q,10,g.at(0,0,c),1.)
def straps():
 for k,z in enumerate((427.,1963.)): # hinge straps, eye outside
  f=Fr((-87,YH-3,z),(0,1,0),(-1,0,0));strap(f'hinge{k}',f,50.,17.,76.,68,'hinge')
  with part(f'pin{k}',2,share='pin'):turn('p','bolt',[(0,-8),(9,-8),(9,76),(0,76)],f.at(76,0,0),12,tol=.8)
  bolt(f'hb{k}',Fr((-87,YH+48,z+34),(0,1,0),(0,0,1)),52.)
 for k,(x,y,s) in enumerate(((-87.,YH,-1),(-78.,YF,1))): # top straps, pinched toward the inner bar
  f=Fr((x,y,2224),(0,s,0),(-s,0,0));strap(f'top{k}',f,50.,9.,128.,29,'top');bolt(f'tb{k}',Fr((x,y+s*112,2238.5),(0,0,1),(0,1,0)),29.8)
 for i,(k,z) in enumerate(((0,86.),(0,1257.),(1,94.),(1,1265.))): # clips between upright and inner bar
  y0,y1,x=((551,597,-83),(-617,-565,-79))[k]
  with part(f'clip{i}',share='clip'):along('c','band',ring(20,46,2.*(lod<1),1),np.array([(x,y0,z+26),(x,y1,z+26)],float),(1,0,0),least=(2,5),tol=.05,caps=lod<3)
def droprod():
 X,Y=19.,-655.;f=Fr((-78,YF,791),(1,0,0),(0,1,0));strap('collar',f,50.,20.,97.,30,'collar');bolt('cb',Fr((-10,YF,806),(1,0,0),(0,0,1)),66.)
 R=60.;t=np.radians(np.linspace(0,46,(6,3,2,1)[lod]+1));P=[(X,Y,0),(X,Y,12)][:1+(lod<3)]+[(X+R*(1-cos(q)),Y,1000+R*sin(q)) for q in t];e=P[-1];d=A(sin(t[-1]),0,cos(t[-1]));P.append(tuple(A(*e)+d*102))
 P=np.array(P,float);r=np.r_[9.,np.full(len(P)-1,12.5)]
 with part('rod'):along('r','rod',circle(12.5,n=(12,8,6,3)[lod]),P,(0,1,0),scale=lambda i,q:np.asarray(q)*r[i]/12.5,least=(len(P),5),tol=.5)
def model():
 uprights();frame();net();straps();droprod()
