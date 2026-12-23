"""One frame and one texture layout for every cord, shared by the mesh and the paint so wear lands where it belongs."""
import json,numpy as np
from pathlib import Path
R=json.loads((Path(__file__).resolve().parent/'routes.json').read_text())
KINDS=('video','monitor_power','pc_power')
kinds=lambda b:KINDS+tuple(k for k in('strip','keyboard','mouse') if k in R[b]) # the guard desk adds the power strip's own cord; ps2route.py lays the last two
RUN=.78;TW,TH=4096,2048;PITCH,USE=84,76 # metres of cord per strip, atlas size, strip height and used rows
tall=lambda k:{'strip':2,'keyboard':.5,'mouse':.5}.get(k,1) # the strip's cord is half as thick again, so it gets a taller strip; keyboard and mouse cords are half as thick
use=lambda k:int(tall(k)*PITCH)-(PITCH-USE)
def frames(p):
 p=np.asarray(p,float);d=np.diff(p,axis=0);l=np.linalg.norm(d,axis=1);d/=l[:,None];t=np.vstack([d[:1],d[1:]+d[:-1],d[-1:]]);t/=np.linalg.norm(t,axis=1)[:,None]
 a=np.cross(t[0],(0,0,1.) if abs(t[0][2])<.9 else (1.,0,0));A=[a/np.linalg.norm(a)]
 for k in t[1:]:a=A[-1]-k*(A[-1]@k);A.append(a/np.linalg.norm(a))
 A=np.array(A);return p,np.r_[0,np.cumsum(l)],t,A,np.cross(t,A)
def strips(b):
 """First strip row of each cord."""
 out={};n=0
 for k in kinds(b):out[k]=n;n+=tall(k)*int(np.ceil(frames(R[b][k]['points'])[1][-1]/RUN))
 assert n*PITCH<=TH,n;return out,int(np.ceil(n))
def thin(p,off,turn):
 """Rings to keep. They follow the bends: a ring is dropped wherever the straight line between its neighbours stays within off metres of the
 real path, and no step turns more than turn degrees. Straight runs end up with almost none. Strip borders are always kept."""
 p,s,t,A,B=frames(p);cuts=np.arange(RUN,s[-1]-1e-4,RUN);marks=[int(np.argmin(abs(s-c))) for c in cuts]
 def split(a,b):
  if b-a<2:return []
  u=p[b]-p[a];u=u/np.linalg.norm(u);d=p[a+1:b]-p[a];e=np.linalg.norm(d-(d@u)[:,None]*u,axis=1);k=a+1+int(e.argmax())
  if e.max()<=off:
   if np.degrees(np.arccos(np.clip(t[a]@t[b],-1,1)))<=turn:return []
   k=(a+b)//2
  return split(a,k)+[k]+split(k,b)
 ends=[0,*marks,len(p)-1];keep=[0]
 for a,b in zip(ends,ends[1:]):keep+=split(a,b)+[b]
 return p,s,t,A,B,keep,marks
def held(b):
 """The moulded core keeps the cable straight inside it. The cable eases back to its own path just past the necks; both ends stay put."""
 p,s,_,_,_=frames(R[b]['video']['points']);_,c,m,d=core(b);w=np.clip((.085-abs(s-c))/(.085-.030),0,1);w=(w*w*(3-2*w))*np.clip((s-.006)/.018,0,1)
 R[b]['video']['points']=(p*(1-w[:,None])+(m+d*(s-c)[:,None])*w[:,None]).tolist()
def core(b):
 """The moulded ferrite: close behind the monitor, on the straightest stretch that hangs clear of the desk (photo crt-m780-17). Centre and direction."""
 p,s,_,_,_=frames(R[b]['video']['points']);desk=R[b]['frames']['monitor']['p'][2];best=None
 for c in np.arange(.070,.112,.002):
  k=(s>c-.030)&(s<c+.030);q=p[k];m=q.mean(0);d=np.linalg.svd(q-m)[2][0];d=d*np.sign((q[-1]-q[0])@d);e=np.linalg.norm((q-m)-((q-m)@d)[:,None]*d,axis=1).max()
  if m[2]-abs(d[2])*.03-.0135>desk and (best is None or e<best[0]):best=(e,c,m,d)
 return best
def eased(p,n=12):
 """The settled route has small kinks from its contacts. A real jacket is too stiff for those, so they are rounded; both ends stay as they are."""
 p=np.asarray(p,float).copy();w=np.clip((np.minimum(np.arange(len(p)),np.arange(len(p))[::-1])-2)/4,0,1)[1:-1,None]*.5
 for _ in range(n):
  for f in (1,-1.02):p[1:-1]+=f*w*(.5*(p[2:]+p[:-2])-p[1:-1]) # out and back again, so bends keep their size
 u=np.linalg.norm(np.diff(p,axis=0),axis=1);t=np.vstack([p[1]-p[0],(p[2:]-p[:-2]),p[-1]-p[-2]]);t/=np.linalg.norm(t,axis=1)[:,None];out=[p[:1]]
 for i in range(len(p)-1): # three short steps instead of one, along a smooth curve through the points
  x=np.array([1/3,2/3,1.])[:,None];m=u[i];out.append((2*x**3-3*x**2+1)*p[i]+(x**3-2*x**2+x)*m*t[i]+(3*x**2-2*x**3)*p[i+1]+(x**3-x**2)*m*t[i+1])
 return np.concatenate(out)
for b in R:
 for k in kinds(b):q=eased(R[b][k]['points']);MOVED=max(globals().get('MOVED',0),float(np.linalg.norm(q[::3]-np.array(R[b][k]['points']),axis=1).max()));R[b][k]['points']=q.tolist()
raw={b:R[b]['video']['points'] for b in R}
for b in R:held(b)
if __name__=='__main__':
 for b in R:
  a,c=np.array(raw[b]),np.array(R[b]['video']['points']);p,s,t,_,_=frames(c);l=np.diff(s);g=np.arccos(np.clip((t[1:]*t[:-1]).sum(1),-1,1));print(b,core(b)[:2],'moved up to %.1f mm, ends %.4f %.4f, tightest bend %.0f mm (was %.0f), lowest over desk %.1f mm'%(1000*np.linalg.norm(a-c,axis=1).max(),*np.linalg.norm(a-c,axis=1)[[0,-1]],1000*(l/np.maximum(g,1e-6))[:60].min(),1000*(lambda q:(np.diff(q[1])/np.maximum(np.arccos(np.clip((q[2][1:]*q[2][:-1]).sum(1),-1,1)),1e-6))[:60].min())(frames(a)),1000*(c[:14,2].min()-R[b]['frames']['monitor']['p'][2])))
