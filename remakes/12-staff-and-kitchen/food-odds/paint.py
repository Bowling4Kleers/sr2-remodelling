"""Soda can: near-black printed aluminium with the game's REAL HIGH SODA POP artwork twice and its nutrition panel, redrawn sharp from the old 128 pixel picture; bare aluminium ends. Light rubbing at the shoulders, fine scratches, a few shallow dents. See guide/paint.md."""
from painter import *
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFilter
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+256)%510),np.float32((v*2+256)%510),cv.INTER_LINEAR)
def grain(p,seed,mm):
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.7));return np.stack([-gx,gy],-1)*p.s
# ---- artwork, in the pixels of the old print laid out flat: 1130 round the can, 696 high, drawn Z times larger
WW,HH,Z=1130,696,4
def letter(ch,x0,x1,tl,tr,bl,br):
 "One heavy letter stretched into a leaning box, so a word gets the arched top of the old one. Mask of the first logo's field."
 F=font('impact.ttf',700);b=F.getbbox(ch,stroke_width=5);g=Image.new('L',(b[2]-b[0],b[3]-b[1]),0);ImageDraw.Draw(g).text((-b[0],-b[1]),ch,fill=255,font=F,stroke_width=5);g=np.asarray(g);h,w=g.shape
 M=cv.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32([[x0,tl],[x1,tr],[x1,br],[x0,bl]])*Z);return cv.warpPerspective(g,M,(430*Z,HH*Z),flags=cv.INTER_AREA).astype('f')/255
WORDS=[[('R',74,150,106,84,188,181),('E',155,209,78,68,180,175),('A',217,290,66,74,174,178),('L',298,343,78,92,178,187)],
[('H',60,126,230,207,318,307),('I',134,176,204,196,306,302),('G',184,264,194,196,301,302),('H',272,362,198,228,303,318)],
[('S',86,134,382,374,443,445),('O',142,189,373,371,446,447),('D',198,253,371,373,447,446),('A',262,327,374,385,446,441)],
[('P',118,177,476,472,546,549),('O',185,241,471,471,551,551),('P',249,305,472,478,550,545)]]
@lru_cache(1)
def logo():
 "Color and cover of one logo."
 w,h=430*Z,HH*Z;yy,xx=np.mgrid[0:h,0:w].astype('f');xx/=Z;yy/=Z
 def blob(L):
  im=Image.new('L',(w,h),0);d=ImageDraw.Draw(im)
  for x,y,a,b in L:d.ellipse([(x-a)*Z,(y-b)*Z,(x+a)*Z,(y+b)*Z],fill=255)
  return cv.GaussianBlur(np.asarray(im,'f')/255,(0,0),1.2)
 body=np.maximum(blob([(102,121,97,78),(200,125,120,70),(348,157,54,64),(82,283,56,72),(205,270,130,85),(318,285,58,100),(300,340,72,50),(92,405,50,56),(200,405,110,70),(286,410,46,62),(108,500,53,57),(200,500,100,65),(280,500,38,56),(155,600,49,58),(214,592,60,48),(140,560,46,42),(250,560,42,34),(118,350,60,34),(262,204,80,26)]),0)
 k=np.ones((3,3),'u1');fat=lambda m,mm:np.clip(cv.dilate(m,cv.getStructuringElement(cv.MORPH_ELLIPSE,(int(2*mm*Z)+1,)*2)),0,1)
 c=np.broadcast_to(np.array((58,56,55),'f'),(h,w,3)).copy();cover=fat(body,3.2);put=lambda c,m,t:mix(c,m,t)
 c=put(c,body,(174,40,44));c=c*(1-.20*step(yy+.0*xx,150,640)*0)[...,None]
 inner=cv.erode(body,cv.getStructuringElement(cv.MORPH_ELLIPSE,(int(13*Z),)*2));c=put(c,.25*(1-cv.GaussianBlur(inner,(0,0),3*Z))*body,(112,18,26)) # rounded edge
 pink=blob([(108,122,76,54)]);q=pink*step(xx,190,60);c=put(c,q*.95,(226,136,132));c=put(c,blob([(74,96,13,17)])*.6,(247,208,202))
 blue=blob([(346,160,33,38)]);c=put(c,blue,(110,138,190));c=put(c,blob([(300,196,60,16)]),(76,90,128))
 for L,t in(([(133,318,52,21)],(74,238,112)),([(243,338,35,27),(285,335,46,34),(310,340,32,26)],(172,96,240)),([(228,460,26,15),(262,459,34,16)],(214,205,28)),([(160,563,33,21)],(28,18,148)),([(160,616,24,20)],(18,12,82)),([(219,597,24,19)],(128,140,10))):
  m=blob(L);x,y,a,b=L[0];c=put(c,fat(m,2.),(74,20,24));c=put(c,m,t);c=put(c,.42*blob([(x-.32*a,y+(.42 if y<350 or 440<y<480 else -.42)*b,.30*a,.20*b)]),(255,255,255))
 for i,wd in enumerate(WORDS):
  M=[letter(*l) for l in wd];m=np.max(M,0);y0=min(min(l[3:5]) for l in wd);y1=max(max(l[5:7]) for l in wd)
  sh=np.zeros_like(m)
  for s in range(0,7):sh=np.maximum(sh,cv.warpAffine(fat(m,4.6),np.float32([[1,0,s*.55*Z],[0,1,s*.9*Z]]),(w,h))) # solid shadow down to the right
  c=put(c,sh,(40,33,37));cover=np.maximum(cover,sh);g=np.clip((yy-y0)/(y1-y0),0,1)[...,None];hi,lo=((236,240,255),(196,204,240)) if i==2 else ((222,226,255),(150,142,240));f=np.array(hi,'f')*(1-g)+np.array(lo,'f')*g;c=c*(1-m[...,None])+f*m[...,None]
  e=np.clip(m-cv.warpAffine(m,np.float32([[1,0,1.6*Z],[0,1,1.8*Z]]),(w,h)),0,1);c=put(c,.55*e,(255,255,255)) # bright upper left edge
 return c,cover
