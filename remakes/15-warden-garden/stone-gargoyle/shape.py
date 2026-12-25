# Winged stone beast on its paw block. The figure is modelled in clay by sculpt.py (own swept volumes, measured on the old one), cook.py lays it out
# and levels.py makes the farther levels; horns.py roots claws and teeth. All of it ends in statue.npz, which this file builds. Shape 1
_z=np.load(D/'statue.npz');_q=tuple(_z.files);STATUE={k:_z[k] for k in _q}
def body(name,key):
 "One closed skin made of texture pieces; far levels keep a part of the same corners."
 l=str(lod) if lod else '';W3=STATUE[key+'V'].astype(float);f3,p3,t3=(STATUE[key+q+l] for q in 'FLT');near=STATUE[key+'L'],STATUE[key+'T']
 if lod>2 and key=='beast':W3=W3-(W3[:,1:2]<-250)*(W3[:,2:]<285)*np.array([[0,0,30.]]) # the coarse paws still rest on the block
 with part(name,3):
  for i in np.unique(p3):
   g=p3==i;w,h=near[1][near[0]==i].reshape(-1,2).max(0);k=island(f'p{i}',w,h,'stone','u',1.,M0);c,j=np.unique(f3[g].ravel(),return_inverse=True);uv=np.zeros((len(c),2));uv[j.ravel()]=t3[g].reshape(-1,2);add(W3[c],j.reshape(-1,3).tolist(),uv.tolist(),k)
def horn(name,v,small):
 "Bent spike on a stone root."
 o,e,b=v[:3],v[3:6],v[6:9];L,r=v[9:];s=unit(np.cross(e,(1,0,0) if abs(e[0])<.6 else (0,0,1)));u=np.cross(e,s);a=np.linspace(0,2*pi,25);R=[]
 for t in(0,.35,.7,1.):R.append(o+e*L*t+b*t*t+r*(1-t)**.7*(np.cos(a)[:,None]*s+np.sin(a)[:,None]*u))
 R[0]=R[0]-e*(0,7,16)[lod];k=(3 if small else 2,6,8)[lod];rr=([0,2,3],[0,3] if small else [0,2,3],[0,3])[lod]
 with part(name,2):sheet('side','horn',np.array(R),tol=.001,rows=rr,cols=list(range(0,25,k)),even=True);poly('root','horn',R[0][:-1:k],r*np.stack([np.cos(a),np.sin(a)],1)[:-1:k],dens=.4)
def model():
 body('beast','beast');body('block','block')
 if lod<3:
  for n,v in zip(STATUE['names'],STATUE['horns'].astype(float)):horn(str(n),v,str(n).startswith('tooth'))
