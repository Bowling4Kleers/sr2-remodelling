"""IV stand of the prison ward. Millimetres, origin on the floor under the pole. x runs along the hooks and the upper base strip, z up.
Outline measured on SR2's IVrackLB01 (463 strips, 481 hook span, collar at 1229, height 2071); parts follow the photographed Clinton four-leg stand."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
LEAN=Fr((0,0,0),(1,0,-.0026),(0,1,0));TOP=2061.;BLUE='blue'
def strip(name,down,tilt=0):
 "Flat bar with two steps up to the feet; the lower one dips under the other in the middle."
 L=231.5;w=54.;half=[(0,19.5-down)]
 if down:half=[(0,14.5),(31,14.5),(35,15.),(43,19.),(47,19.5)]
 half+=[(135,19.5),(138,20.),(148,29.),(151,29.5),(L-27,29.5)]+[(L-27+27*sin(a),29.5) for a in np.linspace(0,pi/2,7)[1:]]
 half=half[:-6] # the half-round ends are plates of their own, so their paint is not pulled together
 h=np.array(half,float);P=np.vstack([h[:0:-1]*[-1,1],h]);X,Y=(A(1,0,0),A(0,1,0)) if not down else (A(0,1,0),A(-1,0,0))
 with part(name): # one closed piece: strap plus, near by, its two half-round ends with a flat texture place of their own
  along('s','white',ring(w,5,1.1,1),P[:,:1]*X+P[:,1:]*A(0,0,1),Y,tol=.8 if lod<2 else 1.,least=(5,5),dens=1.25,caps=False)
  if 1:
   t=np.linspace(-pi/2,pi/2,13);C_=range(0,13,(1,2,3,6)[lod])
   for i,s_ in enumerate((1,-1)):
    f=Fr(X*s_*(L-27)+A(0,0,27.),X*s_,np.cross(A(0,0,1),X*s_));sheet(f'e{i}','white',np.array([f(r*np.cos(t),r*np.sin(t),z) for r,z in((25.9,0),(27,1.1),(27,3.9),(25.9,5))]),M0,.01,'u',1.25,(2,2),even=True,rows=range(4) if lod<2 else (0,3),cols=C_)
    q=np.stack([25.9*np.cos(t),25.9*np.sin(t)],1)[list(C_)]
    for m,z in(('l',0.),('t',5.)):poly(f'e{i}{m}','white',f(q[:,0],q[:,1],z),q,dens=1.25)
def foot(i,x,y):
 f=W.at(x,y,0,40*i)
 if i!=3:
  with part(f'glide{i}',3):turn('g','rubber',[(0,0),(12.6,0),(13.9,1.4),(14,6),(12.4,12.6),(10.6,14),(8,14)],f,24,tol=1.1,dens=1.1)
 with part(f'stem{i}',3):turn('s','zinc',([(0,2.2),(5.4,2.2),(6.2,3),(6.2,9.4)] if i==3 else [(8.4,13.6)])+[(8.4,13.6 if i!=3 else 9.4),(8.4,16.4),(5,17),(5,25.2),(9,25.6),(9,27.2)],f,16,tol=1.)
 bolt(f'nut{i}',f.at(0,0,32),13,6.2,True,'zinc')
 with part(f'nut_dome{i}',1):turn('d','zinc',[(5.7,7.4)]+[(5.4*cos(a),7.9+5.*sin(a)) for a in np.linspace(0,pi/2,6)],f.at(0,0,32),24,tol=.4)
def base():
 strip('strip_lower',5.);strip('strip_upper',0)
 for i,(x,y) in enumerate(((190,0),(0,190),(-190,0),(0,-190))):foot(i,x,y)
 with part('washer',1):turn('w','zinc',[(5,10.6),(20.6,10.9),(22.4,11.4),(22.4,12.8),(20,12.1),(5,12.1)],W,28)
 bolt('middle',Fr((0,0,10.8),(1,0,0),(0,-1,0)),17,6.2,False,'zinc')
def pole():
 f=LEAN
 with part('lower'):turn('t',BLUE,[(20,22.),(22.4,22.),(22.4,1262)],f,32,grain='v',tol=.8,least=8)
 with part('foot_weld',1):turn('w',BLUE,[(22.2,28),(23.6,27.4),(26.6,23.6),(27.2,21.8)],f,32,tol=1.)
 with part('sticker',1):label('s','foil',f,22.4,190,34,14,-1.9)
 # twist lock: fluted grip ring below, plain tapered ring above, fine gap between them
 flute=lambda t,r:1-.075*(.5+.5*cos(12*t))**2 if r>30 else 1
 with part('collar_grip',3):turn('g','plastic',[(22.4,1228.6),(28.4,1228.6),(30.6,1230.2),(31.6,1233),(31.6,1255),(30.6,1257.4),(29,1258.2),(26,1258.2)],f,48,shape=flute,tol=.8,least=8,dens=1.5)
 with part('collar_top',3):turn('c','plastic',[(25.6,1257),(25.6,1259),(29.4,1259.2),(29.6,1261),(26.4,1284),(25,1286.6),(22,1287),(14.4,1287),(14.4,1270)],f,32,tol=.8,least=8,dens=1.5)
 for i,a in enumerate((18,-162)):
  with part(f'arrow{i}',0):lead(f,28.1,1272,a)
 with part('upper'):turn('u',BLUE,[(14,1266),(14,1299),(13.2,1300),(13.2,1304),(14,1305),(14,2006)],f,24,grain='v',tol=.8,least=7,dens=1.1)
 with part('head'):turn('h',BLUE,[(14,1994),(16.2,1994),(17,1994.8),(17,2068),(16.2,2070),(14,2071),(0,2071)],f,24,grain='v',tol=.8,least=7,dens=1.3)
 for s in(-1,1):rivet(f'button{s}',Fr(f(0,s*16.2,2008),(s,0,0),(0,0,1)),3.4,3.6,'brass',0)
def label(n,kind,f,r,z,w,h,turn_):
 "Foil bent round the tube, a hair above the paint."
 a=np.linspace(-w/2/r,w/2/r,9)+turn_;R=r+.12;cur['face']=f(cos(turn_),sin(turn_),0)-f.o;sheet(n,kind,np.array([f(R*np.cos(a),R*np.sin(a),q) for q in(z+h/2,z-h/2)]),M0,.35,'u',1.8)
def lead(f,r,z,deg):
 "Raised turning arrow moulded into the upper ring."
 a=np.radians(np.linspace(-15,15,7)+deg);sl=-.135;p=lambda t,q,e:f((r+sl*(q-z)+e)*np.cos(t),(r+sl*(q-z)+e)*np.sin(t),q);w=2.
 along('bar','plastic',ring(w,1.0,.2,1),[p(t,z,.25) for t in a],(0,0,1),least=(4,4),tol=.5,dens=1.6)
 b=a[-1];L=np.array([(b,z+4.4),(b+.17,z),(b,z-4.4)]);o=np.array([p(t,q,.75) for t,q in L]);i=np.array([p(t,q,-.4) for t,q in L]);poly('tip','plastic',o,np.array([(0,8.8),(5,4.4),(0,0)]),dens=1.6);sheet('tipedge','plastic',np.array([np.vstack([o,o[:1]]),np.vstack([i,i[:1]])]),tol=.01,dens=1.)
def hooks():
 o=LEAN(0,0,TOP)
 def half(s):
  dz=0 if s>0 else -4.;c=A(190,-43.);t=np.radians(np.linspace(90,-(190 if s>0 else 180),37));R=43+11*np.linspace(0,1,37)**2;q=np.stack([c[0]+R*np.cos(t),c[1]+R*np.sin(t)],1);q=np.vstack([[(17,0),(120,0 if s>0 else -.8),(168,0 if s>0 else -1.6)],q+[0,0 if s>0 else -2.]]);q[13:,1]+=dz*.5;return np.stack([o[0]+s*q[:,0],0*q[:,0],o[2]+q[:,1]],1)
 for s in(-1,1):
  P=half(s)
  with part(f'hook{s}'):along('r',BLUE,ring(10.4,10.4,5.1,3),P,(0,1,0),caps=lod>2,tol=.5 if lod<1 else .9 if lod<2 else .7,least=(9 if lod<2 else 6,(8,6,5,4)[lod]),dens=1.4)
  e=unit(P[-1]-P[-2])
  with part(f'tip{s}',2):along('t','rubber',ring(13.6,13.6,6.7,3),[P[-5]*.4+P[-3]*.6,P[-1],P[-1]+e*4,P[-1]+e*6.4,P[-1]+e*7.4],(0,1,0),scale=lambda i,q:np.array(q)*(1,1,.92,.66,.3)[i],tol=.7,least=(3,6 if lod<1 else 5),dens=1.5)
  with part(f'hook_weld{s}',0):turn('w',BLUE,[(5.,3.4),(6.4,2.6),(8.6,.2),(9.8,-2.),(9.8,-5)],Fr(o+A(s*16.8,0,0),(0,s,0),(0,0,1)),16,tol=1.)
def model():
 base();pole();hooks()