@lru_cache(1)
def facts():
 "Nutrition panel in the layout of the old picture. Figures agree with a 32 oz can of sweet soda."
 w,h=206*Z,560*Z;im=Image.new('L',(w,h),0);d=ImageDraw.Draw(im);q=Z
 def t(s,x,y,size,bold=True,right=False,wide=None):
  F=font('arialbd.ttf' if bold else 'arial.ttf',int(size*q));l=d.textlength(s,font=F)
  assert l<=(202-x)*q or right,(s,l/q);d.text((x*q-(l if right else 0),y*q),s,fill=255,font=F);return x+l/q
 def bar(y,a):d.rectangle([2*q,y*q,202*q,(y+a)*q-1],fill=255)
 F=font('ariblk.ttf',200);s='Nutrition Facts';b=F.getbbox(s);g=Image.new('L',(b[2]-b[0],b[3]-b[1]),0);ImageDraw.Draw(g).text((-b[0],-b[1]),s,fill=255,font=F);im.paste(g.resize((198*q,22*q),Image.LANCZOS),(3*q,2*q))
 t('Serving Size 8 fl oz (240 mL)',3,28,12.6,False);t('Servings Per Container 4',3,43,12.6,False);bar(61,9)
 t('Amount Per Serving',3,73,11.5);bar(88.5,1.2);t('Calories 110',3,91,15);t('Calories from Fat 0',201,93.5,11.5,False,True);bar(111,5);t('% Daily Value*',201,118,11.5,True,True)
 y=133
 for bold,s,a,v,ind in((1,'Total Fat ','0g','0%',0),(0,'Saturated Fat ','0g','0%',12),(1,'Cholesterol ','0mg','0%',0),(1,'Sodium ','35mg','1%',0),(1,'Total Carbohydrate ','27g','9%',0),(0,'Dietary Fiber ','0g','0%',12),(0,'Sugars ','27g','',12)):
  bar(y-1.5,1.1);x=t(s,3+ind,y+1,13,bool(bold));t(a,x,y+1,13,False)
  if v:t(v,201,y+1,13,True,True)
  y+=19.2
 bar(y-1.5,1.1);x=t('Protein ',3,y+1,13);t('0g',x,y+1,13,False);y+=20;bar(y,9);y+=13
 t('Vitamin A 0%',3,y,12,False);t('Vitamin C 0%',201,y,12,False,True);y+=17;bar(y-1,1.1);t('Calcium 0%',3,y+1,12,False);t('Iron 0%',201,y+1,12,False,True);y+=19;bar(y-1,1.1)
 for s in('* Percent Daily Values are based on','a 2,000 calorie diet. Your daily values','may be higher or lower depending on','your calorie needs:'):t(s,3,y+1,10.4,False);y+=12.4
 y+=5;t('Calories:',72,y,10.4,False);t('2,000',150,y,10.4,False,True);t('2,500',201,y,10.4,False,True);y+=14;bar(y-1,1.1)
 for a,b,c1,c2 in(('Total Fat','Less than','65g','80g'),('Sat Fat','Less than','20g','25g'),('Cholesterol','Less than','300mg','300mg'),('Sodium','Less than','2,400mg','2,400mg'),('Total Carbohydrate','','300g','375g'),('Dietary Fiber','','25g','30g')):
  t(a,3,y,10.2,False);t(b,68,y,10.2,False) if b else None;t(c1,157,y,10.2,False,True);t(c2,201,y,10.2,False,True);y+=12.2
 y+=3;bar(y,1.1)
 for s in('CARBONATED WATER, SUGAR, CITRIC','ACID, NATURAL AND ARTIFICIAL','FLAVORS, COLORS. KEEP COLD.'):t(s,3,y+3,9.8,False);y+=11.6
 t('32 FL OZ (946 mL)',3,y+7,17.5);assert y+28<560,y
 return np.asarray(im,'f')/255
