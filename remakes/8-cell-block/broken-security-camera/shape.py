"""Smashed box camera on a square ceiling post: sheet cover crushed at the rear left and at the upper front corner, dent in one side, dark front broken open beside the lens so that the circuit board shows, lens and dented hood hanging down, front glass broken in a star, two loose wires. Millimetres, lens toward -y, lowest point of the hood z 0. Box, lens and post sit where the old model has them."""
PIECE=900
def LV():return max(0,lod-1) # each far level keeps the outlines of the level before it, with fewer sides: the dents and the lens need them
SL,CL_=sin(radians(8.6)),cos(radians(8.6))
def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def body(X,V,Wd):
 "Place in the crushed housing: X across, V forward, Wd up, from its middle."
 X,V,Wd=[np.array(q,float) for q in np.broadcast_arrays(X,V,Wd)]
 k=smooth((-V-55)/90)*smooth((25-X)/90)*np.clip((52-Wd)/104,0,1);f=smooth((V-80)/65)*np.clip((X+5)/76,0,1)*np.clip((Wd+12)/64,0,1);d=np.exp(-(((V+15)/34)**2+((Wd+4)/26)**2))*np.clip((-X-40)/30,0,1)
 Wd=Wd+11*k-6*f+2.5*np.exp(-((V+70)/26)**2)*np.clip((-X)/70,0,1)*np.clip(Wd/50,0,1);X=X-12*f+9*d
 b=np.exp(-((V+15)/42)**2);e=np.exp(-((V-62)/38)**2);g=smooth((V+145)/40)*smooth((145-V)/40);Wd=Wd-g*np.where(Wd>0,4.2*b-1.6*e,-1.8*e+2.*b)*np.clip((np.abs(Wd)-20)/25,0,1);X=X+g*np.where(X>0,2.6*b-1.4*e,1.2*e)*np.clip((np.abs(X)-40)/25,0,1)
 return np.stack([X,59-CL_*V-SL*Wd,122-SL*V+CL_*Wd],-1)
def lathe(name,kind,prof,fr,n,sh=None,**k):
 "Turned part whose sides are given per level."
 turn(name,kind,prof,fr,n=n,tol=.001,shape=sh or (lambda t,r:1.),**k)
FRONT=Fr(body(0,145,0),(1,0,0),(0,-SL,CL_));REAR=Fr(body(0,-141,0),(-1,0,0),(0,-SL,CL_))
LS,LC=sin(radians(25)),cos(radians(25));LENS=Fr((-2,-77,102),(1,0,0),(0,-LS,LC))
def rim(i):
 "Outline of the housing seen from the front, inset by i, with extra points on the dented side."
 n=(4,2,1,1)[LV()];L=ring(143-2*i,104-2*i,max(5-i,.8),n);W_=np.array([30,12,-4,-20,-36.] if LV()<1 else [18,-6,-30.] if LV()<2 else [10,-22.]);x=-71.5+i
 k=np.flatnonzero((np.abs(L[:-1,0]-x)<.01)&(np.abs(L[1:,0]-x)<.01))
 if len(W_) and len(k):k=k[0];a=np.stack([np.full(len(W_),x),W_],1);a=a if L[k,1]>L[k+1,1] else a[::-1];L=np.vstack([L[:k+1],a,L[k+1:]])
 return L
def housing():
 V=[(1.2,-139),(1.2,-145),(0,-143.8),(0,-105),(0,-70),(0,-42),(0,-15),(0,14),(0,45),(0,80),(0,112),(0,143.8),(1.2,145),(1.2,139)] if LV()<1 else [(1.2,-140),(0,-145),(0,-75),(0,-15),(0,45),(0,90),(0,145),(1.2,140)] if LV()<2 else [(1.,-140),(0,-145),(0,-60),(0,80),(0,145),(1.,140)] if LV()<3 else [(0,-145),(0,145)]
 with part('cover'):sheet('c','case',np.array([body(*rim(i)[:,:1].T,v,rim(i)[:,1]) for i,v in V]),tol=.01,rows=range(len(V)),grain='u',even=True)
 I=rim(1.2 if LV()<3 else 0);E_=141 if LV()<3 else 145;J=I[:-1]
 pr=body(J[:,0],-E_,J[:,1])-REAR.o;uvr=np.stack([pr@REAR.x,pr@REAR.y],1)
 with part('rear',face=(0,1,0)):poly('r','dark',body(J[:,0],-E_,J[:,1])[::-1],uvr[::-1],dens=1.5)
 with part('front',face=(0,-1,0)):
  H=hole();poly('f','dark',body(J[:,0],E_,J[:,1]),J,[(body(H[:-1,0],141,H[:-1,1]),H[:-1])] if LV()<3 else [],dens=1.2)
  if LV()<3:
   sheet('w','dark',np.array([body(H[:,0]*s,v,H[:,1]*s) for v,s in ((141,1.),(137,1.02),(112,1.02))[::1 if LV()<1 else 2]]),tol=.01,rows=range(3 if LV()<1 else 2),even=True,grain='u',dens=.8);Q=H[:-1]*1.02;poly('b','board',body(Q[:,0],112,Q[:,1]),Q,dens=1.3)
