"""Large soda can of the game (CanSodaA01 / w_canbeerb01), 90 mm across and 174 mm high, standing and unopened. The real one of that size is the 32 oz can 307 with its 300 end: drawn body with domed bottom and short neck, double seam, deep countersunk end and a stay-on tab in life size. Millimetres, z up, floor 0."""
PIECE=2000
BOTTOM=[(0,10.8),(11,10.4),(22,7.8),(29.5,4.2),(32.4,1.9)]+[(34.4+1.5*cos(a*pi/180),1.6+1.5*sin(a*pi/180)) for a in(215,238,261,284,307)]+[(38.2,3.)] # stands on a round edge
SIDE=[(38.2,3.),(43.1,10.),(45.,17.),(45.,155.),(44.7,157.4),(43.6,159.9),(38.3,167.),(36.9,169.2),(36.6,171.),(36.7,172.4)] # its edge ends inside the seam
TOP=[(36.3,171.1),(37.7,171.3),(38.1,172.),(38.1,173.2),(37.8,173.8),(37.3,174.),(36.8,173.8),(36.5,173.2),(35.3,167.8),(34.9,167.2),(34.3,167.1),(33.9,167.5),(33.8,168.7),(33.3,169.2),(0,169.2)]
def can():
 with part('body'):turn('b','alu',BOTTOM[::-1],W,32,start=pi,tol=(.8,.28,.27,.45)[lod],dens=.7);turn('s','label',SIDE if lod<2 else [SIDE[i] for i in(0,2,3,5)]+[(36.9,171.1)],W,32,start=pi,tol=(.8,.24,.33,.5)[lod])
 with part('end',orient=False):turn('t','alu',TOP if lod<2 else [(36.9,171.1)]+TOP[1:],W,32,start=pi,tol=(.6,.2,.27,.25)[lod],dens=.9)
PX=.1007 # mm for one pixel of the shop's picture of the end (589 px for 59.3 mm), the rivet is at 400, 400
def smooth(P,n):
 "Closed even curve through points given for the right half in picture places; starts at the nose."
 P=np.array(P,float);P=np.concatenate([P,(P*[-1,1]+[800,0])[-2:0:-1]]);P=(P-400)*[PX,-PX];q=np.vstack([P,P[:1]])
 for _ in range(3):a=q[:-1];b=q[1:];q=np.stack([.75*a+.25*b,.25*a+.75*b],1).reshape(-1,2);q=np.vstack([q,q[:1]])
 l=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];t=np.linspace(0,l[-1],n+1);return np.stack([np.interp(t,l,q[:,i]) for i in(0,1)],1)
RIM_=[(400,485),(428,484),(452,472),(470,453),(482,428),(486,395),(487,340),(488,290),(485,262),(474,238),(450,224),(425,213),(400,211)]
FINGER_=[(400,317),(438,318),(455,306),(464,286),(460,264),(445,249),(425,241),(400,239)]
NECK_=[(400,460),(425,456),(446,444),(456,422),(456,390),(448,358),(428,341),(400,335)]
WEB_=[(400,466),(428,461),(450,448),(454,426),(438,412),(436,392),(430,372),(415,359),(400,357)]
def tab():
 f=W.at(0,0,169.4)
 if lod>1: # far away a closed plate on the panel, wearing the paint of the near one
  L=smooth(RIM_,12);I=L[:-1];H=[smooth(h,8)[:-1] for h in(FINGER_,NECK_)]
  with part('tab'):
   sheet('edge','alu',np.array([f(L[:,0],L[:,1],z) for z in(-.6,1.85)]),M0,.01,'u',1.,(2,4),even=True,rows=range(2),cols=range(13));poly('top','alu',f(I[:,0],I[:,1],1.85),I,[(f(h[:,0],h[:,1],1.85),h) for h in H])
   for i,h in enumerate(H):h=smooth((FINGER_,NECK_)[i],8);sheet(f'hole{i}','alu',np.array([f(h[:,0],h[:,1],z) for z in(-.2,1.85)]),M0,.01,'u',1.,(2,4),even=True,rows=range(2),cols=range(9))
  if lod<3:
   with part('web'):w=smooth(WEB_,8)[:-1];poly('w_top','alu',f(w[:,0],w[:,1],.85),w)
  return
 n=(48,24)[lod];L=smooth(RIM_,n);edge=[(.7,.0),(.1,.45),(0,1.),(.25,1.55),(.75,1.85)] if lod<1 else [(.5,0),(0,.9),(.6,1.85)];hole=[(.35,0),(0,.6),(.1,1.35),(.6,1.85)] if lod<1 else [(0,0),(.4,1.85)]
 with part('tab'):
  _,c=sheet('edge','alu',np.array([f(q[:,0],q[:,1],z) for q,z in((inset(L,d),z) for d,z in edge)]),M0,.01,'u',1.,(len(edge),4),even=True,rows=range(len(edge)),cols=range(n+1));H=[]
  for i,h in enumerate((FINGER_,NECK_)):
   h=smooth(h,(32,16)[lod]);R=[(inset(h,-d),z) for d,z in hole];sheet(f'hole{i}','alu',np.array([f(q[:,0],q[:,1],z) for q,z in R]),M0,.01,'u',1.,(len(hole),4),even=True,rows=range(len(hole)),cols=range(len(h)));H.append(R)
  for nm,k in(('low',0),('top',-1)):
   I=inset(L,edge[k][0])[:-1];z=edge[k][1];poly(nm,'alu',f(I[:,0],I[:,1],z),I,[(f(r[k][0][:-1,0],r[k][0][:-1,1],z),r[k][0][:-1]) for r in H])
 with part('web'):plate('w','alu',smooth(WEB_,(28,14)[lod]),.85,f,.2,tol=.01)
def rivet():
 with part('rivet',2):turn('r','alu',[(2.05,.8),(2.05,1.3),(1.8,1.55),(0,1.6)],W.at(0,0,169.4),16)
def model():
 can();tab();rivet()