@lru_cache(1)
def art():
 "Whole print: color and how much ink lies there beyond the black."
 A=np.broadcast_to(np.array((40,38,38),'f'),(HH*Z,WW*Z,3)).copy();I=np.zeros((HH*Z,WW*Z),'f');c,m=logo()
 for x in(0,461):s=np.s_[:,x*Z:(x+430)*Z];A[s]=A[s]*(1-m[...,None])+c*m[...,None];I[s]=np.maximum(I[s],m)
 f=facts();s=np.s_[66*Z:(66+560)*Z,900*Z:(900+206)*Z];A[s]=A[s]*(1-f[...,None])+np.array((246,246,244),'f')*f[...,None];I[s]=np.maximum(I[s],f);return cv.GaussianBlur(A,(0,0),1.1),I
def look(a,x,y):return cv.remap(a,np.float32(np.clip(x*Z-.5,0,WW*Z-1)),np.float32(np.clip(y*Z-.5,0,HH*Z-1)),cv.INTER_AREA if 0 else cv.INTER_LINEAR)
R=45.
def dents(t,z):
 "Shallow finger dents in the side, millimetres; clear of the panel."
 o=np.zeros(z.shape,'f')
 for a,h,w,v,d in((-60,62,17,26,.55),(98,104,20,22,.6),(12,40,13,18,.4)):g=np.hypot(((t-a+180)%360-180)*np.pi/180*R/w,(z-h)/v);o-=d*np.exp(-g**2)-.22*d*np.exp(-((g-1.5)/.5)**2)
 return o
def bare(p,seed,round_=True):
 "Bare drawn aluminium."
 r=np.hypot(p.x,p.y);G=[grain(p,i+seed,g) for i,g in((3,40),(4,12),(5,3.6),(6,1.2))];l=soft(seed+9,r/.42,np.arctan2(p.y,p.x)*1.2) if round_ else soft(seed+9,p.x/.45,p.y/14);c=full(p,(164,165,167))*(1+.020*l+.02*G[0]+.018*G[1])[...,None]
 q=n(p.S('SurfaceImperfections008',k=6.,i=11));return c,.37+.025*q+.03*G[1]+.02*l,np.full(p.shape,.92,'f'),.010*l+.022*G[2]+.012*G[3]+.05*G[1]
