import sys,glob
from pathlib import Path
sys.path.insert(0,str(Path.home()/'.codex/skills/remaster-game-prop/scripts'))
import numpy as np,cv2 as cv,fit_check as f
A=f.load(glob.glob('game/*_LOD0.glb')[0])['T']
for l in map(int,sys.argv[1:]):
 B=f.load(glob.glob(f'game/*_LOD{l}.glb')[0])['T'];e,d=f.drift(A,B);diag=np.linalg.norm(np.ptp(A.reshape(-1,3),axis=0));step=diag/400;u,w,n=f.axes(d);P=np.concatenate([A.reshape(-1,3),B.reshape(-1,3)]);q=np.stack([P@u,P@w],-1);lo=q.min(0)-6*step;W,H=(np.ceil((q.max(0)-lo)/step)+6).astype(int);a,b=[f.outline(T,d,step,lo,(H,W)) for T in(A,B)]
 for nm,x,y in(('lost',a,b),('added',b,a)):
  g=cv.distanceTransform(1-y,cv.DIST_L2,5)*(x>0);i=np.unravel_index(g.argmax(),g.shape);p=lo+np.array([i[1],i[0]])*step;print(l,d,nm,round(float(g.max()*step/diag*100),1),'% at',np.round((p[0]*u+p[1]*w)*1000))
