"""Ward scrub station (SR2 object 78 of sr2_intsrmisprison02, 1794 x 626 x 1510). Millimetres, floor at z 0, wall at y 313, front toward -y.
Two-place stainless scrub trough after the STERIS Amsco Flexmatic, wall faucets after T&S; panels, trough slope, blue rails, brown doors, plates, dispenser and latches stand where the game has them."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
BD='Body';TR='Trough';FI='Fittings';LA='Lamp';M0=FI;PIECE=1800.;ST='steel';CH='chrome'
nn=lambda *v:v[min(lod,len(v)-1)]
def flat(name,kind,fr,L,z=0,mat=FI,dens=1.,holes=()):q=np.asarray(L,float);poly(name,kind,fr(q[:,0],q[:,1],z),q,[(fr(np.asarray(h)[:,0],np.asarray(h)[:,1],z),np.asarray(h)) for h in holes],mat=mat,dens=dens)
wall=lambda x,z,y=285.:Fr((x,y,z),(1,0,0),(0,0,1)) # looks to the room
def prof(p,rad,n):
 "Open profile (y, z) with rounded bends."
 out=[np.array(p[0],float)]
 for i in range(1,len(p)-1):
  a,c,b=(np.array(q,float) for q in p[i-1:i+2]);r=rad[i-1]
  if n<1 or r<=0:out.append(c);continue
  u,v=unit(a-c),unit(b-c);h=np.arccos(np.clip(u@v,-1,1))/2;d=r/np.tan(h);m=c+unit(u+v)*r/sin(h);s,e=c+u*d-m,c+v*d-m;w=np.arccos(np.clip(s@e/r**2,-1,1));out+=[m+(s*sin((1-t)*w)+e*sin(t*w))/sin(w) for t in np.linspace(0,1,n+1)]
 return np.array(out+[np.array(p[-1],float)])
def extrude(name,kind,p,x0,x1,mat,tol=.3,dens=1.):sheet(name,kind,np.array([[(x,y,z) for x in(x0,x1)] for y,z in p]),mat,tol,least=(2,2),dens=dens)
def sides():
 for s,n in((-1,'L'),(1,'R')):
  L=np.array([(-313,0),(313,0),(313,1012),(-313,1012)],float);T=27.;f=Fr((s*870,0,0),(0,s,0),(0,0,1)) # c runs outward
  l=L*[s,1];l=l if s>0 else l[::-1];b=2.4;cor=rounded(l,[3.]*4,nn(2,1)) if lod<2 else square(l)
  with part(f'side{n}',orient=False):
   rows=[(cor,0.),(cor,T-b),(inset(cor,.7),T-.7),(inset(cor,b),T)] if lod<1 else [(cor,0.),(cor,T-b),(inset(cor,b),T)] if lod<2 else [(cor,0.),(cor,T)]
   c=loops('edge',ST,rows,f,BD,corners=False,least=(2,5));q=rows[-1][0][c[:-1]];flat('outer',ST,f,q,T,BD)
   g=Fr((s*870,0,0),(0,-s,0),(0,0,1));q=(cor[c[:-1]]*[-1,1])[::-1];q=q[q[:,1]>-1];flat('inner',ST,g,q,0,BD)
  for k,(y,z) in enumerate(((-268,90),(-268,470),(255,90),(255,470),(255,930))):screw(f'side_screw{n}{k}',f.at(s*y,z,T,37*k+20*s),4.6,2.4,'zinc')
def back():
 with part('back',orient=False):
  g=wall(0,0);Lo=np.array([(-870,540),(870,540),(870,1012),(897,1012),(897,1424),(-897,1424),(-897,1012),(-870,1012)],float)
  for i,(a,b) in enumerate(((-897,0),(0,897))): # two sheets, butted in the middle
   o=np.array([(-870,540),(-.25,540),(-.25,1424),(-897,1424),(-897,1012),(-870,1012)],float) if i<1 else np.array([(.25,540),(870,540),(870,1012),(897,1012),(897,1424),(.25,1424)],float);flat(f'face{i}',ST,g,o,0,BD)
  for s in(-1,1):f=Fr((s*897,299,0),(0,s,0),(0,0,1));flat(f'end{s}',ST,f,np.array([(-14,1012),(14,1012),(14,1424),(-14,1424)],float),0,BD)
 with part('top_band'):
  R=2.5;p=[(283.5,1423),(296.5,1510),(313,1510),(313,1423)];q=rounded(np.array(p)[::-1],[.5,.5,R,R],nn(3,1)) if lod<2 else square(p[::-1])
  along('b','blue',q[:,::1],[(-898,0,0),(898,0,0)],(0,1,0),mat=TR,tol=.3,least=(2,4))
def trough():
 lipz=560.;p=prof([(-276.5,876),(-136,535),(284.2,535),(284.2,lipz)],[24,14],nn(5,2,1,0))
 i=int(np.argmin(np.abs(p[:,1]-535)+1e3*(p[:,1]>535.01)));j=len(p)-1-int(np.argmin((np.abs(p[:,1]-535)+1e3*(p[:,1]>535.01))[::-1])) # flat floor between the two coves
 with part('trough',face=(0,-.2,1)):
  extrude('front',ST,p[:i+1],-870,870,TR);extrude('rear',ST,p[j:],-870,870,TR,.1)
  y0,y1=p[i][0],p[j][0]
  for k,(a,b,xd) in enumerate(((-870,0,-437),(0,870,437))):
   H=[circle(29.5,xd,69,nn(24,12))[:-1][::-1]] if lod<2 else [];flat(f'floor{k}',ST,Fr((0,0,535),(1,0,0),(0,1,0)),[(a,y0),(b,y0),(b,y1),(a,y1)],0,TR,holes=H)
 with part('skirt',orient=False): # outer front: slopes back under the rail, folded lower edge
  q=[(-295,877),(-154.5,535),(-154.5,530)] if lod>1 else [(-295,877),(-158,543.5),(-158,533),(-150,533)];sheet('s',ST,np.array([[(x,y,z) for x in(870,-870)] for y,z in prof(q,[5,2],nn(3,1,0,0))]),TR,.3,least=(2,2))
 with part('rail',orient=True):S=rr(37.5,47.,6.,nn(4,2,0,0)) if lod<2 else box(37.5,47);along('r','blue',S,[(-871,-294.5,896.5),(871,-294.5,896.5)],(0,1,0),mat=TR,tol=.4,least=(2,5),caps=False)
 with part('frame',face=(0,-1,0)):
  g=Fr((0,-150,0),(1,0,0),(0,0,1))
  for k,(a,b,c,d) in enumerate(((-870,870,512,534),(-870,870,0,22),(-24,24,22,512),(-870,-852,22,512),(850,870,22,512))):flat(f'f{k}',ST,g,[(a,c),(b,c),(b,d),(a,d)],0,TR)
 with part('bead',2,face=(0,-.7,.7)):sheet('b','sealant',np.array([[(x,y,z) for x in(-869,869)] for y,z in((281.4,560.2),(282.6,562.6),(284.6,566.))]),TR,.3,least=(2,2))
def drains():
 for i,x in enumerate((-437.,437.)):
  f=Fr((x,69,535),(1,0,0),(0,1,0))
  with part(f'drain{i}',3,orient=False):turn('d','drain',[(r_,(z_ if lod<2 else max(z_,-.3)+(0 if r_>30.4 else .9))) for r_,z_ in((30.5,-.3),(30.3,.9),(28.6,1.3),(26.4,.6),(25.4,-1.6),(16,-4.2),(4.6,-5.),(4.2,-3.9),(0,-3.4))],f,32,tol=.5,dens=1.4)
def tube(name,kind,pts,r,n,up=(1,0,0)):t=np.linspace(0,2*pi,n+1);along(name,kind,np.stack([r*np.cos(t),r*np.sin(t)],1),pts,up,caps=True,tol=.5,least=(4,5))
def bez(P,n):
 "Smooth line through the given points."
 P=np.array(P,float);out=[]
 for i in range(len(P)-1):
  a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
  for t in np.linspace(0,1,n+1)[:-1]:out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
 return np.array(out+[P[-1]])
def faucets():
 for i,x in enumerate((-437.5,437.5)):
  g=wall(x,1167.5).at(0,0,0) # c toward the user
  with part(f'flange{i}',3):turn('f',CH,[(26.5,-.3),(26.5,2.),(25.6,3.6),(22.,7.5),(17.6,10.6),(16.8,13.),(16.8,16.5),(15.4,17.6),(12.5,17.6)],g,32,tol=.6)
  with part(f'body{i}',3):turn('b',CH,[(12.,14),(12.,26),(13.6,28.5),(14.,34),(14.,48),(13.4,51),(11.4,53.5),(11.4,57),(12.4,58),(12.4,63),(11.4,64.2),(8.4,66),(7.6,72),(0,72)],g,24,tol=.7,start=pi/24)
  r=Fr(tuple(g(0,0,41)),(1,0,0),(0,1,0))
  with part(f'riser{i}',2,orient=True):turn('r',CH,[(10.6,8.),(10.6,17.),(12.2,18.),(12.2,29.),(11.,30.6),(8.6,31.4)],r,16,tol=.7)
  y=244.;P=[(x,y,1196 if lod<3 else 1172),(x,y,1226),(x,236,1252),(x,205,1286),(x,168,1314),(x,140,1323),(x,112,1316),(x,95,1296),(x,87,1272)];Q=bez(P,nn(3,1,1,1));Q=Q if lod<2 else np.array([P[k] for k in((0,2,4,5,6,8) if lod<3 else (0,2,5,8))],float)
  with part(f'spout{i}'):tube('t',CH,Q,8.,nn(12,8,5,4))
  e=unit(np.array(P[-1],float)-np.array(P[-2],float))
  if lod<3:
   with part(f'aerator{i}',2):turn('a',CH,[(8.2,-3),(10.8,-2.),(11.,0),(11.,12.),(10.2,13.),(8.8,13.),(8.4,11.4),(0,11.4)],Fr(P[-1],(1,0,0),np.cross(e,(1,0,0))),16,tol=.6)
  h=g.at(0,0,70,20 if i else 0)
  with part(f'handle{i}',2):turn('h',CH,[(8.4,-3),(9.2,0),(9.2,9.),(8.6,10.6),(7.6,11.)],h,16,tol=.6)
  if lod<3:
   with part(f'index{i}',2):turn('i','index',[(7.6,10.4),(7.6,11.8),(6.4,12.8),(0,13.2)],h,16,tol=.6,dens=1.6)
  for k in range(4):
   a=k*pi/2;d=h.x*cos(a)+h.y*sin(a)
   if lod>1:
    with part(f'arm{i}{k}',3):along('a',CH,box(8,8),[h.o+h.z*4+d*(6 if lod<3 else 4.1),h.o+h.z*4+d*22.9],h.z,tol=.6)
    continue
   with part(f'arm{i}{k}',1):turn('a',CH,[(4.6,7),(3.6,12),(3.6,14.8),(4.8,17.2),(5.,19.6),(3.8,22),(0,22.9)],Fr(tuple(h.o+h.z*4),h.z,np.cross(d,h.z)),12,tol=.6)
def plates():
 for i,(a,b) in enumerate(((-356,-163),(549,742))):
  g=wall((a+b)/2,1333.5);w,h=b-a,119;W=(30.,-6.)
  with part(f'plate{i}',orient=lod>1):
   if lod<2:
    B_=rr(47,26,1.4,nn(2,1))+W;rows=[(rr(w,h,2.4,nn(2,1)),-.2),(rr(w,h,2.4,nn(2,1)),4.4),(rr(w-4,h-4,1.4,nn(2,1)),6.)];c=loops('e','olive',rows,g,FI,corners=False,tol=.3);flat('f','olive',g,rows[-1][0][c[:-1]],6.,FI,holes=[B_[:-1][::-1]]);loops('w','dark',[(B_,6.),(B_,1.6)],g,FI,corners=False,tol=.1)
   else:c=loops('e','olive',[(box(w,h),0),(box(w,h),6)],g,FI,corners=False);flat('f','olive',g,box(w,h)[:-1],6.,FI)
  with part(f'window{i}',3,face=(0,-1,0)):flat('window_top','redglass',g,(rr(47,26,1.4,2) if lod<1 else box(46,25))[:-1]+W,4.2 if lod<2 else 6.3,LA)
  if lod<3:
   for k,(x,z) in enumerate(((-88,-51),(88,-51),(88,51),(-88,51))):screw(f'plate_screw{i}{k}',g.at(x,z,5.9,31*k+50*i),3.8,1.6,'zinc')
 with part('notice',3,face=(0,-1,0)):flat('n_top','notice',wall(-262,1190,284.86).at(turn=.8),rr(148,96,2,1)[:-1],0,FI,.8)
def dispenser():
 g=wall(-2,1318);n=nn(3,2,1,0);h=152;L=lambda d,w=92.:(lambda q:rounded(q,[.5,.5,14,10,10,14],n) if n else square(q))([(-w/2+d,0),(w/2-d,0),(w/2-d,32-d),(w/2-15,48-d),(-w/2+15,48-d),(-w/2+d,32-d)])
 u=Fr((-2,285,1318-h/2),(-1,0,0),(0,-1,0)) # section seen from above, c up
 with part('dispenser',orient=lod>0):
  rows=[(L(1.6),0.),(L(0),2.),(L(0),h-14),(L(2.),h-6.6),(L(5.4),h-2.),(L(7.6),h)] if lod<1 else [(L(0),0.),(L(0),h-12),(L(7),h)] if lod<2 else [(L(0),0),(L(0),h)]
  if lod<2:c=loops('b','white',rows,u,FI,tol=.6,corners=False,least=(3,7),dens=1.4)
  else:c=loops('b','white',rows,u,FI,tol=.6,corners=False,least=(2,5),dens=1.4)
  q=rows[-1][0][c[:-1]];flat('top','white',u,q,h,FI);q=(rows[0][0][c[:-1]]*[1,1])[::-1];flat('low','white',Fr((-2,285,1318-h/2),(1,0,0),(0,-1,0)),q*[-1,1],0,FI)
 f=Fr((-2,285-48.2,1318),(1,0,0),(0,0,1))
 if lod>2: # flat pictures of the sight slot and the button
  with part('slot',3,face=(0,-1,0)):flat('g','soap',f,(box(9,62)+[-10,14])[:-1],1.,FI,1.6)
  with part('push',3,face=(0,-1,0)):flat('t','white',f,(box(29,25)+[0,-46])[:-1],1.,FI,1.4)
 if lod<3:
  with part('slot',2,orient=False): # sight slot over the soap bag
   s=rr(9,62,4.4,nn(3,1))+[-10,14];o=rr(14,67,6.6,nn(3,1))+[-10,14];loops('r','white',[(o,-.4),(o,1.),(inset(o,.8),1.6),(s,1.6),(s,.3)] if lod<1 else [(o,-.4),(o,1.5),(s,1.5)],f,FI,tol=.1,corners=False);flat('g','soap',f,s[:-1],.3 if lod<1 else 1.5,FI,1.6)
  with part('push',2,orient=False):
   s=rr(34,30,5,nn(3,1))+[0,-46];rows=[(s,-3),(s,3.),(inset(s,.9),4.6),(inset(s,3.),5.4)] if lod<1 else [(s,-1),(s,5)];c=loops('p','white',rows,f,FI,tol=.2,corners=False,dens=1.4);flat('t','white',f,rows[-1][0][c[:-1]],rows[-1][1],FI,1.4)
 if lod<3:
  with part('nozzle',2):turn('n','soap2',[(4.4,.4),(4.4,-6.),(3.6,-8.),(2.4,-8.4),(2.2,-5),(0,-5)],Fr((-2,285-30,1318-h/2),(1,0,0),(0,1,0)),12,tol=.8)
def doors():
 for i,(a,b,lx) in enumerate(((-862,-15,-438.5),(12,859,436.5))):
  g=Fr(((a+b)/2,-161,267.5),(1,0,0),(0,0,1))
  with part(f'door{i}'):
   slab('d','wood',b-a,511,1.2,.8,10.6,g,TR)
  if i:
   with part('service',3,face=(0,-1,0)):flat('service_top','service',g.at(330,196,turn=-1.1),rr(74,50,2,1)[:-1],nn(.14,.14,.5,1.),FI,.9)
  k=Fr((lx,-161,457.5),(1,0,0),(0,0,1)).at(turn=(2.,0)[i])
  with part(f'latch{i}',3):plate('l','black',rr(27,107,4,nn(3,1,0)) if lod<2 else box(27,107),6.,k,1. if lod<2 else 0)
  if lod<3:
   with part(f'knob{i}',2):turn('k','black',[(9.4,5.6),(9.4,7.6),(7.8,8.8),(7.8,16.),(7.,17.),(0,17.4)],k.at(0,36.5),16,tol=.6)
  if lod<3:
   with part(f'thumb{i}',2):plate('t','black',rr(22,5.6,2.4,2),5.4,k.at(0,36.5,17.,(64,90)[i]),.8)
   with part(f'tongue{i}',2):plate('t','zinc',rr(14,22,2,2),2.4,k.at(0,61,-.2),.4)
   for j,z in enumerate((-44,12)):screw(f'latch_screw{i}{j}',k.at(0,z,5.9,40*j+33*i),4.,2.2,'blackzinc')
def model():sides();back();trough();drains();faucets();plates();dispenser();doors()
