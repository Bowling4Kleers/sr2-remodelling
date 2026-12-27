"""Ward light switch (SR2 LightSwitchA16/A17). Millimetres, wall at y 0, front toward -y, z 0 at the middle of the plate.
Leviton 1451-2 framed toggle, lever after drawing CATSTD-18201-0CX, in a Leviton 86101 oversized one-gang plate, drawn at 1.46 times real size like the other small game props: 130 x 195 beside the game's 123 x 218."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
M0='Body';PL='urea';DK='dark';Q=1.46
nn=lambda *v:v[min(lod,len(v)-1)]
def pol(name,kind,P,q,holes=(),dens=1.):poly(name,kind,P,q,holes,mat=M0,dens=dens)
def flat(name,kind,fr,L,z=0,holes=(),dens=1.):q=np.asarray(L,float);pol(name,kind,fr(q[:,0],q[:,1],z),q,[(fr(np.asarray(h)[:,0],np.asarray(h)[:,1],z),np.asarray(h)) for h in holes],dens)
G=Fr((0,0,0),(1,0,0),(0,0,1)) # a right, b up, c out of the wall
PW,PH=88.9*Q,133.4*Q;TOP=5.6*Q
def slotted(name,x,y,t):
 "Oval 6-32 head painted with the plate: two crowned halves with the slot between them."
 r=3.6*Q;w=.55*Q;h=.95*Q;F=G.at(x,y,TOP,t);m=nn(7,5,4)
 with part(name,3):
  a0=np.arcsin(w/r);
  for s in(1,-1):
   a=np.linspace(a0,pi-a0,m) if s>0 else np.linspace(pi+a0,2*pi-a0,m);L=np.stack([r*np.cos(a),r*np.sin(a)],1);L=np.vstack([L,L[:1]])
   if lod<1:rows=[(L,-.7),(L,.25*h),(inset(L,.42),.66*h),(inset(L,1.15),.92*h)];loops(f'h{s}','screw',rows,F,tol=.06,corners=False);flat(f't{s}','screw',F,rows[-1][0][:-1],rows[-1][1])
   elif lod>2:flat(f't{s}','screw',F,L[:-1],.6*h)
   else:loops(f'h{s}','screw',[(L,-.7),(inset(L,.5),.8*h)],F,tol=.1,corners=False);flat(f't{s}','screw',F,inset(L,.5)[:-1],.8*h)
  flat('slot','screw',F,rr(2*r-1.,2*w+.4,.1,1)[:-1],-.35)
def model():
 n=nn(3,2,1,0);out=lambda d,r:rr(PW-2*d,PH-2*d,max(r,.4),n) if n else box(PW-2*d,PH-2*d)
 with part('plate',orient=False):
  R=3.2*Q;B=8*Q
  if lod<1: # square rim, long slope with a soft foot and a soft brow, as on the photographed plates
   rows=[(out(0,R),0),(out(0,R),1.35*Q),(out(.12*Q,R),1.62*Q),(out(.5*Q,R),2.05*Q),(out(2.5*Q,R-1.2),4.2*Q),(out(3.4*Q,R-1.8),5.08*Q),(out(4.2*Q,R-2.2),5.5*Q),(out(5.1*Q,R-2.6),TOP)]
  elif lod<2:rows=[(out(0,R),0),(out(0,R),1.7*Q),(out(3.3*Q,R-2),5.*Q),(out(4.7*Q,R-2.6),TOP)]
  else:rows=[(out(0,R if n else 0),0),(out(0,R if n else 0),1.7*Q),(out(5.1*Q,1.),TOP)]
  # the rim is laid out like the face seen from the front, so scans and stains run on from one to the other
  P=np.array([G(l[:,0],l[:,1],z) for l,z in rows]);brow=3 if lod<1 else 1;ds=[abs(rows[i+1][1]-rows[i][1])+.02 for i in range(brow)];e_=[sum(ds[i:]) for i in range(brow)]+[0]*len(rows);u=np.array([inset(l,-e_[i]) if e_[i] else l for i,(l,z) in enumerate(rows)])
  sheet('rim',PL,P,tol=.12 if lod<1 else 1.,least=(len(rows) if lod else 2,5 if lod<2 else 3),flat=u)
  U0=PW/2+e_[0],PH/2+e_[0]
  hole=(rr(10.3*Q,23.9*Q,.9*Q,nn(3,1)) if lod<2 else box(10.3*Q,23.9*Q)) if lod<3 else None
  flat('face',PL,G,rows[-1][0][:-1],TOP,[hole[:-1]] if lod<3 else [])
  f_=rows[-1][0].min(0);isl['plate/face'].update(root='plate/rim',at=(float(f_[0]+U0[0]),float(f_[1]+U0[1])),span=(2*U0[0],2*U0[1]))
  if lod<3:
   loops('slot',PL,[(hole,TOP),(hole,TOP-3.4*Q)],G,tol=.05 if lod<1 else 1.);flat('deep',DK,G,hole[:-1],TOP-3.4*Q)
 FZ=TOP-.8*Q # front of the frame moulded on the switch; it stands a little below the plate
 if lod>2:
  with part('collar',3):flat('f','lever',G,box(9.86*Q,23.4*Q)[:-1],TOP+.2,[box(5.9*Q,18.*Q)[:-1]]);flat('gap',DK,G,box(5.9*Q,18.*Q)[:-1],TOP+.2)
 else:
  with part('collar',1):
   o=rr(9.86*Q,23.4*Q,.8*Q,nn(3,1)) if lod<2 else box(9.86*Q,23.4*Q);i=box(5.9*Q,18.*Q);y=TOP-3.4*Q # sloping rim up to a flat ridge round the opening, widths off the maker's picture
   rows=[(o,y),(o,FZ-.95*Q),(inset(o,.22*Q),FZ-.75*Q),(inset(o,1.12*Q),FZ)] if lod<1 else [(o,y),(o,FZ-.85*Q),(inset(o,1.12*Q),FZ)] if lod<2 else [(o,y),(inset(o,1.12*Q),FZ)]
   loops('c','lever',rows,G,tol=.05 if lod<1 else 1.);flat('f','lever',G,rows[-1][0][:-1],FZ,[i[:-1]]);loops('w','lever',[(i,FZ),(i,y)],G,tol=.05 if lod<1 else 1.)
 # lever: one flat-sided piece, its side view point by point from the maker's drawing (up, out of the frame), tip up = on
 V=[(-9.6,-2.55),(-7.,0),(-4.65,1.28),(-3.46,1.65),(.2,1.11),(1.05,1.25),(1.65,1.77),(8.3,11.15),(8.77,11.44),(9.5,11.38),(10.4,11.1),(12.1,10.25),(13.46,8.85),(13.6,8.35),(9.6,0),(9.3,-2.55)]
 if lod>2:V[0]=(-9.,-2.5);V[1]=(-9.,1.12) # far away the foot lies on the frame, there is no opening
 keep=(range(16),(0,1,3,4,6,7,8,10,11,12,13,15),(0,3,4,6,8,10,13,15),(1,6,8,13,14))[lod];k=[15-j for j in keep][::-1]
 L=np.array([(u*.908*Q,w*Q) for u,w in V])[::-1];L=np.vstack([L,L[:1]]);w=2.74*Q;S=Fr((0,-FZ,0),(0,0,1),(0,-1,0));Z=Fr((0,-FZ,0),(0,-1,0),(0,0,1));e=.5
 cut=[(inset(L,e),-w),(inset(L,.3*e),-w+.3*e),(L,-w+e),(L,w-e),(inset(L,.3*e),w-.3*e),(inset(L,e),w)];P=np.array([S(l[:,0],l[:,1],z) for l,z in cut])
 if lod:P[0]=S(L[:,0],L[:,1],-w);P[-1]=S(L[:,0],L[:,1],w)
 with part('lever',orient=False):
  sheet('l','lever',P,rows=range(6) if lod<1 else (0,5),cols=k if lod>2 else k+[16]);E_=(cut[-1][0] if lod<1 else L)[k];flat('right','lever',S,E_,w);flat('left','lever',Z,E_[::-1,::-1],w)
 if 1:
  for i,(y,t) in enumerate(((30.15,78),(-30.15,-14))):slotted(f'plate_screw{i}',0,y*Q,t)
