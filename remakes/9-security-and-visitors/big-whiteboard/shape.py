"""Three metre whiteboard with marker tray. Millimetres, readable side towards +y as in the game.
Outer size, frame width, tray and board level are the old model's. New: mitred rounded frame, board set 5 back in it, thin aluminum tray after a sold profile, galvanized back with two slotted hangers, eraser and three markers."""
PIECE=4000
XO,ZL,ZH,YB,YF=1535.,2.,1632.,-50.,-4.
def bar(n,p,q,a):
 "One side of the frame from outer corner p to outer corner q (x, z), a points inwards; both ends cut at 45 degrees."
 S=[(36,YB),(36,YF-3.5),(32.5,YF),(3.5,YF),(0,YF-3.5),(0,YB),(36,YB)];p,q,a=A(*p),A(*q),A(*a);d=unit(q-p);P=[]
 for s,y in S:P.append([(*(p+a*s+d*s),y),(*(q+a*s-d*s),y)])
 P=np.array(P)[...,[0,2,1]];sheet(n,'alu',P,grain='u',tol=.8)
def tray():
 "Thin pressed profile in depth and height, after the section of a sold tray: channel for the board behind, floor with two ribs, lip in front."
 return [(-52,0),(46,0),(49.5,1.3),(51,4.6),(51,12),(49.2,12),(49.2,4.8),(48,2.6),(46,1.9),(41,1.9),(39.1,3),(37.2,1.9),(19.8,1.9),(17.9,3),(16,1.9),(-2.2,1.9),(-2.2,22),(-4,22),(-4,1.9),(-50.2,1.9),(-50.2,46.7),(-52,46.7)]
def shell(n,kind,R,f):
 "Moulded shell from rounded rectangles (width, depth, corner, height), closed by the last one."
 K=5 if lod<1 else 2 if lod<2 else 1;L=[(ring(w,h,r,K),z) for w,h,r,z in R];sheet(n,kind,np.array([f(q[:,0],q[:,1],z) for q,z in L]),tol=.3 if lod<1 else 1.,even=True,least=(len(R) if lod<1 else 2,5));return L
def model():
 with part('frame'):
  bar('low',(-XO,ZL),(XO,ZL),(0,1));bar('top',(XO,ZH),(-XO,ZH),(0,-1));bar('right',(XO,ZL),(XO,ZH),(-1,0));bar('left',(-XO,ZH),(-XO,ZL),(1,0))
 R=np.array([(0,0),(3002,0),(3002,1563),(0,1563)],float)
 with part('board',orient=False):poly('board','board',Fr((1501,-9,36),(-1,0,0),(0,0,1))(R[:,0],R[:,1],0),R)
 with part('back',orient=False):poly('back','galv',Fr((-1501,-22,36),(1,0,0),(0,0,1))(R[:,0],R[:,1],0),R,dens=.45)
 S=tray();S=np.array(S+S[:1],float);I=list(range(len(S))) if lod<2 else [0,2,4,5,7,15,16,17,18,19,20,21,22] # far levels keep every other corner of the same section, so the paint stays in its place
 with part('tray'):
  P=np.array([[(-XO,y,z),(XO,y,z)] for y,z in S]);sheet('tray','alu',P,grain='u',tol=.05,rows=I,cols=(0,1))
  for s in(-1,1):q=S[I[:-1]];poly(f'end{s}','alu',np.column_stack([0*q[:,0]+s*XO,q]),q*A(s,1))
 for s in(-1,1):
  # strip of steel 19 wide and 44.5 high, bent once over the top of the frame, short slot for the wall screw, one screw into the frame
  with part(f'hang{s}',2):
   f=Fr((s*1383,-50.3,0),(-1,0,0),(0,0,1));L=rounded([(-9.52,1631.9),(-9.52,1589.15),(9.52,1589.15),(9.52,1631.9)],[.05,1.5,1.5,.05],4 if lod<1 else 1);a=np.linspace(0,np.pi,7);c=2.8*np.cos(a);d=2.8*np.sin(a);sl=np.array([*zip(c,1620+d),*zip(-c,1615.5-d),(2.8,1620)])
   plate('leg','galv',L,1.6,f,0,holes=(sl,),tol=.2);H=[(-51.9,1631.9),(-50.3,1631.9),(-50.3,1632.3),(-34,1632.3),(-34,1633.9),(-50.5,1633.9),(-51.5,1633.4),(-51.9,1632.7)];H=np.array(H+H[:1],float)
   plate('h','galv',H,19.04,Fr((s*1383-9.52,0,0),(0,1,0),(0,0,1)),0,tol=.2)
  if lod<3:screw(f'scr{s}',Fr((s*1383,-40.5,1633.9),(1,0,0),(0,1,0)),4.05,2.3)
 f=Fr((-560,23.5,3),(cos(.02),sin(.02),0),(-sin(.02),cos(.02),0))
 with part('felt'):plate('felt','felt',ring(127,44.5,7,4),5.6,f,0,tol=.6)
 with part('grip'):
  B=[(0,6.,5.5),(0,6.,23.4),(.6,5.6,24.83),(2.,4.6,25.4),(3.,3.4,25.23),(3.9,2.,24.75),(4.5,1.2,24.1)] if lod<1 else [(0,6.,5.5),(1.2,5.6,25.)];L=shell('side','grip',[(125.4-2*o,42.8-2*o,r,z) for o,r,z in B],f);q,z=L[-1];k=thin(q[:,None],TOL[lod]*(.3 if lod<1 else 1.));k=k if len(k)>3 else np.arange(0,len(q),max(1,len(q)//4))
  poly('pad','grip',f(q[k[:-1],0],q[k[:-1],1],z),q[k[:-1]])
 for i,(x,y,t) in enumerate(((-250,28.5,.012),(-108,7.4,-.004),(690,28.5,-.01))):
  a=(cos(t),sin(t),0);b=(-sin(t),cos(t),0)
  f=Fr((x,y,10.5),b,(0,0,1))
  with part(f'marker{i}',2):turn('m','pen',[(8.1,42.6),(8.1,124),(8.3,124.3),(8.3,128.6),(7.2,130),(0,130)],f,12,tol=.6)
  with part(f'cap{i}',2): # finger grooves at the narrow end, running out toward the mouth
   g=np.linspace(0,2*np.pi,17);st=np.where(np.arange(17)%2,.9,1.);P=np.array([f(r*q*np.cos(g),r*q*np.sin(g),z) for r,q,z in((5.,1.,0.),(7.1,st,1.9),(8.4,1.,29.),(8.5,1.,42.),(8.1,1.,42.6))]);k=(1,2,4)[min(lod,2)]
   r,c=sheet('g','pen',P,grain='u',tol=.1,rows=(range(5),(0,1,3,4),(1,3))[min(lod,2)],cols=range(0,17,k),even=True);o=P[(0,0,1)[min(lod,2)]][:-1:k];poly('o','pen',o,np.stack([5*np.cos(g[:-1:k]),5*np.sin(g[:-1:k])],1))
