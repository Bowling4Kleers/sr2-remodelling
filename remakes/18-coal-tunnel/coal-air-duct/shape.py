"""Square air duct of the coal room, 700 x 700 mm and 13 m long: nine sheet metal lengths with bolted flanges, a collar with a drip cap at the wall, two curved outlets with louvers that blow to opposite sides, hung from the ceiling by four wire ropes with cast caps.
Millimetres; the duct runs along x, bottom of the outlets at z 0, ceiling at 3666. Sizes, places, the slight skew and the lean of the ropes are the old model's. New: round bends, real louver blades, flange bolts, round caps, clips and sleeves on the ropes."""
PIECE=1500
Z0=1190.;HW=350.;FL=(-6531.,-5124.,-3719.,-2336.,-977.,428.,1835.,3242.,4647.);XE=6632.
yc=lambda x:10.5-(np.asarray(x,float)+6524.)*.01083
def at(x,a,b):x,a,b=np.broadcast_arrays(np.asarray(x,float),a,b);return np.stack([x,yc(x)+a,Z0+b],-1)
def belt(name,kind,rows,r=3.,tol=1.,n=2,least=2):
 "Frame round the duct: rows are (out from the duct, x)."
 P=np.array([at(x,q[:,0],q[:,1]) for d,x in rows for q in[ring(2*(HW+d),2*(HW+d),max(r+d*.2,1.) if r else .001,n)]]);return P,sheet(name,kind,P,grain='u',tol=tol,even=True,least=(least,5))
def box(name,kind,x0,x1,y,z0,z1,w,bev=2.):
 f=Fr((x0,y,(z0+z1)/2),(0,1,0),(0,0,1));h=(z1-z0)/2;plate(name,kind,square([(-w/2,-h),(w/2,-h),(w/2,h),(-w/2,h)]),x1-x0,f,bev,tol=.5)
def duct():
 kindof={2:'segc',7:'segd',8:'sege'}
 for i,x in enumerate(FL):
  x1=FL[i+1] if i<8 else XE;s=kindof.get(i,('sega','segb')[i%2])
  with part(f'{s}{i}',share=s):
   g=-2.*(i%2);belt('w','duct',[(g,x),(g,x1)],5.,.6,4) # every second length slips into the next
   if i==8:P,(r,c)=belt('in','duct',[(0,x1),(-3,x1),(-3,x1-320)],5.,.6,4);poly('f','dark',P[-1][c[:-1]],ring(2*HW-6,2*HW-6,4.4,4)[c[:-1]]) # open like the old one
  with part(f'flange{i}',share='flange'):
   belt('f','trim',[(-6,x-12.5),(24,x-12.5),(24,x+12.5),(-6,x+12.5)] if lod<3 else [(-6,x-12.5),(24,x),(-6,x+12.5)],0,.3,2,4)
   if lod<2:
    for k,(a,b) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
     o=at(x-21,a*(HW+11.5),b*(HW+11.5));plate(f'n{k}','bolt',square([(-8,-8),(8,-8),(8,8),(-8,8)]),42.,Fr(tuple(o),(0,1,0),(0,0,1)),0)
 with part('collar'):box('b','hood',-6632.,-6542.,6.,734.,1581.,847.)
 with part('drip'):box('b','hood',-6634.,-6522.,5.5,1579.,1641.,940.)
