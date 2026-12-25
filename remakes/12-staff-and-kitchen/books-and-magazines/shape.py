"""The red law book, lying flat. Millimetres, floor at z 0. T is the book's own frame: x from the open side to the spine, y from foot to head; it lies turned by 62 degrees like the old model. Outer size, boards, overhang and place are the old model's (56 triangles there); new are the round spine with its two joint grooves, hollow page front, headbands, and soft board corners."""
PIECE=720
T=W.at(0,0,0,62);X0,XB,YH,ZT,BT=-156.,138.,187.,68.,4.2;ZM=ZT/2
def board(name,z0,down):
 "4 mm cover board; the outer face is the sharp one, the inner face shows only as a narrow border."
 L=ring(XB-X0,2*YH,2.6,4 if lod<1 else 1) if lod<2 else ring(XB-X0,2*YH,.001,1);m=(X0+XB)/2
 with part(name):plate('b','cloth',L,BT,T.at(m,0,z0) if not down else Fr(T(m,0,z0+BT),T.x,-T.y),1.,under='inner')
def arc(x,xm,h,n):
 "Points of a round back: x at height +h, xm in the middle, x at -h."
 s=xm-x;r=(h*h+s*s)/(2*s);w=np.arcsin(h/r);return [(xm-r+r*cos(t),r*sin(t)) for t in np.linspace(w,-w,n)]
def back():
 "Cloth over the round back, with a groove beside each board."
 half=[(135.,31.9),(138.5,31.6),(141.,30.6),(143.,30.9),(145.,32.2)];o=half+arc(146.6,156.,32.6,13)+[(x,-z) for x,z in half[::-1]];h2=[(135.,29.7),(138.5,29.4),(141.5,28.5),(143.6,28.9)];i=h2+arc(145.2,153.8,30.2,13)+[(x,-z) for x,z in h2[::-1]];L=np.array(o+i[::-1]+o[:1])
 with part('back'):plate('s','cloth',L,2*YH-.8,Fr(T(0,YH-.4,ZM),T.x,(0,0,1)),.6,tol=(1.,.8,.8,.6)[lod])
def pages():
 "Page block: hollow at the front, round at the back; its long faces lie hidden under the boards."
 y=180.;fr=[(-146.+4.*(1-(z/30.1)**2),z) for z in np.linspace(30.1,-30.1,9)][::-1];bk=[(137.,30.1),(140.,28.8),(144.5,28.8)]+arc(145.4,153.6,29.6,9)[1:-1]+[(144.5,-28.8),(140.,-28.8),(137.,-30.1)]
 with part('pages'):
  g=lambda P:np.array([[T(x,s*y,ZM+z) for s in(-1,1)] for x,z in P]);r,_=sheet('fore','pages',g(fr),tol=(1.,1.,.6,.5)[lod],grain='u',even=True,cols=(0,1));h=[fr[-1]]+bk+[fr[0]];q,_=sheet('hid','pages',g(h),tol=(1.,1.,.8,.6)[lod],dens=.42,grain='u',even=True,cols=(0,1));E=np.array([fr[k] for k in r]+[h[k] for k in q[1:-1]])
  for s,n_ in((-1,'foot'),(1,'head')):poly('e_'+n_,'pages',np.array([T(x,s*y,ZM+z) for x,z in E]),E)
def bands():
 "Striped silk headband between the pages and the cloth."
 for s,n_ in((-1,'0'),(1,'1')):
  P=np.array([T(x,s*180.6,ZM+z) for x,z in arc(145.6,152.6,26.5,9)])
  with part('band'+n_,2):along('b','band',np.array([(1.5*cos(t),1.5*sin(t)) for t in np.linspace(0,2*pi,(7,5,5,5)[lod])]),P,T.y,tol=(1.,.8,.5,.5)[lod],least=(3,5),dens=1.5)
def model():board('cover0',0.,True);board('cover1',ZT-BT,False);back();pages();bands()
