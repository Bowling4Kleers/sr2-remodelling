"""Approval marks lifted from library photo mouse-ibm-ms34-label (flattened, ink separated). No mark is drawn by hand."""
import cv2 as cv,numpy as np,json
from pathlib import Path
D=Path(__file__).resolve().parent;L=Path.home()/'Desktop/coding brah/PrisonNext/Library'
r=[p for p in json.loads((L/'photos.json').read_text(encoding='utf8')) if p['id']=='mouse-ibm-ms34-label'][0];a=cv.imread(str(L/r['file']))
W,H=2400,1560
q=np.float32([(138,62),(1158,64),(1240,772),(42,776)])+np.float32([160,266]);M=cv.getPerspectiveTransform(q,np.float32([(0,0),(W,0),(W,H),(0,H)]));a=cv.warpPerspective(a,M,(W,H),flags=cv.INTER_CUBIC)
g=cv.cvtColor(a,cv.COLOR_BGR2GRAY).astype('f');bg=cv.GaussianBlur(cv.dilate(g,np.ones((151,151))),(0,0),50);ink=np.clip((.70-g/bg)/.30,0,1)
(D/'refs').mkdir(exist_ok=True);cv.imwrite(str(D/'refs/marks_flat.png'),a);cv.imwrite(str(D/'refs/marks_ink.png'),255-np.uint8(ink*255))
to=lambda x,y:cv.perspectiveTransform(np.float32([[[x+160,y+266]]]),M)[0,0]
out={}
for k,(x0,y0,x1,y1) in dict(gs=(145,396,308,518),ul=(320,392,614,502),ce=(608,334,806,482),tick=(674,224,776,316),vci=(938,228,1068,312)).items():
 p=np.array([to(x,y) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]);l,t=np.maximum(p.min(0),0).astype(int);r_,b=p.max(0).astype(int);m=ink[t:b,l:r_].copy();n,lab,st,_=cv.connectedComponentsWithStats((m>.35).astype(np.uint8),connectivity=8)
 # keep the mark itself: drop slivers of neighbours that touch the crop border
 for i in range(1,n):
  x,y,w,h,s=st[i]
  if s<60 or (x==0 or y==0 or x+w==m.shape[1] or y+h==m.shape[0]) and s<.25*st[1:,4].max():m[lab==i]=0
 if k=='ul':m[:int(.5*m.shape[0]),:int(.21*m.shape[1])]=0 # 'SH' beside it is a factory code, not part of the mark
 ys,xs=np.nonzero(m>.3);m=m[ys.min():ys.max()+1,xs.min():xs.max()+1];out[k]=m;print(k,m.shape)
# NOM and PCT marks: printed on the rating label in library photo crt-m780-14, straightened and enlarged
r=[p for p in json.loads((L/'photos.json').read_text(encoding='utf8')) if p['id']=='crt-m780-14'][0];a=cv.imread(str(L/r['file']))
for k,(x0,y0,x1,y1) in dict(nom=(884,342,978,414),pct=(732,424,812,481)).items():
 c=(float((x0+x1)/2),float((y0+y1)/2));s=8;M=cv.getRotationMatrix2D(c,-1.5,s);M[:,2]+=[(x1-x0)*s/2-c[0],(y1-y0)*s/2-c[1]];b=cv.warpAffine(a,M,((x1-x0)*s,(y1-y0)*s),flags=cv.INTER_CUBIC);g=cv.cvtColor(b,cv.COLOR_BGR2GRAY).astype('f');lo,hi=np.percentile(g,2),np.percentile(g,85);m=np.clip((hi-g)/(hi-lo)*1.15-.08,0,1)
 n,lab,st,_=cv.connectedComponentsWithStats((m>.4).astype(np.uint8),connectivity=8)
 for i in range(1,n):
  x,y,w,h,sz=st[i]
  if sz<300 or ((x==0 or y==0 or x+w==m.shape[1] or y+h==m.shape[0]) and sz<.2*st[1:,4].max()):m[lab==i]=0
 ys,xs=np.nonzero(m>.4);out[k]=m[ys.min():ys.max()+1,xs.min():xs.max()+1];print(k,out[k].shape)
# MIC mark: raised outline traced point by point over library photo mouse-ms69-dell-under (pixels of that photo)
UP=[(399,765),(405,759),(425,747),(445,739),(455,735),(475,732),(495,734),(505,737),(515,745),(519,753),(517,762),(512,769),(505,775),(502,777),(504,770),(507,762),(503,756),(495,751),(485,749),(470,748),(455,751),(435,756),(427,761),(420,767),(415,768),(402,767)]
LOW=[(420,771),(416,779),(416,785),(419,792),(425,795),(435,797.5),(450,798.5),(465,797),(480,793),(495,787),(503,780),(505,779.5),(525,780.5),(518,787),(510,793),(495,802),(480,808),(465,812),(448,815),(430,814),(415,811),(409,807),(405,800),(404,790),(407,782),(412,775),(416,771)]
s=8;m=np.zeros((92*s,138*s),np.uint8)
def soft(p):
 p=np.array(p,float)
 for _ in range(2):
  o=[]
  for i in range(len(p)):
   u,v,w=p[i-1],p[i],p[(i+1)%len(p)];a,b=u-v,w-v;c=a@b/(np.hypot(*a)*np.hypot(*b)+1e-9)
   o+=[v] if c>-.35 else [v+.25*a,v+.25*b] # tips stay sharp
  p=np.array(o)
 return p
UP,LOW=soft(UP),soft(LOW)
for p in(UP,LOW):cv.polylines(m,[np.int32((np.array(p)-[394,727])*s*16)],True,255,round(2.2*s),cv.LINE_AA,4)
from PIL import Image,ImageDraw,ImageFont
im=Image.fromarray(m);d=ImageDraw.Draw(im);F=ImageFont.truetype('C:/Windows/Fonts/arialbi.ttf',round(16*1.39*s))
for ch,x in(('M',435),('I',458),('C',468)):d.text(((x-394)*s,(781-727)*s),ch,255,F,anchor='ls')
m=np.asarray(im).astype('f')/255;ys,xs=np.nonzero(m>.4);out['mic']=m[ys.min():ys.max()+1,xs.min():xs.max()+1]
np.savez(D/'art/marks.npz',**out)
h=max(m.shape[0] for m in out.values());cv.imwrite(str(D/'refs/marks_cut.png'),255-np.uint8(255*np.hstack([np.pad(m,((0,h-m.shape[0]),(10,30))) for m in out.values()])))
