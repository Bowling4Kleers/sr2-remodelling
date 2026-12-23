"""PS/2 plug for the keyboard and mouse cords: its shape from the mouse's finished plug, its skin from the mouse's own plug painting, once green with the mouse
sign and once violet with the keyboard sign. Reads Mouse/R1, writes only here."""
import sys,re,numpy as np,cv2 as cv
from pathlib import Path
D=Path(__file__).resolve().parent;MO=D.parents[1]/'Mouse/R1';S=.00146
def shape():
 import trimesh
 o={}
 for lod,src in enumerate((1,2,3)):
  V,T,U,M=[],[],[],[];n=0
  for g in trimesh.load(MO/f'game/Plug_LOD{src}.glb',process=False).geometry.values():
   v=np.asarray(g.vertices);v=np.stack([v[:,0],-v[:,2],v[:,1]],1)/S;u=np.asarray(g.visual.uv);f=np.asarray(g.faces);V.append(v);T.append(f+n);U.append(u[f]);M+=[('Plug','Metal','Ink').index(g.visual.material.name.split('_')[0])]*len(f);n+=len(v)
  V,T=np.vstack(V),np.vstack(T);q,i=np.unique(V.round(4),axis=0,return_inverse=True);o.update({f'{lod}_v':q,f'{lod}_t':i.reshape(-1)[T],f'{lod}_uv':np.vstack(U),f'{lod}_m':np.array(M)});print('ps2',lod,len(T),q.min(0).round(2),q.max(0).round(2))
 # furthest level: six sides, one taper, closed at both ends; the shell inside the socket cannot be seen
 n=6;th=2*np.pi*np.arange(n+1)/n-np.pi;V,T,U=[],[],[]
 for y,r in((0,6.8),(40,2.6)):V+=[(-r*np.cos(t),y,r*np.sin(t)) for t in th[:-1]]
 uv=lambda j,i:(.5+(6.8,2.6)[j]*th[i]/44,(0,40)[j]/66)
 for i in range(n):
  a,b,c,d=(0,i),(0,i+1),(1,i+1),(1,i);ix=lambda q:q[0]*n+q[1]%n
  for t in((a,b,c),(a,c,d)):T.append([ix(q) for q in t]);U.append([uv(*q) for q in t])
 V=np.array(V);cap=lambda q:((8+q[0])/44,(58+q[2])/66)
 for j,o_ in((0,1),(1,-1)):
  for i in range(1,n-1):t=[j*n,j*n+i,j*n+i+1][::o_];T.append(t);U.append([cap(V[q]) for q in t])
 T=np.array(T);c=V.mean(0);bad=np.einsum('ij,ij->i',np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),V[T].mean(1)-c)<0;T[bad]=T[bad][:,::-1];U=np.array(U);U[bad]=U[bad][:,::-1];o.update({'3_v':V,'3_t':T,'3_uv':U,'3_m':np.zeros(len(T),int)});print('ps2 far',len(T),bad.sum())
 np.savez_compressed(D/'art/ps2.npz',**o)
def skin():
 src=(MO/'paint.py').read_text(encoding='utf8');got={}
 def run(swap,key):
  s=src
  for a,b in swap:
   if a not in s:raise SystemExit('mouse painting changed: '+a)
   s=s.replace(a,b)
  sys.path.insert(0,str(MO));g={'__name__':'ps2','__file__':str(MO/'paint.py')};exec(compile(s,'mouse paint','exec'),g)
  g['write_set']=lambda root,name,c,r,m,h,ao,depth=2.5,levels=4,slope=None:got.__setitem__((key,Path(root).name=='Clean'),[np.asarray(a,'f') if a.shape[:2]==h.shape else a for a in(c,r,h,np.broadcast_to(ao,h.shape),slope)]);g['plug']()
 run([],'green')
 i=src.index('def plug():');j=src.index('JOB=dict(');old=src[i:j];new=old
 for a,b in(('[40,172,136]','[122,104,160]'),('[96,150,124]','[132,122,146]'),('[42,112,86]','[84,70,112]'),('[56,64,49]','[62,56,54]'),('[142,140,122]','[146,140,132]'),('symbols/mouse.png','symbols/keyboard.png'),('t=round(6.6*k)','t=round(3.*k)'),('np.ones((7,7))','np.ones((5,5))')):
  if a not in new:raise SystemExit('mouse painting changed: '+a)
  new=new.replace(a,b)
 run([(old,new)],'violet')
 for clean in(True,False):
  A,B=got['green',clean],got['violet',clean];half=lambda a:cv.resize(np.asarray(a,'f'),(a.shape[1]//2,a.shape[0]//2),interpolation=cv.INTER_AREA);c,r,h,ao,sl=[np.concatenate([half(a),half(b)],1) for a,b in zip(A,B)]
  sys.modules.pop('pbr',None);sys.path.insert(0,str(D));from pbr import write_set;write_set(D/'Clean' if clean else D,'Ps2',c,r,0*r,h,ao,2.4,slope=sl)
if __name__=='__main__':
 shape()
 if 'shape' not in sys.argv:skin();print('Painted Ps2')
