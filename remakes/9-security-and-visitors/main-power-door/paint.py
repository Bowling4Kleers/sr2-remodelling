"""Dark green machine enamel in the old model's tone (60,62,57), chipped to brown rust at the frames, the foot and the grille; dark brown rusty pipes (62,55,49); a pale notice plate with a red heading, a white meter and the old yellow warning triangle on the top. Only one stands in the game, so it may carry words. See guide/paint.md."""
from painter import *
XL,XR=-756.,672.
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 t=cv.GaussianBlur(np.tile(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(2,2)),(0,0),1.1)[256:768,256:768];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,mm):
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed+1000*ax,a/mm,b/mm)
 return o
def folds(p,H):gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def runs(p,seed,w,l):
 "Streaks down the walls."
 return np.abs(p.N[...,1])*soft(seed,p.x/w,p.z/l)+np.abs(p.N[...,0])*soft(seed+500,p.y/w,p.z/l)
def rust(p,G):
 c=full(p,(84,63,50))*(1+.09*G[3]+.10*G[4]+.07*G[5])[...,None];c=mix(c,.5*step(-G[2]+.6*G[3],0.,1.5),(62,50,44));return mix(c,.35*step(G[3]+.7*G[4],1.1,2.2),(116,80,54))
def end(p,c,r,m,h,s,dust=.3,ao=.4,grime=(34,33,29)):
 p.ao=np.maximum(p.ao,ao);q=soil(p);q.dust=dust*q.dust;return dirt(p,q,c,sat(np.clip(r,.2,.95)),sat(m),h,s,grime=grime,dust=(112,108,98))
def raster(p,I,q,u,v):
 "Picture I with q pixels per mm, read at u to the right and v up from its lower left corner."
 J=cv.GaussianBlur(np.pad(I,8),(0,0),max(.6,q/max(p.s,.4)*.35));return cv.remap(J.astype('f'),np.float32(u*q+7.5),np.float32((I.shape[0]/q-v)*q+7.5),cv.INTER_LINEAR,borderValue=0)
_C={}
def triangle(q=6):
 "Whole sign, black band, yellow field, black flash."
 if 'tri' not in _C:
  S=200;M=[Image.new('L',(S*q,S*q),0) for _ in range(4)];d=[ImageDraw.Draw(m) for m in M];k=1.2;P=lambda L:[((x*k+S/2)*q,(S-18-z*k)*q) for x,z in L]
  def tri(i,w,h,z,r):
   a=w/2;Q=P([(-a+r*1.7,z+r),(a-r*1.7,z+r),(0,z+h-r*2.1)]);d[i].polygon(Q,fill=255)
   for j in range(3):d[i].line([Q[j],Q[(j+1)%3]],fill=255,width=int(2*r*q*k));x,y=Q[j];e=r*q*k;d[i].ellipse([x-e,y-e,x+e,y+e],fill=255)
  tri(0,147.,146.,-11.,5.);tri(1,138.,136.,-7.5,4.);tri(2,104.,101.,0.,2.);d[3].polygon(P([(6,69),(-13,36),(0,37.5),(-6,20),(-11.5,22),(-3.5,4),(9.5,17.5),(3.5,18),(14,46),(1.5,44.5),(12,67)]),fill=255);_C['tri']=[np.asarray(m,'f')/255 for m in M]
 return _C['tri']
def words(q=5):
 "Notice plate 486 x 440: red heading field, black lines."
 if 'w' not in _C:
  A_,B_=Image.new('L',(486*q,440*q),0),Image.new('L',(486*q,440*q),0);a,b=ImageDraw.Draw(A_),ImageDraw.Draw(B_)
  a.rounded_rectangle([26*q,34*q,460*q,136*q],8*q,fill=255)
  def line(d,t,y,h,wide,f='arialbd.ttf',fill=255):
   F=font(f,400);x0,y0,x1,y1=F.getbbox(t);g=Image.new('L',(x1-x0,y1-y0),0);ImageDraw.Draw(g).text((-x0,-y0),t,fill=255,font=F);g=g.resize((int(wide*q),int(h*q)),Image.LANCZOS);X=int((243-wide/2)*q);im=A_ if d is a else B_;im.paste(fill,(X,int(y*q)),g)
  line(a,'DANGER',50,70,300,fill=0);line(b,'HIGH VOLTAGE',164,46,380);b.rectangle([48*q,228*q,438*q,232*q],fill=255);line(b,'MAIN DOOR POWER UNIT',252,30,390);line(b,'AUTHORIZED PERSONNEL ONLY',300,25,390);line(b,'DISCONNECT BEFORE SERVICE',346,25,390,'arial.ttf');b.rectangle([26*q,34*q,460*q,406*q],outline=255,width=2*q);_C['w']=[np.asarray(m,'f')/255 for m in(A_,B_)]
 return _C['w']