def hole():
 "Round lens opening with the broken-out piece at its lower left."
 t=np.radians(np.linspace(-108,172,(17,9,6,5)[LV()]));c=np.stack([30*np.cos(t),30*np.sin(t)],1);b=np.array([(-45,-3),(-63,-9),(-58,-24),(-61,-40),(-43,-44),(-24,-40)],float);q=np.vstack([c,b if LV()<2 else b[[1,3,5]]]);return np.vstack([q,q[:1]])
def LN():return min(1,max(0,lod-1)) # lens and hood keep their steps to the end
def lens():
 n=(40,24,24,48)[lod];n2=(40,24,24,48)[lod]
 dent=lambda t,r:1-.13*np.exp(-((np.mod(t+2.0,2*pi)-pi)/.42)**2)*np.clip((r-42)/14,0,1)
 with part('mount',3):lathe('m','steel',[(24,-22),(26,-20),(26,6),(27.6,7),(27.6,13),(26.4,14.4)] if LN()<1 else [(26,-20),(27.4,14.4)],LENS,n)
 B=[(25,14),(35,14.4),(36.4,15.8),(36.4,41),(35.4,42),(33.4,42.6),(33.4,55),(34.8,55.6),(36,56.8),(36,70),(35,71),(33.8,71.6),(33.8,81)] if LN()<1 else [(25,14),(36.4,15.4),(36.4,41.4),(33.4,42.6),(33.4,55),(36,56.4),(36,70.4),(33.8,71.6),(33.8,81)] if LN()<2 else [(30,-12),(36,15),(33,79)]
 with part('barrel'):lathe('b','lens',B,LENS,n)
 R=[(33,79),(36.6,80),(38,82.6),(57,116.6),(58.4,118.4),(58.6,119.8),(57.6,120.9),(56,120.4),(54.6,118),(36,86),(31,84.6),(31,66),(0,66)] if lod<4 else [(33,79),(38,82),(58,117.6),(57.8,120.6),(55,118.4),(33,86),(31,66),(0,66)] if LN()<2 else [(29,76),(38,82),(58.4,119),(53,116),(26,79),(0,66)] if LN()<3 else [(29,75),(58.4,119.4),(25,86),(0,76)]
 with part('hood',orient=False):lathe('h','lens',R,LENS,n2,dent)
 with part('glass',2,face=LENS.z):
  t=np.linspace(0,2*pi,(29,15,9,9)[LN()])[:-1];g=np.random.default_rng(5);m=len(t);r=np.interp(t,np.linspace(0,2*pi,29),np.r_[np.tile([10,21,24,17],7)+g.uniform(-3,3,28),0]);r=np.clip(r,8,26);o=circle(31.4,n=(28,14,8,8)[LN()])[:-1];h=np.stack([r*np.cos(t),r*np.sin(t)],1);poly('g','glass',LENS(o[:,0],o[:,1],79.),o,[(LENS(h[:,0],h[:,1],79.),h)],dens=1.6)
def small():
 for i,(x,w,r,p,k) in enumerate(((36,4,8.4,[(8.4,-.6),(8.4,3),(6.4,3.6),(6.4,12),(5.6,12.8),(4.4,12.8),(4.4,5),(0,5)],'steel'),(0,4,9.4,[(9.4,-.6),(9.4,7.4),(8,8.8),(0,8.8)],'dark'),(-36,4,7.4,[(7.4,-.6),(7.4,2),(5.6,2.4),(4.4,5),(0,6.4)],'lamp'))):
  p=p if lod<3 else [p[0],p[1],(p[-2][0],p[-1][1]),(0,p[-1][1])] if LV()<2 else [p[0],(r*.8,p[-1][1]),(0,p[-1][1])]
  with part(f'round{i}',3):lathe('r',k,p,REAR.at(x,w,0),(20,24,24,40)[lod])
 with part('slide',2):plate('s','dark',ring(9,6,1.2,2) if LV()<1 else ring(9,6,0),3.2,REAR.at(-18,-30,-.4),.5,dens=1.5)
 S=[(4.2,-.4),(4.2,.9),(3,2),(0,2.4)] if lod<1 else [(4.2,-.4),(3,2),(0,2.2)] if LV()<2 else [(4.2,-.4),(0,2)]
 for i,(x,w) in enumerate(((-60,40),(60,40),(60,-40),(-58,-32))):
  with part(f'rs{i}',3,share='screw'):q=body(-x,-141,w);lathe('s','steel',S,Fr(q,REAR.x,REAR.y),(12,16,20,40)[lod])
 for i,(x,v) in enumerate(((-62,-125),(62,-125),(-62,125),(48,118))):
  with part(f'ts{i}',2,share='screw'):q=body(x,v,52);lathe('s','steel',S,Fr(q,(1,0,0),(0,CL_,SL)),(12,16,20,40)[lod])
 with part('lamp',3):lathe('l','lamp',[(9,-1),(9,3.6),(8.2,4.8),(6.4,5),(5.6,4.4),(4,6.4),(0,7.4)] if LV()<1 else [(9,-1),(8.6,4.8),(5.6,4.6),(0,7.2)] if LV()<2 else [(9,-1),(0,6.6)],Fr(body(57,141,-32),(1,0,0),(0,-SL,CL_)),(18,24,24,40)[lod])
 with part('boss',2):lathe('b','steel',[(13,-.6),(13,2),(12,3),(5,3),(4.6,1.2),(0,1.2)] if LV()<1 else [(13,-.6),(12,3),(0,3)],Fr(body(0,20,-52),(1,0,0),(0,-CL_,-SL)),(20,24,24,40)[lod])
