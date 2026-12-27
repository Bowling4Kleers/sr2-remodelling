t=open('C:/- CLAUDE WORK/ref/ward5/trace.txt').read()
import numpy as np
v={};exec(t,v)
def soft(L,n,k):
 "Closed outline rounded over and laid out again with n even steps."
 L=np.array(L,float);Q=np.vstack([L,L[:1]]);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];u=np.linspace(0,d[-1],400,endpoint=False);P=np.stack([np.interp(u,d,Q[:,i]) for i in(0,1)],1);A=P.mean(0);w=np.exp(-(np.fft.fftfreq(400)*400/k)**2);S=np.real(np.fft.ifft(np.fft.fft(P,axis=0)*w[:,None],axis=0));area=lambda P:abs((P[:,0]*np.roll(P[:,1],1)-P[:,1]*np.roll(P[:,0],1)).sum());S=A+(S-A)*(area(P)/area(S))**.5
 I=np.round(np.linspace(0,400,n,endpoint=False)).astype(int);return [[round(float(x),1),round(float(y),1)] for x,y in S[I]]
C={k:soft(L,{'c':44,'r':len(L),'s':8}[k[0]],{'c':13,'r':5,'s':3}[k[0]]) for k,L in v['CLOTS'].items()}
t='WASH='+repr(np.array(v['WASH']).tolist())+'\nCLOTS='+repr(C)+'\n'
s='''"""Ward: dried blood pool on a counter or floor. Millimetres, z 0 is the surface it lies on; x, y as in the game's 1445 by 1330 sheet, seen from above.
Outlines traced from the game's own picture: a wide thin film of serum, one big clot, nine round ones. Built after the drying pools of Laan et al.: clots with a raised rim and cracks, curled flakes, a dark drying line round the film."""
exec(compile((K/"steel_file.py").read_text(encoding="utf8"),"steel_file.py","exec"))
'''+t+'''PIECE=2000.
def inward(L,d):
 "Closed outline moved inward by d, corners softened."
 a=L-np.roll(L,1,0);b=np.roll(L,-1,0)-L;n=lambda v:np.stack([-v[:,1],v[:,0]],1)/np.maximum(np.linalg.norm(v,axis=1),1e-6)[:,None];m=n(a)+n(b);m/=np.maximum((m*m).sum(1)/2,.6)[:,None];return L+m*d
def pick(L,k):
 "Places of the k corners that tell most about the outline."
 I=list(range(len(L)))
 while len(I)>k:
  V=L[I][:,:2];a,b=np.roll(V,1,0),np.roll(V,-1,0);I.pop(int(np.abs((V[:,0]-a[:,0])*(b[:,1]-a[:,1])-(V[:,1]-a[:,1])*(b[:,0]-a[:,0])).argmin()))
 return np.array(I)
def wash():
 W=np.array(WASH);c=W.mean(0);W=c+(W-c)*(1+14/np.maximum(np.linalg.norm(W-c,axis=1),1)[:,None]) # the picture fades out inside this edge
 h=cv_hull(W);h=h[pick(h,(56,38,24,12)[lod])]
 with part('wash',face=(0,0,1)):poly('w','film',np.column_stack([h,np.full(len(h),.15)]),h,dens=1.)
def cv_hull(W):
 "Outline without its narrow bays, so that few triangles hold it."
 P=[tuple(p) for p in W];ch=True
 while ch:
  ch=False;V=np.array(P);n=len(P)
  for i in range(n):
   a,b,c=V[i-1],V[i],V[(i+1)%n];k=(b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])
   if k<0 and np.linalg.norm(c-a)<170:P.pop(i);ch=True;break
 return np.array(P)
def clot(nm,L,H,w):
 n=len(L);big=nm=='core';k=np.arange(n) if lod<1 else pick(L,(16 if big else int(n*.54),6 if big else 4,4)[lod-1])
 if lod and nm.startswith('small') or lod>2 and not big:return
 rows=[(L,.0),(inward(L,w),H)];P=np.array([np.column_stack([q,np.full(n,z)]) for q,z in rows]);P=np.concatenate([P,P[:,:1]],1);c=np.r_[k,n] if k[0]==0 else np.r_[k,k[0]]
 with part('clot_'+nm if nm!='core' else 'core',3 if big else 2 if nm[0]=='r' else 0,face=(0,0,1)):
  if lod>2: # one bent face, so that it still stands up from the side
   q=P[0][k].copy();q[:,2]=(.05,1.6,.05,1.6);poly('top','clot',q,q[:,:2],mat='Clot',dens=1.);return
  if lod<2 or big:sheet('rim','clot',P,rows=(0,1),cols=c,flat=P[...,:2],mat='Clot',dens=1.)
  poly('top','clot',P[1][k],P[1][k][:,:2],mat='Clot',dens=1.)
def flakes():
 "Pieces of the crust at the rim of the big clot that dried, shrank and stood up."
 if lod:return
 L=np.array(CLOTS['core']);n=len(L);R=inward(L,3.2)
 for i,(j,t,l,w,h) in enumerate(((3,.3,19.,13.,3.4),(5,-.25,15.,11.,2.6),(12,.2,17.,10.,2.9),(30,-.3,14.,12.,2.4))):
  o=L[j]-R[j];a=np.arctan2(o[1],o[0])+t;x,y=R[j]+(L[(j+1)%n]-L[j])*.3
  c,s=np.cos(a),np.sin(a);G=np.array([[(-.5,-.30,0),(-.40,.46,0)],[(-.02,-.5,.22),(.12,.5,.3)],[(.5,-.12,1.),(.36,.40,.75)]]);u,v=G[...,0]*l,G[...,1]*w;P=np.stack([x+c*u-s*v,y+s*u+c*v,.62+G[...,2]*h],-1)
  with part(f'flake{i}',0):
   sheet('o','clot',P,rows=(0,1,2),cols=(0,1),mat='Clot',dens=1.25);sheet('u','back',(P-[0,0,.3])[:,::-1],rows=(0,1,2),cols=(0,1),mat='Clot',dens=1.)
def model():
 wash();[clot(k,np.array(v),(.6 if k=='core' else .55 if k[0]=='r' else .4),(4. if k=='core' else 3. if k[0]=='r' else 2.2)) for k,v in CLOTS.items()];flakes()
'''
open('shape.py','w',encoding='utf8').write(s)
import json
m=json.load(open('../../Envelope/R1/model.json'));m.update(name='BloodDecal',sheets={'Film':2048,'Clot':2048},clear=['Film'],plan=m['plan'].replace('/envelope/','/blood-decal/'))
m['views']=dict(front=[[-.4,-1,.9],[-.05,.04,0],1.25,1300,1100],top=[[0,-.02,1],[-.05,.04,0],1.12,1200,1200],core=[[-.3,-1,.8],[-.04,-.04,0],.42,1300,1000],low=[[.5,1,.35],[.06,.03,0],.16,1300,900],rim=[[.6,.8,.7],[.1,.08,0],.34,1300,1000],edge=[[.5,-.8,.9],[-.34,-.2,0],.34,1300,1000])
json.dump(m,open('model.json','w'),indent=1)
json.dump(dict(finish={'Film':{'is':'smooth','why':'serum dries to a thin glossy skin'},'Clot':{'is':'textured','why':'cracked, wrinkled crust of dried clots'}},prints=[],far=[dict(at=[round(float(np.mean([p[0] for p in L]))/1000,4),round(float(np.mean([p[1] for p in L]))/1000,4),.0004],within=round(float(np.linalg.norm(np.array(L)-np.mean(L,0),axis=1).max())/1000+.004,3),why='this clot is also painted on the clear film below, which this check looks through') for k,L in C.items() if k!='core']+[dict(at=[.073,-.073,.0008],within=.02,why='one shallow corner of the core is cut straight at the farthest level; the dark rim painted on the film below still shows it')],hollow=[dict(at=[-.06,.02,0],within=.9,why='a dried film has no underside of its own: it is stuck to the surface it lies on')],plugged=[],away=[dict(side='bottom',why='It lies on a counter or floor: nobody sees it from below.')],facets=[],cushions=[],unpadded={},not_padded=[],loose=[],unseen={'clot_round':'from so far a dark dot, and the film below carries it painted','clot_small':'too thin to see from there; the film below carries the same clots painted','flake':'two millimetres high, gone into one pixel; the film below shows the dark crust'}),open('fit.json','w'),indent=1)