def scale(q=8):
 "Meter card 283 x 139: curved scale with ticks and figures."
 if 's' not in _C:
  I=Image.new('L',(283*q,139*q),0);d=ImageDraw.Draw(I);cx,cy,R=141.5,176.,138.
  for i in range(41):
   a=np.radians(-42+84*i/40);l=15 if i%10==0 else 10 if i%5==0 else 6;d.line([((cx+(R)*np.sin(a))*q,(cy-R*np.cos(a))*q),((cx+(R+l)*np.sin(a))*q,(cy-(R+l)*np.cos(a))*q)],fill=255,width=int((1.8 if i%10==0 else 1.)*q))
   if i%10==0:F=font('arialbd.ttf',13*q);t=str(i*15);b=F.getbbox(t);x,y=(cx+(R-13)*np.sin(a))*q,(cy-(R-13)*np.cos(a))*q;d.text((x-(b[0]+b[2])/2,y-(b[1]+b[3])/2),t,fill=255,font=F)
  L=[((cx+R*np.sin(a))*q,(cy-R*np.cos(a))*q) for a in np.radians(np.linspace(-42,42,80))];d.line(L,fill=255,width=int(1.2*q));F=font('arialbd.ttf',14*q);b=F.getbbox('AMPERES');d.text((cx*q-(b[0]+b[2])/2,92*q),'AMPERES',fill=255,font=F);_C['s']=np.asarray(I,'f')/255
 return _C['s']
def hood(p,w):
 G=[grain(p,i,g) for i,g in((1,420),(2,140),(3,46),(4,15),(5,4.8),(6,1.7))];k_=p.key;main=k_.startswith('hood');frame=k_.startswith('end');top=step(p.N[...,2],.75,.95)
 c=full(p,(67,71,64))*(1+.03*G[0]+.03*G[1]+.025*G[2]+.018*G[3])[...,None];r=.47+.03*G[2]+.02*G[4];m=np.zeros(p.shape,'f');H=.03*G[2]+.002*G[3]+.002*G[4]+.005*G[5]
 if main: # pressed line along the fold, shallow dents
  front=step(-p.N[...,1],.3,.6);H=H+1.5*ga(p.z-806,6)*front*step(p.x,-690,-680)*step(-p.x,-606,-596)+1.5*ga(p.y+262,6)*top*step(p.x,-690,-680)*step(-p.x,-606,-596)
  for x0,z0,s0,h0 in((470,190,70,3.),(-560,640,85,3.2),(150,700,60,2.2)):H=H-h0*ga(np.hypot(p.x-x0,p.z-z0),s0)*front
 s=folds(p,H)
 if not w:return c,r,m,.5+.02*G[4],s
 S1,S2=runs(p,11,40,700),runs(p,12,12,330)
 c=mix(c,.30*step(G[0]+.6*G[1],.2,1.9),(80,86,77));c=mix(c,.32*step(-G[0]+.6*G[1],.2,1.9),(48,50,45));c=mix(c,.30*step(S1+.4*G[1],.4,2.),(46,46,41));c=mix(c,.26*step(-S1+.5*G[2],.6,2.),(86,90,82))
 dx=np.minimum(np.abs(p.x-XL-50),np.abs(p.x-XR+50));y=.50*G[1]+.50*G[2]+.42*G[3]+.26*G[4]+.12*G[5]-.10+1.15*np.exp(-np.maximum(p.z,0)/34.)+.35*np.exp(-np.maximum(p.z,0)/130.)
 if main:
  y=y+.75*np.exp(-dx/9.)+.35*np.exp(-dx/45.);gx,gz=np.maximum(np.abs(p.x+17)-405,0),np.maximum(np.abs(p.z-332)-229,0);y=y+.6*np.exp(-np.hypot(gx,gz)/14.)*(p.N[...,1]<-.6)
  y=y+1.05*np.exp(-np.hypot((p.x+640)/150,(p.y-400)/105)**2)*top # the old model is rusty in this corner
 else:y=y+.8*p.crest+.7*p.crease+(.15 if frame else .05)
 hi=1.62;st=step(y,hi-.8,hi);k=step(y,hi,hi+.16);c=mix(c,.42*st,(72,59,50));lip=step(y,hi-.14,hi-.02)*(1-k);c=mix(c,.30*lip,(104,104,96));R_=rust(p,G);c=c*(1-k)[...,None]+R_*k[...,None];r=r+.08*st+.32*k;H2=-.16*k+k*(.10*G[4]+.08*G[5])+.04*lip;s=s+folds(p,H2)
 t=step(S2+.7*S1,1.,2.4)*(1-k)*(np.exp(-np.maximum(700-p.z,0)/420) if main else 1);c=mix(c,.34*t,(84,64,50)) # thin runs
 b=sat(1.2*p.crest)*step(G[3]+.5*G[4],.0,1.2)*(1-k);c=mix(c,.55*b,(116,117,110));m=m+.4*b # edges rubbed to steel
 if main:
  o=ga((p.x+17)/330,1.)*np.exp(-np.maximum(104-p.z,0)/70)*(p.z<112)*(p.N[...,1]<-.6)*step(G[2]+.8,-.4,1.4);c=mix(c,.45*o,(34,33,29));r=r-.12*o # oil film below the grille
  k3=step(G[3]+.8*G[4],.5,.8)*ga(np.hypot((p.x-10)/60,(p.y+110)/42),1.)*top;k3=step(k3,.35,.6);c=mix(c,.8*k3,(120,120,112));m=m+.5*k3;s=s+folds(p,-.12*k3) # bare scraped place of the old picture
  u,v=p.x-433+100,p.y-322+82;I=[raster(p,i,6,u,v)*top for i in triangle()];wear=1-.8*step(.7*G[3]+.6*G[4]+.4*G[5],1.35,1.6);al=I[0]*wear
  sg=mix(mix(mix(full(p,(168,166,152)),I[1],(26,26,25)),I[2],(196,168,40)),I[3],(26,26,25));sg=sg*(1+.03*G[2]+.03*G[4])[...,None];c=c*(1-al)[...,None]+sg*al[...,None];r=r*(1-al)+(.42+.03*G[4])*al;m=m*(1-al)
 k=top*step(G[1]+.6*G[2]+.9,-.4,1.8);c=mix(c,.24*k,(112,106,94));r=r+.18*k
 return end(p,c,r,m,.5+.02*G[4],s,.35,.42)
