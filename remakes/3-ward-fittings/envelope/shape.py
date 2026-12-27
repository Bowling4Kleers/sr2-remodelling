"""Ward: kraft catalog envelope 246 by 315 mm, full of papers, lying on its front: flap at -y, bottom fold at +y, middle seam between them. Millimetres, origin on the counter under the middle.
Size and thickness from the game, make after a 10 by 13 catalog envelope: one sheet folded round, middle seam, bottom fold and gummed flap."""
exec(compile((K/"steel_file.py").read_text(encoding="utf8"),"steel_file.py","exec"))
PIECE=1000.;W_,H_=123.,157.5;FOLD=.5
def low(P):P=np.array(P,float);P[...,2]=np.where((P[...,2]<FOLD+.01)&(lod>1),.4,P[...,2]);return P # far levels have a flat front: their folds lie on the counter
def wob(x,y):return .45*np.sin(x/37+y/61+.6)+.3*np.sin(x/19-y/43)+.55*np.exp(-((y-.35*x-38)/11)**2)-.4*np.exp(-((y+.6*x+52)/9)**2)
def zt(x,y):
 "Height of the back: a stack of papers fills the middle, the paper runs down to the folds at the sides."
 x,y=np.asarray(x,float),np.asarray(y,float);s=lambda t:np.sin(np.clip(t,0,1)*pi/2)**.85;f=s((W_-np.abs(x))/16.)*s((H_-np.abs(y))/20.);return FOLD+f*(7.0+4.8*np.clip(1-(y/H_)**2,0,1)*(1-.25*(x/W_)**2)+wob(x,y))
def rim(x,y):
 "Places on the outer fold: sides pulled in a little by the papers, one corner blunted."
 x,y=np.asarray(x,float).copy(),np.asarray(y,float).copy();k=np.abs(x)>W_-.1;x=np.where(k,x-np.sign(x)*1.3*np.clip(1-(y/H_)**2,0,1),x);y=np.where(np.abs(y)>H_-.1,y-np.sign(y)*(1.2 if lod<3 else 0)*np.clip(1-(x/W_)**2,0,1),y);b=(x>W_-2)&(y>H_-1);return np.where(b,x-3.2,x),np.where(b,y-2.6,y)
XS=[(-123,-116,-105,-60,-.25,.25,60,105,116,123),(-123,-106,-.25,.25,106,123),(-123,-104,104,123),(-123,0,123)]
YS=[(-157.5,-150,-137,-72,0,72,137,150,157.5),(-157.5,-138,0,138,157.5),(-157.5,0,157.5),(-157.5,0,157.5)]
def back():
 xs,ys=np.array(XS[lod],float),np.array(YS[lod],float);X,Y=np.meshgrid(xs,ys);Z=zt(X,Y)+np.where((X<0)&(X>-W_)&(np.abs(Y)<H_-1),.34 if lod<2 else 0,0)
 if lod>2:Z=np.where((np.abs(X)>1)&(np.abs(Y)<1),8.6,Z)
 X,Y=rim(X,Y);P=low(np.stack([X,Y,Z],2))
 with part('back',face=(0,0,1)):sheet('b','kraft',P,rows=range(len(ys)),cols=range(len(xs)),flat=P[...,:2],dens=1.)
 q=[P[0,j] for j in range(len(xs)-1)]+[P[i,-1] for i in range(len(ys)-1)]+[P[-1,j] for j in range(len(xs)-1,0,-1)]+[P[i,0] for i in range(len(ys)-1,0,-1)]
 if lod>2:q=[p for p in q if not(abs(p[0])<1)]
 return np.array(q)[::-1]
def front(q):
 with part('front',face=(0,0,-1)):
  poly('f','kraft',q,q[:,:2]*[-1,1],dens=1.)
def flap(name,s,D,gap,lift,slant):
 "Closing flap folded over from the front sheet at the end s: D deep, ends slanted, edge turned to the paper below. lift = how far its +x corner stands off."
 if lod>2:return
 G=np.array(YS[lod],float);xs=np.array(XS[lod],float)
 def zb(x,y):
  "Height of the back as it is built on this level, between its own points."
  X_=np.array(XS[lod],float);Z_=np.array([zt(X_,v) for v in G]);r=[np.interp(x,X_,z) for z in Z_];return np.array([np.interp(b,G,[q[i] for q in r]) for i,b in enumerate(np.atleast_1d(y))])
 if lod<1:xs=xs[np.abs(xs)!=.25];xs=np.sort(np.append(xs,0.))
 elif lod<2:xs=np.array([-W_,-106.,0,106.,W_])
 else:xs=np.array([-W_,-104.,104.,W_])
 ds=[(0,7.5,20.5,D-7.5,D-2.2,D),(0,19.5,D),(0,D)][lod];P=[]
 for i,d in enumerate(ds):
  w=W_-slant*(d/D)-(0,0,0,.6,3.4,10.)[i]*(lod<1)-(0,0,4.)[min(i,2)]*(lod==1);x=np.clip(xs,-w,w);k_=np.abs(xs)>W_-20;m=np.abs(xs)<W_-.1;x=np.where(k_&m,np.sign(xs)*np.minimum(np.abs(xs),w-1.6*(d>0)),x);x=np.where((np.abs(np.abs(xs)-105)<.1),np.sign(xs)*np.minimum(105.,w-6.),x);y=np.full(len(x),s*(H_-d))
  if d==0:x,y=rim(x,y);z=np.full(len(x),FOLD+.02)
  else:z=zb(x,y)+.34*(lod<2)+gap*min(1,d/6)+lift*np.clip(x/W_,0,1)**3*(d/D)**2
  P.append(np.stack([x,y,z],1))
 if lod<2: # the free edge: down to the paper, and a little way back under it
  e=P[-1].copy()
  if lod<1:e[:,1]+=s*9;e[:,0]*=.985;e[:,2]=zb(e[:,0],e[:,1])-.3
  else:e[:,2]-=gap+.6
  P.append(e)
 P=low(P);P=P if s<0 else P[:,::-1]
 with part(name,face=(0,0,1)):sheet('p','kraft',P,rows=range(len(P)),cols=range(P.shape[1]),even=False,dens=1.)
def model():
 front(back());flap('flap',-1,40.,.75,1.9,12.);flap('bottom',1,33.,.6,.6,12.)
