"""Three metre whiteboard with marker tray. Millimetres, readable side towards +y as in the game.
Outer size, frame width, tray and board level are the old model's. New: mitred rounded frame, board set 5 back in it, rolled tray with end caps, galvanized back with two hangers, eraser and three markers."""
PIECE=4000
XO,ZL,ZH,YB,YF=1535.,16.,1632.,-50.,-4.
def bar(n,p,q,a):
 "One side of the frame from outer corner p to outer corner q (x, z), a points inwards; both ends cut at 45 degrees."
 S=[(36,YB),(36,YF-3.5),(32.5,YF),(3.5,YF),(0,YF-3.5),(0,YB),(36,YB)];p,q,a=A(*p),A(*q),A(*a);d=unit(q-p);P=[]
 for s,y in S:P.append([(*(p+a*s+d*s),y),(*(q+a*s-d*s),y)])
 P=np.array(P)[...,[0,2,1]];sheet(n,'alu',P,grain='u',tol=.8)
def tray():
 "Section in depth and height: runs under the frame, flat floor, raised lip in front."
 return [(-52,0),(43,0),(49,3.5),(51,8),(50,14),(47.5,14.5),(45.5,7.5),(42,5),(3,5),(0,8),(-1.5,17),(-52,17)]
def model():
 with part('frame'):
  bar('low',(-XO,ZL),(XO,ZL),(0,1));bar('top',(XO,ZH),(-XO,ZH),(0,-1));bar('right',(XO,ZL),(XO,ZH),(-1,0));bar('left',(-XO,ZH),(-XO,ZL),(1,0))
 R=np.array([(0,0),(3002,0),(3002,1549),(0,1549)],float)
 with part('board',orient=False):poly('board','board',Fr((1501,-9,50),(-1,0,0),(0,0,1))(R[:,0],R[:,1],0),R)
 with part('back',orient=False):poly('back','galv',Fr((-1501,-22,50),(1,0,0),(0,0,1))(R[:,0],R[:,1],0),R,dens=.45)
 S=tray();S=np.array(S+S[:1],float)
 with part('tray'):
  P=np.array([[(-1525,y,z),(1525,y,z)] for y,z in S]);sheet('tray','alu',P,grain='u',tol=.8)
 for s in(-1,1):
  f=Fr((s*1523,0,0),(0,s,0),(0,0,1));L=rounded([(-52*s,0),(52*s,0),(52*s,16),(-52*s,16)],[.5,6,5,.5],2)[:-1];L=L if s>0 else L[::-1];L=np.vstack([L,L[:1]])
  with part(f'cap{s}'):plate('c','cap',L,12.,f,1.2,tol=.6)
 for s in(-1,1):
  H=[(-52,1572),(-49.5,1572),(-49.5,1631.5),(-26,1631.5),(-26,1634),(-52,1634)];H=np.array(H+H[:1],float)
  with part(f'hang{s}',2):plate('h','galv',H,28.,Fr((s*1383-14,0,0),(0,1,0),(0,0,1)),0,tol=.5)
 with part('eraser'):
  f=Fr((-560,24,5),(cos(.05),sin(.05),0),(-sin(.05),cos(.05),0));plate('felt','felt',ring(124,34,3,1),13.,f,0,tol=1.);plate('grip','grip',ring(127,37,5,2),14.,Fr(f(0,0,13),f.x,f.y),4.,tol=1.)
 for i,(x,y,t) in enumerate(((-250,18,.06),(-108,30,-.03),(690,22,.02))):
  a=(cos(t),sin(t),0);b=(-sin(t),cos(t),0)
  with part(f'mark{i}',2):turn('m','pen',[(0,0),(5.2,0),(6.4,1.5),(7.6,40),(6.6,41),(6.6,117),(5.2,119),(0,119)],Fr((x,y,12.6),b,(0,0,1)),12,tol=.8)
