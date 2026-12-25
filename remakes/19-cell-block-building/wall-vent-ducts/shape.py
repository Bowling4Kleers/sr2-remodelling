"""Upright rectangular sheet metal duct on the cell block roof, 781 x 772 mm, with a bolted collar at the foot and one two thirds up, slip joints between the sheets and a bent head whose mouth points sideways.
Millimetres, foot at z 0. Sizes, turn (20 degrees), collar places and the outline of the head are the old model's. New: a smooth bend, folded seams, slip joints, two part collars with bolts, a weather louver in the mouth."""
PIECE=2200
CX,CY=-80.,2.;T0=(.9398,.3417,0.);T1=(-.3417,.9398,0.) # middle of the duct, its own directions
W,H=781.,772.;Z1=6030.;MU=600.;ZB,ZT=6158.,6937. # duct, foot of the head, mouth
F0=Fr((CX,CY,0.),T0,T1);loc=lambda u,v,z:F0(np.asarray(u,float),np.asarray(v,float),np.asarray(z,float))
SLIPS=(1135.,2199.,3263.,5213.);COL=(0.,4326.)
def belt(name,kind,rows,r=3.,tol=1.,n=2,least=2):
 "Frame round the duct: rows are (out from the duct, height)."
 P=np.array([loc(q[:,0],q[:,1],q[:,0]*0+z) for d,z in rows for q in[ring(W+2*d,H+2*d,max(r+d*.2,1.) if r else .001,n)]]);return P,sheet(name,kind,P,grain='u',tol=tol,even=True,least=(least,5))
def duct():
 with part('duct'):
  P,(r,c)=belt('w','duct',[(0,0),(0,Z1)],6.,.6,4);q=ring(W,H,6.,4)[c[:-1]];poly('f','duct',P[0][c[:-1]],q*A(1,-1),dens=.6)
 for i,z in enumerate(SLIPS+(Z1,)):
  with part(f'slip{i}',share='slip'):belt('s','trim',[(-2,z-24),(4,z-21),(4,z+21),(-2,z+24)] if lod<2 else [(-2,z-24),(4,z),(-2,z+24)],5.,.6)
 for i,z in enumerate(COL):
  for j in range(2):
   a,b=(z,z+34) if j<1 else (z+36,z+70)
   with part(f'collar{i}{j}',share='collar'):belt('c','bar',[(-3,a),(58,a),(60,a+2),(60,b-2),(58,b),(-3,b)],0,.5,2,4)
  for s in range(4):
   for m in range(4):
    t=(-.36,-.12,.12,.36)[m];u,v=[(t*W,-H/2-32),(W/2+32,t*H),(-t*W,H/2+32),(-W/2-32,-t*H)][s];o=loc(u,v,z+69.5);k=((1,0),(0,1),(-1,0),(0,-1))[s];x=A(*T0)*k[0]+A(*T1)*k[1]
    f=Fr(tuple(o),tuple(x),tuple(np.cross((0,0,1),x)));q=np.linspace(0,2*pi,5)+pi/4;R=15*2**.5;q=np.stack([R*np.cos(q),R*np.sin(q)],1)
    with part(f'bolt{i}{s}{m}_sq',3,share='bolt',face=f.z if lod>1 else None):
     if lod>1:poly('n_top','bolt',f(q[:-1,0],q[:-1,1],q[:-1,0]*0+12),q[:-1])
     else:
      plate('n','bolt',q,20.,f,0)
      if lod<1:plate('w','bolt',circle(23.,n=20),4.,f,0,tol=.1)
def bend():
 "Outline of the head in its own plane (u, z), from the back foot over the top to the mouth, and the short throat below it."
 t=np.linspace(0,pi/2,14);o=[(-W/2,Z1)]+[(371-761.5*cos(a),6032+903*sin(a)) for a in t]+[(MU,ZT)];t=np.linspace(0,pi/2,8);i=[(MU,ZB)]+[(W/2+48-48*sin(a),ZB-48+48*cos(a)) for a in t]+[(W/2,Z1)];return A(*o),A(*i)
def head():
 o,i=bend()
 with part('head'):
  _,c=sheet('o','head',np.array([loc(o[:,0],o[:,0]*0+v,o[:,1]) for v in(-H/2,H/2)]),grain='u',tol=.6,even=True)
  _,d=sheet('i','head',np.array([loc(i[:,0],i[:,0]*0+v,i[:,1]) for v in(-H/2,H/2)]),grain='u',tol=.6,even=True)
  L=np.concatenate([o[c],i[d]])
  for k,v in(('a',-H/2),('b',H/2)):poly('cheek'+k,'head',loc(L[:,0],L[:,0]*0+v,L[:,1]),L*A(1 if v<0 else -1,1))
 for k,v in enumerate((-H/2,H/2)): # folded lock seam along the outer edge
  s=1 if v>0 else -1
  with part(f'seam{k}'):along('s','trim',[(-5,-2),(7,-2),(7,9),(-5,9)][::1],loc(o[:,0],o[:,0]*0+v-s*3,o[:,1]),np.array([A(*T1)*s]*len(o)),tol=.6,least=(2,5))
def louver():
 fr=Fr(tuple(loc(MU,0.,(ZB+ZT)/2)),T1,(0,0,1));w,h=H+18,ZT-ZB+12;b,t,n=42.,23.,9
 with part('louver',face=fr.z):
  rows=[(0,-14),(0,t-4),(4,t),(b-3,t),(b,t-3),(b,-60)];P=np.array([fr(q[:,0],q[:,1],z) for i,z in rows for q in[ring(w-2*i,h-2*i,.001)]]);r,c=sheet('g','trim',P,grain='u',tol=.6,even=True);q=ring(w-2*b,h-2*b,.001)[c[:-1]];poly('f','dark',P[-1][c[:-1]],q)
 p=(h-2*b)/n;x=(w-2*b)/2+.4
 for i in range(n):
  o=-h/2+b+p*(i+.5);S=[(-.60*p,13.),(-.52*p,17.),(.62*p,-42.),(.58*p,-46.)] if lod<2 else [(-.56*p,16.),(.62*p,-42.),(.52*p,-46.)]
  with part(f'blade{i}',share='blade'):along('b','trim',S,np.array([fr(-x,o,0),fr(x,o,0)]),fr.y,caps=False,least=(2,len(S)+1),tol=.01)
def model():
 duct();head();louver()
