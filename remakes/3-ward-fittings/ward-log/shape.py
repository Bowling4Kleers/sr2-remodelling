"""Ward: legal pad with a green header strip, used as the sick call log. 250 by 375 by 14 mm, header at +y, first sheets curling up at the lower right corner. Millimetres, origin on the counter under the middle.
Size from the game, make after a perforated legal writing pad: sheets on a chipboard back, paper strip folded over the top end, two flat wire staples through all of it."""
exec(compile((K/"steel_file.py").read_text(encoding="utf8"),"steel_file.py","exec"))
PIECE=1000.;X0,Y0=124.6,187.;B0,B1,T1=.3,1.7,12.4
def lift(x,y,h):
 "The lower right corner curls up, the middle stays down."
 t=np.clip(x/125.-y/187.5-.78,0,1.3);return h*np.maximum((t/1.22)**2-.035,0)
def zp(x,y,h):return T1+.25+lift(np.asarray(x,float),np.asarray(y,float),h)
def page(name,ts,top,h,dz,k,dens,flatpart=True):
 "The curl is a cylinder: rows follow its fold direction from the edge below to the edge at the side; the rest is one flat face; the underside closes the curl."
 F=np.array([[(125*(t+.78)-124.8,-187.2),(124.8,187.2-187.5*(t+.78))] for t in ts]);X,Y=F[...,0],F[...,1];t=lift(X,Y,h)/14.;P=np.stack([X-3.*t**2,Y+3.5*t**2,zp(X,Y,h)+dz],2);n=len(ts)
 with part(name,face=(0,0,1)):
  sheet('p',k,P,rows=range(n),cols=(0,1),flat=F,dens=dens)
  if flatpart:w=np.array([(-124.8,-187.2),F[0,0],F[0,1],(124.8,top),(-124.8,top)],float);poly('q',k,np.column_stack([w,np.full(5,T1+.25+dz)]),w,dens=dens)
 if lod<3:
  with part(name+'_back',face=(0,0,-1)):R=P.copy();R[...,2]-=.1;sheet('b',k,R[:,::-1],rows=range(n),cols=(0,1),flat=(F*[-1,1])[:,::-1],dens=dens*.6)
def outline(d,n):q=ring(2*(125-d),2*(187.5-d),3.2,n)[:-1];return q
def board():
 n=(1,1,1)[lod];q=outline(0,n);m=len(q);z=np.full(m,B0);w=lambda q,z:np.column_stack([q,np.full(len(q),z)+0*q[:,0]]);c=np.vstack([q,q[:1]])
 with part('board'):
  poly('u','board',w(q,B0)[::-1],q[::-1]*[-1,1],dens=.5);sheet('e','board',np.array([w(c,B0),w(c,B1)]),rows=(0,1),cols=range(m+1),even=True,dens=1.)
  if lod<1:poly('t','board',w(q,B1),q,dens=.6)
def block():
 a=B1-.0 if lod<2 else .0;s=2.0;L=[((-X0,-Y0),(X0,-Y0)),((X0,-Y0),(X0,Y0)),((X0,Y0),(-X0,Y0)),((-X0,Y0),(-X0,-Y0))]
 with part('block'):
  for i,(p,q) in enumerate(L):
   sh=lambda v,z:(v[0]+(.9*(12.4-z)/10.7 if v[1]<0 else 0)*(lod<2),v[1]+(.7*(z-1.7)/10.7 if v[1]<0 else 0)*(lod<2),z)
   P=np.array([[sh(p,a),sh(q,a)],[sh(p,T1+(.3 if lod>1 else 0)),sh(q,T1+(.3 if lod>1 else 0))]]);sheet(f'e{i}','edges',P,rows=(0,1),cols=(0,1),flat=np.array([[(0,0),(np.hypot(q[0]-p[0],q[1]-p[1]),0)],[(0,12.4),(np.hypot(q[0]-p[0],q[1]-p[1]),12.4)]],float),dens=1.6)
  if 0:q=np.array([(-125,-187.5),(125,-187.5),(125,187.5),(-125,187.5)],float);poly('u','board',np.column_stack([q,np.zeros(4)])[::-1],q[::-1]*[-1,1],dens=.5)
