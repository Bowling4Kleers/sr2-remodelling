"""Ward light switch (SR2 LightSwitchA16/A17). Millimetres, wall at y 0, front toward -y, z 0 at the middle of the plate.
Leviton 1221-2 commercial toggle in a Leviton 86101 oversized one-gang plate, drawn at 1.46 times real size like the other small game props: 130 x 195 beside the game's 123 x 218."""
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
   rows=[(out(0,R),0),(out(0,R),1.35*Q),(out(.12*Q,R),1.62*Q),(out(.55*Q,R),1.86*Q),(out(2.4*Q,R-1.2),2.75*Q),(out(7.*Q,R-3.),5.24*Q),(out(8.1*Q,R-3.4),5.53*Q),(out(9.4*Q,R-3.8),TOP)]
  elif lod<2:rows=[(out(0,R),0),(out(0,R),1.6*Q),(out(6.6*Q,R-3),5.1*Q),(out(9.4*Q,R-3.8),TOP)]
  else:rows=[(out(0,R if n else 0),0),(out(0,R if n else 0),1.7*Q),(out(9.4*Q,1.),TOP)]
  # the rim is laid out like the face seen from the front, so scans and stains run on from one to the other
  P=np.array([G(l[:,0],l[:,1],z) for l,z in rows]);brow=3 if lod<1 else 1;ds=[abs(rows[i+1][1]-rows[i][1])+.02 for i in range(brow)];e_=[sum(ds[i:]) for i in range(brow)]+[0]*len(rows);u=np.array([inset(l,-e_[i]) if e_[i] else l for i,(l,z) in enumerate(rows)])
  sheet('rim',PL,P,tol=.12 if lod<1 else 1.,least=(len(rows) if lod else 2,5 if lod<2 else 3),flat=u)
  U0=PW/2+e_[0],PH/2+e_[0]
  hole=(rr(10.3*Q,23.9*Q,.9*Q,nn(3,1)) if lod<2 else box(10.3*Q,23.9*Q)) if lod<3 else None
  flat('face',PL,G,rows[-1][0][:-1],TOP,[hole[:-1]] if lod<3 else [])
  f_=rows[-1][0].min(0);isl['plate/face'].update(root='plate/rim',at=(float(f_[0]+U0[0]),float(f_[1]+U0[1])),span=(2*U0[0],2*U0[1]))
  if lod<3:
   loops('slot',PL,[(hole,TOP),(hole,TOP-3.4*Q)],G,tol=.05 if lod<1 else 1.);flat('deep',DK,G,hole[:-1],TOP-3.4*Q)
 T=G.at(0,0,TOP-3.9*Q) # axis of the lever
 if lod>2:
  with part('collar',3):o=box(9.86*Q,23.4*Q);i=box(8.3*Q,15.6*Q);flat('f','lever',G,o[:-1],TOP+.2)
 else:
  with part('collar',1): # frame moulded on the switch body: fills the slot but for a hair, its inside slopes down to the drum
   o=rr(9.86*Q,23.4*Q,.8*Q,nn(3,1)) if lod<2 else box(9.86*Q,23.4*Q);i=rr(8.3*Q,15.6*Q,.35*Q,nn(3,1)) if lod<2 else box(8.3*Q,15.6*Q);z=TOP-.55*Q
   if lod<1:loops('c','lever',[(o,TOP-3.3*Q),(o,z-.4),(inset(o,.4),z)],G,tol=.05);flat('f','lever',G,inset(o,.4)[:-1],z,[inset(i,-.45*Q)[:-1]]);loops('w','lever',[(inset(i,-.45*Q),z),(i,z-.6*Q),(i,TOP-3.4*Q)],G,tol=.05)
   else:loops('c','lever',[(o,TOP-3.3*Q),(o,z)],G,tol=1.);flat('f','lever',G,o[:-1],z,[i[:-1]]);loops('w','lever',[(i,z),(i,TOP-3.4*Q)],G,tol=1.)
  with part('drum',1,orient=False): # rounded foot of the lever that turns in the frame
   b_=np.linspace(-radians(43),radians(43),nn(6,4,3));x_=np.array([-4.08,4.08])*Q
   sheet('d','lever',np.array([G(x_,7.9*Q*sin(q),TOP-9.1*Q+7.9*Q*cos(q)) for q in b_]),tol=.1 if lod<1 else 1.)
 a=radians(27);L=Fr(T(0,0,0),T.x,T.y*cos(a)-T.z*sin(a)) # c runs along the lever, up and out
 with part('lever',orient=False):
  def sec(z,w,d,r,y=0):l=rr(w*Q,d*Q,r*Q,nn(4,2));return l+[0,y*Q],z*Q
  if lod<1:rows=[sec(-1.,8.1,11.2,3.4),sec(2.2,8.1,10.8,3.2),sec(3.8,8.15,9.7,2.8),sec(5.2,8.4,8.6,2.),sec(7.5,8.9,7.9,1.6),sec(12.,9.15,7.1,1.5),sec(17.,9.2,6.4,1.5),sec(19.4,9.1,6.1,1.45),sec(20.6,8.5,5.5,1.3),sec(21.25,7.5,4.6,1.)]
  elif lod<2:rows=[sec(-1.,8.1,11.2,2.6),sec(4.,8.2,9.4,2.2),sec(8.,9.,7.8,1.5),sec(19.4,9.1,6.1,1.4),sec(21.2,7.8,4.9,1.)]
  else:rows=[sec(-1.,8.1,11.2,2.6),sec(8.,9.,7.8,1.5),sec(19.4,9.1,6.1,1.4),sec(21.2,7.8,4.9,1.)]
  loops('l','lever',rows,L,tol=.1 if lod<1 else 1.,least=(2 if lod<2 else (4,3)[lod-2],4));flat('tip','lever',L,rows[-1][0][:-1],rows[-1][1])
 if 1:
  for i,(y,t) in enumerate(((30.15,78),(-30.15,-14))):slotted(f'plate_screw{i}',0,y*Q,t)