def outlet(k,x,y,s):
 "Quarter bend down from the duct and out to the side; s 1 blows to -y. Local: u toward the mouth, v across, w down."
 g=Fr((x,y,840.),(0,-s,0),(-s,0,0));t=np.linspace(0,pi/2,22);R=792.;o=A(*([(-R,-4.)]+[(-R*cos(a),R*sin(a)) for a in t]+[(4.,R)]));t=np.linspace(pi/2,0,9);i=A(*([(4.,100.)]+[(-100*cos(a),100*sin(a)) for a in t]+[(-100.,-4.)]))
 with part(f'bend{k}'):
  c=[sheet(n,'bend',np.array([g(q[:,0],q[:,0]*0+v,q[:,1]) for v in(-HW,HW)]),grain='u',tol=.6,even=True)[1] for n,q in(('o',o),('i',i))];L=np.concatenate([o[c[0]],i[c[1]]])
  for n,v in(('a',-HW),('b',HW)):poly('cheek'+n,'bend',g(L[:,0],L[:,0]*0+v,L[:,1]),L*A(1 if v<0 else -1,1))
  for m,v in enumerate((-HW,HW)) if lod<3 else ():
   q=1 if v>0 else -1;along(f's{m}','trim',[(-5,-2),(7,-2),(7,9),(-5,9)],g(o[1:-1,0],o[1:-1,0]*0+v-q*3,o[1:-1,1]),np.array([g.y*q]*(len(o)-2)),tol=.6,least=(2,5))
 fr=Fr(tuple(g(0.,0.,450.)),tuple(g.y),(0,0,1));fr=fr if fr.z@g.x>0 else Fr(tuple(g(0.,0.,450.)),tuple(-g.y),(0,0,1));w,b,n=780.,55.,8
 with part(f'louver{k}',share='louver',face=fr.z):
  rows=[(52,-1),(0,0),(0,36),(4,40),(52,40),(55,37),(55,-50)];P=np.array([fr(q[:,0],q[:,1],np.full(len(q),float(z))) for d,z in rows for q in[ring(w-2*d,w-2*d,.001)]]);r,c=sheet('g','trim',P,grain='u',tol=.25,even=True);q=ring(w-2*b,w-2*b,.001)[c[:-1]];poly('f','dark',P[-1][c[:-1]],q)
 p=(w-2*b)/n;e=w/2-b+.4
 for i in range(n):
  z=-w/2+b+p*(i+.5);sec=[(-.60*p,24.),(-.55*p,29.),(.58*p,-34.),(.53*p,-39.)] if lod<2 else [(-.56*p,27.),(.58*p,-34.),(.50*p,-38.)]
  with part(f'blade{k}{i}',share='blade'):along('b','trim',sec,np.array([fr(-e,z,0),fr(e,z,0)]),fr.y,caps=False,least=(2,len(sec)+1),tol=.01)
def hanger(k,x,y,j,s):
 "Cast cap on the ceiling, wire rope, flat clip on the corner of a flange; s 1 is the +y side."
 top=A(x,y,3666.);a=A(x,y,3560.);b=A(FL[j]-.5*s,float(yc(FL[j]))+s*434.,1729.);d=(b-a)/np.linalg.norm(b-a);e=A(FL[j]-.5*s,float(yc(FL[j]))+s*356.,1551.)
 with part(f'cap{k}',share='cap'):
  fc=Fr(tuple(top),(1,0,0),(0,-1,0));t=np.linspace(.10,pi/2-.16,9);tc=(1.,1.4,1.2,1.3)[lod];turn('c','cast',[(158,0),(158,18)]+[(152*cos(a),18+92*sin(a)) for a in t],fc,32,tol=tc);N=next(q for q in(12,16,24,32,48,64) if 158*(1-cos(pi/q))<=TOL[0]*max(tc,.8) or q==64);N//=max([q for q in range(1,N//(10,8,6,5)[lod]+1) if N%q==0 and 158*(1-cos(pi*q/N))<=TOL[lod]*tc] or [1]) # the lids get the sides turn() picks
  for m,(R,z,n) in enumerate(((158.,0.,N),(152*cos(t[-1]),18+92*sin(t[-1]),N))):q=np.linspace(0,2*pi,n+1)[:-1]*(1 if m else -1);q=R*np.stack([np.cos(q),np.sin(q)],1);poly(f'd{m}','cast',fc(q[:,0],q[:,1],q[:,0]*0+z),q,dens=.5)
 with part(f'rope{k}',share='rope'):
  along('r','rope',circle(12.,n=(12,10,10,4)[lod]),np.array([a,b+d*4]),(1,0,0),caps=False,tol=.05,least=(2,(13,11,11,5)[lod]))
  if lod<2:
   for m,(u,v) in enumerate(((22.,120.),(-150.,-20.))):
    o=a if m<1 else b;n=(16,8)[lod];along(f's{m}','bolt',circle(18.,n=n),np.array([o+d*u,o+d*v]),(1,0,0),tol=.05,least=(2,n+1))
 with part(f'clip{k}',share='clip'):
  h=(e-b)/np.linalg.norm(e-b);l=np.linalg.norm(e-b);f=Fr(tuple(b-h*34-np.cross((1,0,0),h)*7),(1,0,0),tuple(h));plate('p','cast',square([(-24,0),(24,0),(24,l+34),(-24,l+34)]),14.,f,2. if lod<1 else 0,tol=.5)
  if lod<2:
   for m,v in enumerate((70.,l)):plate(f'n{m}','bolt',square([(-11,-11),(11,-11),(11,11),(-11,11)]),38.,Fr(tuple(f(0,v,-12)),tuple(f.x),tuple(f.y)),0)
def model():
 duct();outlet(0,-3071.,-473.5,1);outlet(1,3948.,351.5,-1)
 for k,(x,y,j,s) in enumerate(((-5138.,1067.5,1,1),(-5138.,-1017.5,1,-1),(415.,1016.5,5,1),(415.,-1067.5,5,-1))):hanger(k,x,y,j,s)
