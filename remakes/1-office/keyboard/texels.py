"""Turn the chart layout into images: where on the object each texel sits, which chart it belongs to, and how enclosed it is."""
import cv2 as cv,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent
def rasterise(mat,n):
 z=np.load(D/'art/texels.npz',allow_pickle=False);names=[str(a) for a in z['names']];ch=z['chart'];ok=np.array([c>=0 and names[c].startswith(mat+'|') for c in ch]);uv=z['uv'][ok].astype('d');p=z['p'][ok];no=z['n'][ok];ch=ch[ok]
 P=np.zeros((n,n,3),'f');N=np.zeros((n,n,3),'f');C=np.full((n,n),-1,np.int32);q=np.dstack([uv[...,0]*n-.5,(1-uv[...,1])*n-.5])
 for t in range(len(q)):
  a,b,c=q[t];x0,y0=np.maximum(np.floor(q[t].min(0)).astype(int),0);x1,y1=np.minimum(np.ceil(q[t].max(0)).astype(int)+1,n);d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
  if abs(d)<1e-9:continue
  Y,X=np.mgrid[y0:y1,x0:x1];w0=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d;w1=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d;w2=1-w0-w1;m=(w0>-.001)&(w1>-.001)&(w2>-.001)
  if not m.any():continue
  W=np.stack([w0[m],w1[m],w2[m]],1).astype('f');P[y0:y1,x0:x1][m]=W@p[t];N[y0:y1,x0:x1][m]=W@no[t];C[y0:y1,x0:x1][m]=ch[t]
 # gutters and gaps repeat the nearest painted texel
 _,near=cv.distanceTransformWithLabels(np.uint8(C<0),cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL);yy,xx=np.nonzero(C>=0);look=np.zeros(near.max()+1,np.int64);look[near[yy,xx]]=yy*n+xx;idx=look[near]
 np.savez(D/f'art/raster_{mat}.npz',P=P.astype(np.float32),N=np.float16(N),C=C,idx=idx,names=np.array(names))
 np.save(D/f'art/{mat}_on.npy',C>=0) # where the sheet really is painted, for unpainted_check
 print(mat,'covered',round(float((C>=0).mean()),3),flush=True)
if __name__=='__main__':
 for m in('Case','Keys'):rasterise(m,4096)
 for m in('Putty','Rubber','Grip','Cord','Brass','Ink','Lens'):np.save(D/f'art/{m}_on.npy',np.ones((256,256),bool)) # tiling sets are painted all over