def curl(name,kind,pts,r):
 "Loose wire through the given points."
 P=np.array(pts,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];q=np.linspace(0,t[-1],(15,8,5,4)[LV()]);m=np.gradient(P,t,axis=0);i=np.clip(np.searchsorted(t,q)-1,0,len(t)-2);h=(t[i+1]-t[i])[:,None];u=((q-t[i])[:,None])/h
 C_=P[i]*(1+2*u)*(1-u)**2+m[i]*h*u*(1-u)**2+P[i+1]*u*u*(3-2*u)+m[i+1]*h*u*u*(u-1);s=np.array([(r*cos(a),r*sin(a)) for a in np.linspace(0,2*pi,(6,4,4,4)[LV()])])
 with part(name,3 if name=='red' else 2):along('w',kind,s,[tuple(p) for p in C_],(1,0,0),tol=.01,least=(2,3),dens=1.2)
def mount():
 R2=.5**.5;x,y=(R2,R2,0),(-R2,R2,0)
 with part('post'):along('p','post',ring(45,45,3.4,(3,2,1,1)[LV()]) if LV()<3 else ring(45,45,0),[(0,65,172),(0,65,419)],x,tol=.01)
 f=Fr((0,65,0),x,y)
 with part('collar',2):
  Q=ring(53,53,5,(3,2,1,1)[LV()]);D=[(0,170),(0,199),(1.2,200.2),(3.6,200.2)] if LV()<1 else [(0,170),(0,200.2),(3.6,200.2)];sheet('c','post',np.array([f(*inset(Q,i).T,z) for i,z in D]),tol=.01,rows=range(len(D)),even=True,grain='u')
 with part('foot',2):
  g=Fr(body(0,-6,51.6),(1,0,0),(0,CL_,SL));plate('f','post',ring(96,84,8,(4,2,1,1)[LV()]),3.4,g,.8)
 for i,(a,b) in enumerate(((-38,-32),(38,-32),(38,32),(-38,32))):
  with part(f'fs{i}',2,share='screw'):lathe('s','steel',[(4.2,-.4),(4.2,.9),(3,2),(0,2.4)] if lod<1 else [(4.2,-.4),(3,2),(0,2.2)] if LV()<2 else [(4.2,-.4),(0,2)],g.at(a,-b,3.4),(12,16,20,40)[lod])
 for i,s in enumerate((-1,1)):
  with part(f'bolt{i}',2,share='cbolt'):
   h=Fr(np.array(f(0,s*26.5,186)),(R2*s,R2*s,0),(0,0,1)) if 0 else Fr(np.array(f(0,s*26.5,186)),(0,0,1),(R2*s,R2*s,0));lathe('b','steel',[(7.6,-.4),(7.6,1.2),(5.6,1.3),(5.6,5),(4.8,5.8),(0,5.8)] if LV()<1 else [(7.6,-.4),(5.6,1.3),(5.,5.6),(0,5.6)] if LV()<2 else [(7.,-.4),(0,5)],h,(12,16,24,40)[lod])
def model():
 housing();lens();small();mount()
 loose=lambda *q:[body(*p) for p in q]
 curl('red','red',loose((-50,112.4,-20),(-53,142,-18),(-62,166,-12),(-69,177,-30),(-60,174,-50),(-49,166,-58)),1.7)
 curl('black','black',loose((-47,112.4,-31),(-49,142,-31),(-52,160,-44),(-47,166,-64),(-36,157,-76)),1.7)