def dark(p,w):
 G=grain(p,31,30);c=full(p,(26,27,25))*(1+.08*G)[...,None];r=.8+.03*G;s=folds(p,.04*grain(p,32,6));return (c,r,np.zeros(p.shape,'f'),.5+0*r,s) if not w else end(p,c,r,np.zeros(p.shape,'f'),.5+0*r,s,.6,.5)
def pipe(p,w):
 G=[grain(p,i,g) for i,g in((41,300),(42,100),(43,34),(44,12),(45,4.2),(46,1.6))];c=full(p,(74,64,56))*(1+.05*G[1]+.06*G[2]+.06*G[3]+.04*G[4])[...,None];r=.74+.03*G[2]+.03*G[4];m=np.full(p.shape,.08,'f');H=.10*G[2]+.10*G[3]+.09*G[4]+.05*G[5]
 if not w:return c,r,m,.5+.02*G[4],folds(p,H)
 c=mix(c,.55*step(.7*G[1]+.6*G[2]+.3*G[3],.2,1.8),(94,71,54));c=mix(c,.50*step(-.7*G[1]+.6*G[2]+.3*G[3],.3,1.8),(50,46,43));k=step(.4*G[1]+.6*G[2]+.6*G[3]+.35*G[4],1.5,1.7);c=mix(c,.6*k,(46,42,40));H=H-.30*k # scale that fell off
 k=step(G[3]+.7*G[4]+.3*G[2],1.5,2.2);c=mix(c,.45*k,(124,84,56));f=np.exp(-np.maximum(p.z,0)/60.);c=mix(c,.35*f,(46,42,38))
 for x0 in(XL+9,XR-9):d=np.abs(p.x-x0)-12;c=mix(c,.4*np.exp(-np.maximum(d,0)/16.)*step(G[2]+.8,-.4,1.4),(48,43,39))
 b=sat(p.crest)*step(G[3],-.2,1.2);c=mix(c,.4*b,(106,98,90));m=m+.3*b;k=step(p.N[...,2],.5,.95);c=mix(c,.16*k,(104,98,88));return end(p,c,r,m,.5+.02*G[4],folds(p,H),.3,.42,(36,32,28))