def alu(p,w):
 low=p.z.mean()<20;tab=p.key.startswith(('tab','rivet','web'));c,r,m,H=bare(p,40 if low else 60,not tab);rr=np.hypot(p.x,p.y)
 if low:p.ao=.62+.30*step(rr,31.5,34.) # even shade under the dome instead of the ragged baked one
 if not low and not tab: # scored mouth in front of the tab, stiffening rim beside it
  on=step(rr,33.2,32.6);e=.1007;X=p.x/e;Y=-p.y/e # places in pixels of the shop's picture of the end, rivet at 0,0
  # pressed drop round tab and mouth: a big circle at the mouth, a small one at the heel, joined by straight sides
  b0=(153.-88.)/215.;a0=np.sqrt(1-b0*b0);qx,qy=np.abs(X),73.-Y;k=-b0*qx+a0*qy;drop=np.where(k<0,np.hypot(qx,qy)-153.,np.where(k>a0*215.,np.hypot(qx,qy-215.)-88.,qx*a0+qy*b0-153.))*e
  H=H+on*(.62*step(drop,-1.0,.9)+.25*ga(drop-1.2,.7));c=c*(1-.16*ga(drop+.2,.8)*on)[...,None]
  d=(np.hypot((X+3)/120.,(Y-103)/106.)-1)*113.*e;s_=step(Y,8.,30.)*on;H=H-.30*ga(d,.30)*s_-.12*ga(d+1.5,.25)*s_;c=c*(1-.42*ga(d,.28)*s_-.20*ga(d+1.5,.24)*s_)[...,None] # scored mouth, second line inside it
  b=(np.hypot(X/62.,(Y-103)/32.)-1)*36.*e;H=H-.38*step(b,.8,-.8)*on;c=c*(1-.14*ga(b,.6)*on)[...,None] # finger dent in front of the nose
  c=c*(1-.34*step(p.z,168.9,167.4)*step(rr,36.3,35.5)*step(rr,33.1,33.7))[...,None]
 if w:
  G=grain(p,7,9.);q=soil(p);k=.55*step(q.scr+.12*G,.62,.9);c=mix(c,.25*k,(206,207,208));r=r+.12*k
  if low:k=step(rr,31.5,33.)*step(p.z,3.4,1.);c=mix(c,.35*k*step(G,-.6,1.),(118,116,112));r=r+.16*k
  elif not tab:k=step(p.z,169.,167.6)*step(rr,36.3,35.5)*step(rr,33.1,33.7)*step(G+.5*grain(p,8,3.),-.2,1.1);c=mix(c,.42*k,(104,84,62));m=m*(1-.6*k);r=r+.25*k # dried dust in the groove
 out=c,sat(r),sat(m),.5+.05*H,folds(p,H);return out
def label(p,w):
 t=np.degrees(np.arctan2(p.y,p.x));x=((t+180)%360)/360*WW;s=.935;y=HH-((p.z-13.)/s+9.)*HH/174;A,I=art();c=look(A,x,y);ink=look(I,x,y);ink=ink*(y>0)*(y<HH)
 G=[grain(p,i,g) for i,g in((3,60),(4,20),(5,6),(6,1.6))];l=soft(17,p.z/.5,t/50);c=c*(1+.002*l+.018*G[0]+.010*G[1])[...,None];r=.245+.02*ink+.018*G[1]+.005*G[2]+.001*l;m=.30-.18*ink
 H=dents(t,p.z)+.016*G[1]+.003*G[2]+.0015*G[3]+.0003*l+.010*ink
 if w:
  q=soil(p);r=r+.007*n(p.S('SurfaceImperfections008',k=6.,i=5))+.04*sat(q.hand)
  edge=np.maximum(ga(p.z-157.6,1.6),np.maximum(ga(p.z-13.2,1.7),.8*ga(p.z-170.4,.8)));k=step(edge*(.50+.20*G[2]+.30*G[3]+.14*G[1]),.66,.92);bright=k # rubbed through at shoulder and base
  for i,(a,h,L,sl) in enumerate(((-38,96,30,.5),(-150,120,24,-.7),(60,70,34,.3),(5,130,22,-.35),(-85,24,20,.15))): # hairline scratches
   u=((t-a+180)%360-180)*np.pi/180*R;v=p.z-h;e=v-sl*u+.4*np.sin(u/5+i);d=np.abs(e)/np.hypot(1,sl);bright=np.maximum(bright,.75*step(d,.17,.07)*step(np.abs(u),L/2,L/2-7)*step(G[3]+.6*G[2],-1.1,-.3))
  bright=bright*(1-.55*ink);c=mix(c,.85*bright,(178,179,180));m=m*(1-bright)+.9*bright;r=r*(1-bright)+.34*bright;H=H-.03*bright
  k=.20*step(p.z+2.*G[1],15,5);c=mix(c,k,(96,88,76));r=r+.4*k
 return c,sat(r),sat(m),.5+.05*H,folds(p,H)
if __name__=='__main__':run(globals())