SEC=[(164.2,12.6,2),(164.5,13.15,3),(182.5,13.3,1),(186.4,13.1,2),(188.,11.2,3),(188.1,1.9,2),(187.95,.22,3),(186.,.05,1),(164.5,.05,3),(164.2,.35,1)]
def under():
 with part('board'):q=np.array([(-125,-187.5),(125,-187.5),(125,187.5),(-125,187.5)],float);poly('u','board',np.column_stack([q,np.zeros(4)])[::-1],q[::-1]*[-1,1],dens=.5)
def band():
 S=[(y,z) for y,z,l in SEC if l>=lod]
 with part('band'):sheet('b','binding',np.array([[(125.5,y,z),(-125.5,y,z)] for y,z in S]),rows=range(len(S)),cols=(0,1),even=True,dens=1.)
def stubs():
 "What is left of the sheets that were torn off along the perforation."
 if lod>2:return
 g=np.random.default_rng(6);xs=np.linspace(-124.3,124.3,12);h=g.uniform(1.4,3.8,12);h[8:11]=(9.,11.,7.);i=[range(12),(0,3,7,8,10,11),(0,11)][lod];xs,h=xs[list(i)],h[list(i)]+(6. if lod>1 else 0)
 P=np.array([[(x,164.9,13.0) for x in xs],[(x,164.2-a,float(zp(x,164.2-a,14.))+.4) for x,a in zip(xs,h)]])
 with part('stubs',face=(0,0,1)):sheet('s','stub',P[::-1],rows=(0,1),cols=range(len(xs)),flat=P[::-1][...,:2],dens=1.2)
def staples():
 "Flat stitching wire 0.9 by 0.6 mm, 12.7 mm across."
 if lod>2:return
 for i,x in enumerate((-60.,60.)):
  y=175.2+(.6 if i else 0);t=.03 if i else -.02
  with part(f'staple{i}',face=(0,0,1)):
   if lod:P=np.array([[(x+s*6.35,y+o,13.65) for s in(-1,1)] for o in(-.5,.5)]);sheet('w','wire',P,rows=(0,1),cols=(0,1),dens=2.);continue
   U=[(-6.35,13.1),(-6.1,13.77),(6.1,13.77),(6.35,13.1)];C=[(-.45,-.4),(-.42,0.),(.42,0.),(.45,-.4)];sheet('w','wire',np.array([[(x+u,y+a+u*t,z+b) for u,z in U] for a,b in C]),rows=range(4),cols=range(4),dens=2.5)
  if lod<1:
   for s in(-1,1): # legs bent over on the back
    with part(f'staple_leg{i}{s+1}',face=(0,0,-1)):P=np.array([[(x+s*u,y+o,.0) for u in((6.1),(1.2+i))] for o in(-.45,.45)]);sheet('w','wire',P[::-s],rows=(0,1),cols=(0,1),dens=2.)
def model():
 TS=[(.228,.5,.72,.9,1.07,1.205),(.228,.65,.95,1.205),(.228,.8,1.205),(.228,1.205)][lod]
 page('page',TS,184. if lod<3 else 187.,14. if lod<3 else 0.,.3 if lod<3 else .18,'paper',1.)
 if lod<3:page('second',(.228,.65,.95,1.205) if lod<1 else TS,0,6.,-.03,'paper2',.6,False)
 if lod<3: # the sheet below, bare where the corner stands up
  x,y=((-45.,60.) if lod<1 else (-15.,60.));q=np.array([(x,-187),(124.6,-187),(124.6,y)] ,float)
  with part('third',face=(0,0,1)):poly('p','paper2',np.column_stack([q,np.full(len(q),T1+.12)]),q,dens=.6)
 block()
 board() if lod<2 else under()
 if lod<3:band()
 stubs();staples()