def bolt(p,w):
 G=[grain(p,i,g) for i,g in((51,60),(52,18),(53,6),(54,2.2))];c=full(p,(76,68,60))*(1+.08*G[1]+.07*G[2]+.05*G[3])[...,None];r=.66+.04*G[2];m=np.full(p.shape,.25,'f');H=.08*G[2]+.06*G[3]
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 k=step(.6*G[0]+.7*G[1]+.4*G[2],.1,1.4);c=mix(c,.6*k,(98,70,52));m=m*(1-k);r=r+.14*k;b=sat(p.crest);c=mix(c,.4*b,(120,114,106));return end(p,c,r,m,.5+.02*G[2],folds(p,H),.3,.42,(36,32,28))
def notice(p,w):
 G=[grain(p,i,g) for i,g in((61,190),(62,60),(63,20),(64,7),(65,2.4))];u,v=p.x+318+243,p.y-135+220;f=step(p.N[...,2],.6,.9);c=full(p,(158,156,146))*(1+.02*G[1]+.02*G[2]+.012*G[3])[...,None];r=.40+.03*G[2];m=np.zeros(p.shape,'f');H=.05*G[2]+.03*G[3]
 if not w:return c,r,m,.5+.02*G[3],folds(p,H)
 a,b=[raster(p,i,5,u,v)*f for i in words()];e=np.minimum(243-np.abs(p.x+318),220-np.abs(p.y-135));old=1-.35*step(.8*G[2]+.5*G[3]+.3*G[4],.7,1.9)
 c=mix(c,.90*a*old,(146,42,34));c=mix(c,.88*b*old,(34,33,32))
 y=.5*G[0]+.55*G[1]+.45*G[2]+.35*G[3]+.2*G[4]+.9*np.exp(-np.maximum(e,0)/8.)+.35*np.exp(-np.maximum(e,0)/40.)+.55*np.exp(-np.hypot((p.x+520)/110,(p.y-330)/90)**2);st=step(y,.9,1.9);k=step(y,1.75,1.9);c=mix(c,.42*st,(112,90,68));R_=full(p,(84,62,48))*(1+.1*G[3]+.08*G[4])[...,None];c=c*(1-k)[...,None]+R_*k[...,None];r=r+.12*st+.3*k;H=H-.12*k+k*.08*G[4]
 t=step(p.S('Scratches003',i=5,k=2.4),.5,.95)*step(G[1],-.4,1.);c=mix(c,.35*t,(104,102,96));return end(p,c,r,m,.5+.02*G[3],folds(p,H),.45,.5,(60,54,44))
def dial(p,w):
 G=[grain(p,i,g) for i,g in((71,120),(72,40),(73,12),(74,4))];u,v=p.x-433+141.5,p.y-3+69.5;c=full(p,(176,174,164))*(1+.012*G[1])[...,None];r=.16+.02*G[1];m=np.zeros(p.shape,'f');H=.03*G[1]
 k=raster(p,scale(),8,u,v);c=mix(c,.9*k,(32,32,33));a=np.radians(-14.);dx,dy=u-141.5,v+37.;l=dx*np.sin(a)+dy*np.cos(a);d=dx*np.cos(a)-dy*np.sin(a);sh=step(1.2-np.abs(d-3.),-.8,.8)*(l<142)*(l>30);c=mix(c,.25*sh,(90,88,84));n_=step(1.3-np.abs(d),-.3,.3)*(l<144)*(l>30);c=mix(c,.95*n_,(168,36,28))
 k=step(20-np.hypot(dx,dy-37),-.5,.5);c=mix(c,.95*k,(38,38,38)) # cover over the pivot
 if not w:return c,r,m,.5+0*r,folds(p,H)
 e=np.minimum(141.5-np.abs(u-141.5),69.5-np.abs(v-69.5));k=step(np.exp(-np.maximum(e,0)/12.)+.25*G[1]+.2*G[2],.25,1.1);c=mix(c,.5*k,(112,102,84));r=r+.35*k;k=step(G[1]+.5*G[2]+.4*G[3],.9,2.4);c=mix(c,.22*k,(130,122,106));r=r+.3*k;c=mix(c,.10,(140,132,114));return end(p,c,r,m,.5+0*r,folds(p,H),.35,.6,(84,76,62))
def rim(p,w):
 G=[grain(p,i,g) for i,g in((81,90),(82,30),(83,9),(84,3))];c=full(p,(112,112,106))*(1+.03*G[1]+.03*G[2])[...,None];r=.46+.03*G[1];m=np.full(p.shape,.5,'f');H=.04*G[2]+.03*G[3]
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 y=.5*G[0]+.6*G[1]+.45*G[2]+.3*G[3]+.8*p.crease;st=step(y,.5,1.5);k=step(y,1.35,1.5);c=mix(c,.4*st,(90,78,66));c=mix(c,.9*k,(84,62,48));m=m*(1-.5*st)*(1-k);r=r+.12*st+.25*k;b=sat(p.crest)*(1-k);c=mix(c,.4*b,(150,150,144));return end(p,c,r,m,.5+.02*G[2],folds(p,H),.3,.42)
if __name__=='__main__':run(globals())
