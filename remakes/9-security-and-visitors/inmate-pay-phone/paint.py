"""Pay phone: dull weathered aluminum with punched handset outline and felt pen writing, cream sign with blue word, black orange-peel paint worn at the edges, steel plate with printed cards, chrome cradle, black handset, wound steel cord. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+256)%510),np.float32((b/mm*2+256)%510),cv.INTER_LINEAR)
 return o
def rusted(p,G2,G3,G4):c=full(p,(88,63,49))*(1+.08*G3+.05*G4)[...,None];c=mix(c,.4*step(G2+.5*G4,.2,1.6),(124,83,55));return mix(c,.4*step(-G2+.6*G3,.3,1.6),(58,45,39))
def sc1(p,name,kind,k,i):
 a=p.S(name,kind,k,i);return n(a.mean(2) if a.ndim==3 else a)
def G_(p):return [grain(p,i,k) for i,k in((3,300),(5,95),(6,32),(7,11),(8,3.8))]
def brushed(p,w,tone,rough,k=5.,deg=.9):
 a=p.S('Metal009','Color',k,11,True);a=a.mean(2) if a.ndim==3 else a;a=n(a) if False else np.clip((a-a[p.on].mean())/(a[p.on].std()+1e-6),-3,3);b=sc1(p,'Metal055A','Roughness',2.6,12)
 return full(p,tone)*(1+.022*a)[...,None],rough+.015*a+.025*b,np.ones(p.shape,'f'),.55+.01*a,p.slope('Metal009',k,deg,11,True)
def soft(seed,u,v):
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+256)%510),np.float32((v*2+256)%510),cv.INTER_LINEAR)
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.7));return np.stack([-gx,gy],-1)*p.s
def look(im,q,x,y):return cv.remap(im,np.float32(x*q),np.float32(y*q),cv.INTER_LINEAR,borderValue=0)
_M={}
def once(name,make):
 if name not in _M:_M[name]=make()
 return _M[name]
def fnt(b,z):return font('arialbd.ttf' if b else 'arial.ttf',z)
def spaced(d,x,y,t,f,fill,gap):
 for ch in t:d.text((x,y),ch,fill,font=f);x+=d.textlength(ch,font=f)+gap
 return x
def holes():
 "Outline of a handset in punched holes, 220 by 600 mm, 4 pixels per mm; caps toward the visitor (to the right)."
 P=np.array([(20,280),(70,262),(92,225),(95,190),(78,182),(20,176),(5,165),(-8,120),(-12,0),(-8,-120),(5,-165),(20,-176),(78,-182),(95,-190),(92,-225),(70,-262),(20,-280),(-30,-262),(-62,-210),(-82,-110),(-88,0),(-82,110),(-62,210),(-30,262),(20,280)],float)
 l=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];m=int(l[-1]/11.2);t=np.linspace(0,l[-1],m,endpoint=False);im=np.zeros((2400,880),np.uint8)
 for s in t:x,y=np.interp(s,l,P[:,0]),np.interp(s,l,P[:,1]);cv.circle(im,(int((x+110)*4*16),int((300-y)*4*16)),int(2.6*4*16),255,-1,cv.LINE_AA,4)
 return im.astype('f')/255
# Marker writing. Every letter is a pen path of our own (x to the right, y up, small letters 0 to .5, tall ones to 1), no font.
PEN={'a':[[(.42,.42),(.2,.5),(.02,.25),(.14,.0),(.36,.14),(.44,.46),(.42,.1),(.56,.02)]],'c':[[(.4,.4),(.22,.5),(.02,.24),(.18,.0),(.46,.1)]],'d':[[(.4,.4),(.2,.5),(.02,.22),(.16,.0),(.36,.16),(.46,1.),(.4,.1),(.54,.03)]],'e':[[(.04,.2),(.34,.3),(.26,.5),(.05,.32),(.12,.02),(.46,.08)]],
 'h':[[(.04,.02),(.12,.6),(.24,1.),(.1,.9),(.06,.02),(.2,.42),(.36,.4),(.34,.06),(.5,.04)]],'i':[[(.1,.46),(.08,.1),(.22,.02)],[(.13,.7),(.15,.74)]],'k':[[(.1,1.),(.05,.02)],[(.42,.5),(.08,.24),(.44,-.02)]],'l':[[(.04,.1),(.26,.8),(.18,1.),(.08,.7),(.1,.06),(.3,.04)]],
 'm':[[(.02,.46),(.05,.02),(.16,.44),(.26,.4),(.25,.04),(.38,.45),(.5,.38),(.48,.04),(.62,.06)]],'n':[[(.02,.46),(.05,.02),(.2,.45),(.34,.36),(.33,.04),(.48,.06)]],'o':[[(.26,.48),(.04,.3),(.12,.0),(.38,.12),(.34,.44),(.2,.46),(.5,.44)]],
 'r':[[(.02,.44),(.08,.02),(.1,.3),(.26,.48),(.38,.4)]],'s':[[(.36,.44),(.14,.48),(.1,.3),(.32,.16),(.2,-.02),(.0,.06)]],'t':[[(.2,.86),(.14,.12),(.34,.04)],[(-.02,.56),(.4,.62)]],'u':[[(.02,.46),(.06,.06),(.26,.04),(.38,.46),(.38,.08),(.52,.04)]],
 'w':[[(.0,.46),(.12,.02),(.28,.4),(.4,.02),(.6,.5)]],'y':[[(.02,.46),(.1,.12),(.3,.14),(.4,.48),(.3,-.3),(.06,-.44),(.04,-.2),(.5,.06)]],'?':[[(.02,.74),(.2,1.),(.42,.8),(.2,.5),(.2,.26)],[(.2,.04),(.22,.0)]],'!':[[(.14,1.),(.08,.28)],[(.06,.04),(.08,.0)]],'+':[[(.2,.56),(.18,.1)],[(.0,.32),(.42,.36)]],'-':[[(.02,.36),(.3,.4)]],'.':[[(.05,.02),(.08,.0)]],' ':[],
 'T':[[(-.04,.94),(.3,.98),(.62,.92)],[(.3,.96),(.24,.4),(.27,-.03)]],'I':[[(.12,.98),(.08,.0)]],'N':[[(.04,.0),(.08,.98),(.2,.7),(.42,.02),(.5,1.04)]],'O':[[(.4,.96),(.06,.76),(.06,.18),(.4,.02),(.6,.5),(.44,.92),(.22,.98)]],'J':[[(.1,.94),(.56,.98)],[(.4,.96),(.38,.2),(.18,-.04),(-.02,.2)]],'M':[[(.0,.0),(.1,1.),(.32,.34),(.56,1.02),(.62,-.02)]],
 'R':[[(.06,.0),(.1,.96)],[(-.02,.9),(.4,1.),(.46,.66),(.08,.46),(.3,.3),(.58,-.04)]],'K':[[(.08,1.),(.04,.0)],[(.54,.98),(.08,.42),(.3,.36),(.6,-.02)]],'D':[[(.08,.0),(.1,.94)],[(-.04,.92),(.4,.9),(.58,.44),(.36,.04),(-.02,.02)]],'E':[[(.5,.94),(.12,.96),(.06,.5),(.1,.02),(.54,.06)],[(.08,.5),(.4,.54)]],
 '0':[[(.3,.98),(.04,.6),(.14,.04),(.42,.3),(.36,.86),(.2,.96)]],'1':[[(.02,.76),(.2,1.),(.16,.0)]],'2':[[(.02,.76),(.22,1.),(.4,.74),(.02,.04),(.48,.06)]],'3':[[(.04,.9),(.36,.94),(.16,.54),(.42,.34),(.2,-.02),(-.02,.12)]],'4':[[(.24,1.),(.02,.38),(.48,.42)],[(.38,.72),(.34,-.04)]],'5':[[(.44,.96),(.12,.94),(.08,.56),(.4,.44),(.3,.02),(.0,.08)]],'6':[[(.36,1.),(.06,.44),(.18,.0),(.42,.24),(.1,.36)]],'8':[[(.36,.86),(.14,.98),(.1,.66),(.4,.28),(.18,.0),(.02,.24),(.38,.74),(.34,.92)]]}
def curve(P,step=.012):
 "Smooth line through the points of a pen path."
 P=np.array(P,float);P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
 for a,b,c,d in zip(P,P[1:],P[2:],P[3:]):
  t=np.linspace(0,1,max(4,int(np.hypot(*(c-b))/step)),endpoint=False)[:,None];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
 return np.vstack(o+[P[-2:-1]])
MQ=5 # pixels per mm of the marker pictures
def ink(L,P,w,g,chisel=.35,press=1.):
 "One pull of the pen over picture L (mm paths): thicker across the tip, dry toward the end, darker where strokes cross."
 a=np.zeros(L.shape,np.uint8);n_=len(P);d=np.gradient(P,axis=0);t=np.arctan2(d[:,1],d[:,0]);k=1-chisel+chisel*np.abs(np.sin(t-.7));e=np.linspace(0,1,n_);k=k*(1+.10*np.sin(e*g.uniform(5,14)+g.uniform(0,6)))*np.where(e>.9,1-3.2*(e-.9),1)
 for (x,y),r in zip(P*MQ,k*w*MQ/2):cv.circle(a,(int(x*16),int(y*16)),int(max(r,.8)*16),255,-1,cv.LINE_AA,4)
 a=a.astype('f')/255;return 1-(1-L)*(1-a*press*g.uniform(.72,.86))
def write(L,t,x,y,h,w,g,slant=.15,wide=1.,wild=.03,turn_=0.,gap=.12,chisel=.35):
 "Word t from x, y (mm, down), letters h high, pen w wide. No two letters come out the same."
 u=0.;c,s=np.cos(turn_),np.sin(turn_);base=0.
 for ch in t:
  if ch==' ':u+=.38*wide;continue
  z=g.uniform(.86,1.16);base=.6*base+g.normal(0,.05);tilt=slant+g.normal(0,.06);top=0
  for S in PEN[ch]:
   S=np.array(S,float);S=S+g.normal(0,wild,S.shape);Q_=curve(S);X=u+(Q_[:,0]*wide+Q_[:,1]*tilt)*z;Y=(Q_[:,1]*z+base);e=np.linspace(0,1,len(X));Y=Y+.008*np.sin(e*9+g.uniform(0,6));top=max(top,S[:,0].max())
   P=np.stack([x+h*(X*c+Y*s),y+h*(X*s-Y*c)],1);L=ink(L,P,w,g,chisel)
  u+=(top+gap*g.uniform(.6,1.5))*wide*z
 return L
def tag(L,x,y,h,w,g,turn_=-.12,kind=0):
 "Unreadable signature in one pull: 0 spikes with a line under it, 1 round loops running out flat, 2 big hook, zigzag and a crossing stroke."
 v=lambda s=.05:g.normal(0,s);T=[]
 if kind==0:
  P=[(0,.3)]
  for i in range(int(g.integers(3,5))):P+=[(.3*i+.12+v(),g.uniform(.6,1.2)),(.3*i+.05+v(),g.uniform(.2,.6)),(.3*i+.26+v(),g.uniform(-.25,.15))]
  a=P[-1][0];T=[P+[(a+.35,.35),(a+.7,.1),(a+1.1,.22)],[(-.05,-.36),(a*.6,-.3),(a+.9,-.42)]]
 elif kind==1:
  P=[(.1,.0),(.3,.9),(.05,1.05),(.02,.4)]
  for i in range(4):b=.62-.1*i;P+=[(.42+.3*i+v(),b+v()),(.3+.3*i+v(),b*.9),(.36+.3*i+v(),.02+v())]
  T=[P+[(1.7,.16),(2.3,.08+v()),(2.7,.2)]]
 else:T=[[(.5,.95),(.1,1.1),(-.1,.6),(.3,.4),(.42,-.3),(.05,-.45),(-.1,-.1),(.6,.35),(.7,.0),(.9,.5),(1.,.02),(1.22,.46),(1.3,.05),(1.9,.3)],[(.35,.72),(1.,.86),(1.7,.78)]]
 c,s=np.cos(turn_),np.sin(turn_)
 for P in T:Q_=curve(P);X=Q_[:,0]+.2*Q_[:,1];Y=Q_[:,1];L=ink(L,np.stack([x+h*(X*c+Y*s),y+h*(X*s-Y*c)],1),w,g,.4)
 return L
def free(L,P,w,g,j=.8):
 P=np.array(P,float);return ink(L,curve(P+g.normal(0,j,P.shape),step=.5),w,g,.3)
INK=((24,25,30),(36,48,112),(122,34,36)) # black, blue and faded red felt pen
def doodles(sd):
 "Marker writing of one side, 226 by 900 mm, front edge of an outer right side at the left: one picture for each ink."
 g=np.random.default_rng(700+sd);B,U,R=[np.zeros((900*MQ,226*MQ),'f') for _ in range(3)]
 if sd==1:
  B=tag(B,20,92,34,3.2,g,-.12,2);U=write(U,'call Rosa',118,58,25,1.5,g,.22,.9,.025,-.10,.03);U=write(U,'555-0148',122,86,21,1.5,g,.12,1.,.03,-.07)
  R=write(R,'J+M',154,250,27,2.4,g,.05,1.,.03,.10);R=free(R,[(178,226),(160,204),(140,212),(146,244),(182,284),(222,232),(216,206),(196,206),(179,228)],2.4,g)
  B=write(B,'why?',22,455,36,2.2,g,.25,1.,.03,-.2,.04);U=free(U,[(150,520),(174,532),(206,530),(216,552)],1.6,g);U=free(U,[(140,640),(186,634),(188,700),(143,706),(139,638)],1.6,g,1.4);U=free(U,[(118,704),(160,712),(214,702)],1.6,g)
  B=write(B,'TINO',24,800,50,4.,g,-.05,.95,.03,-.06,.26,.5);B=free(B,[(26,814),(90,806),(172,800),(120,818),(60,824)],3.2,g)
  for i in range(4):R=free(R,[(150+9*i,820),(148+9*i,852)],1.8,g)
  R=free(R,[(142,846),(192,824)],1.8,g)
 elif sd==2:
  U=write(U,'Dee was here',22,70,30,2.,g,.2,.92,.028,.05,.03);B=write(B,'K',150,190,62,4.4,g,0.,1.,.04,-.1,.1,.5);B=free(B,[(140,204),(196,196),(212,170)],3.2,g)
  R=tag(R,20,300,30,2.2,g,.12,1);B=write(B,'no 1 is home',20,480,22,1.4,g,.1,.95,.03,-.05,.05);U=write(U,'3rd',146,610,40,2.6,g,.1,1.,.03,-.12)
  B=tag(B,30,820,50,3.8,g,-.2);U=free(U,[(160,700),(178,684),(196,700),(178,722),(160,702)],1.6,g);U=free(U,[(172,698),(172,702)],2.,g,.1);U=free(U,[(184,698),(184,702)],2.,g,.1);U=free(U,[(170,710),(178,714),(187,709)],1.4,g,.3)
 elif sd==5:
  B=write(B,'Rosa 555-0162',24,250,19,1.3,g,.15,.95,.028,-.05,.05);U=tag(U,40,430,26,1.8,g,-.1,1);R=write(R,'liar!',70,600,34,2.4,g,.2,1.,.03,-.14,.05);B=free(B,[(60,690),(110,684),(168,680),(110,693),(74,698),(130,694),(172,690)],1.4,g)
 else:
  U=write(U,'call me',30,280,26,1.7,g,.25,.95,.028,.06,.04);B=tag(B,60,470,36,2.6,g,-.1,2);B=write(B,'TINO',36,640,34,2.8,g,.05,1.,.03,.04,.24,.5);R=write(R,'0',150,360,30,1.6,g)
 return B,U,R
def alu(p,w,tone=(164,167,166),rough=.44):
 c,r,m,h,s=brushed(p,w,tone,rough,7.,1.1);b=soft(12,p.u/2.2,p.v/70);c=c*(1+.018*b)[...,None];r=r+.012*b
 return c,r,m,h,s
def shell(p,w):
 k,nm=p.key.split('/')[:2];nm=nm.split('.')[0];c,r,m,h,s=alu(p,w);x,y,z=p.x,p.y,p.z;G0,G1,G2,G3,G4=G_(p);side=step(np.abs(p.N[...,0]),.8,.95)*(k=='shell')*(nm in('out','in'));sg=np.sign(x)
 im=once('holes',holes);H=look(im,4.,-(y-56)+110,890-z)*side;H=H*(np.abs(y-56)<109);c=mix(c,.95*H,(13,13,13));m=m*(1-H);r=r*(1-H)+.9*H;h=h-.35*H;s=s*(1-H)[...,None]+folds(p,-1.3*H)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.38);q=soil(p);rim=sat(cv.GaussianBlur(H,(0,0),max(.8,1.5*p.s))*2.)*(1-H);c=mix(c,.35*rim,(108,106,100))
 # oxide clouds, dull film, dark runs below the holes
 ox=step(.7*G1+.6*G2+.35*G3+.9*step(z,300,90)+.3*(k=='step'),.6,2.9);c=mix(c,.36*ox,(186,187,182));r=r+.22*ox;m=m*(1-.35*ox);film=step(G0+.5*G1,-.6,1.4);c=mix(c,.34*film,(126,126,120));r=r+.08*film
 run=side*step(soft(33,y/7.,z/240),.7,1.9)*step(np.abs(y-56),110,85)*step(z,860,760);c=mix(c,.36*run,(96,90,80));r=r+.1*run
 # marker writing, each side by other hands; a side seen from within runs the other way
 inn=nm=='in';sd=(1 if x.mean()>0 else 2)+(4 if inn else 0);ims=once(f'pen{sd}',lambda:doodles(sd));u=(y+113) if (sd%2==1)!=inn else (113-y)
 for im,tone,keep in zip(ims,INK,(.90,.80,.72)):v=look(im,MQ,u,1010-z)*side*(1-H)*keep*(1-.55*step(.6*G3+.7*G4+.5*G2,.7,2.1))*(1-.35*step(q.scr,.4,.9));c=mix(c,v,tone);m=m*(1-.9*v);r=r*(1-.5*v)+.5*.5*v # thin ink, rubbed off in spots
 fx=step(q.scr,.38,.9);c=mix(c,.42*fx,(196,198,196));r=r-.05*fx
 # front lip: rubbed bright by hands
 lp=step(-y,84,104)*step(np.abs(z-450),330,220)*(k=='shell');c=mix(c,.45*lp,(192,194,192));r=r-.15*lp;hd_=step(-y,40,100)*step(q.hand,.3,.8)*(k=='shell');c=mix(c,.30*hd_,(112,106,96));r=r+.08*hd_
 # floor and step: dust, coin scratches, spill, rust stains at the screws
 fl=step(p.N[...,2],.6,.95)*(z<200);c=mix(c,.62*fl*step(G1+.7*G2+.5*G3+.6,-.5,1.3),(98,92,80));r=r+.22*fl
 for a,b in((-150,-70),(150,-70),(-150,60),(150,60)):d=np.hypot(x-a,y-b);kk=ga(np.maximum(d-5,0),6)*fl;c=mix(c,.7*kk*step(G4+.6,-.3,.9),(112,70,44));m=m*(1-.6*kk)
 d=np.abs(np.hypot((x-62)/1.4,y-10)-30-4*G2)-1.2;kk=ga(np.maximum(d,0),1.6)*fl*(z<100);c=mix(c,.6*kk,(66,50,34))
 for a,b,o in((-196.,-40,430),(196.,30,360),(196.,-62,700)):d=np.hypot(y-b,z-o)+1.6*G3;kk=step(d,9,7)*side*(nm=='in')*(np.sign(x)==np.sign(a));c=mix(c,.95*kk,(172,132,132));m=m*(1-kk);r=r*(1-kk)+.7*kk;s=s+folds(p,2.2*kk) # chewing gum
 up_=step(p.N[...,2],.6,.95)*(z>1000);c=mix(c,.55*up_*step(G1+.6*G2+.8,-.5,1.),(116,110,98));r=r+.25*up_
 return dirt(p,q,c,sat(np.clip(r,.2,.95)),sat(m),h,s,grime=(62,56,46),dust=(142,136,122))
def signim():
 "The word on the sign, 440 by 140 mm, 4 pixels per mm."
 i=Image.new('L',(1760,560),0);d=ImageDraw.Draw(i);f=fnt(1,300);w=sum(d.textlength(q,font=f) for q in 'Phone')+4*26;spaced(d,(1760-w)/2,120,'Phone',f,255,26);return np.array(i,'f')/255
def sign(p,w):
 a=sc1(p,'Plastic010','Roughness',5,7);x,z=p.x,p.z;G0,G1,G2,G3,G4=G_(p);c=full(p,(208,200,168))*(1+.008*a)[...,None];r=.34+.03*a;m=np.zeros(p.shape,'f');h=.55+.01*a;s=p.slope('Plastic010',4.,2.,7)
 t=look(once('sign',signim),4.,x+220,1034-z);fade=1-.45*step(G2+.6*G3,1.0,1.9)*w-.12*w;c=mix(c,t*fade,(24,84,156))
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.5);q=soil(p);c=mix(c,.36*step(.6*G0+.6*G1+(z-960)/90,-.4,1.5),(176,150,98));sp=step(soft(9,x/3.2,z/3.2),1.9,2.4)*step(z,960,905);c=mix(c,.7*sp,(58,48,36));low=step(z+7*G2+4*G3,926,902);c=mix(c,.55*low,(104,90,64))
 for a_,b_,l,t_ in((150,940,70,.5),(168,930,52,.7),(-172,985,60,-.35)):u=(x-a_)*np.cos(t_)+(z-b_)*np.sin(t_);v=-(x-a_)*np.sin(t_)+(z-b_)*np.cos(t_);kk=step(np.abs(v),.8,.2)*step(np.abs(u),l/2,l/2-6);c=mix(c,.75*kk,(238,234,214));r=r+.25*kk;s=s+folds(p,-.6*kk)
 d=np.hypot(x+206,z-915);cr=ga(np.abs(np.sin(3*np.arctan2(z-915,x+206)+.03*d))*d*.33,.5)*step(d,44,20);c=mix(c,.8*cr,(74,62,44));sx=step(q.scr,.4,.9);c=mix(c,.3*sx,(232,228,206));r=r+.12*sx
 return dirt(p,q,c,sat(np.clip(r,.2,.9)),m,h,s,grime=(88,74,50),dust=(150,142,122))
def black(p,w,tone,rough,peel):
 G0,G1,G2,G3,G4=G_(p);a=soft(21,p.u/1.9,p.v/1.9)+.5*soft(22,p.u/.9,p.v/.9);c=full(p,tone)*(1+.05*a)[...,None];r=rough+.02*a;m=np.zeros(p.shape,'f');h=.55+.03*a;s=p.slope('Plastic010',3.,2.,64)+folds(p,peel*a)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.42);q=soil(p);e=1.55*p.crest+.55*G3+.4*G4+.3*G2;bare=step(e,1.25,1.7);thin=step(e,.8,1.25)*(1-bare);c=mix(c,.45*thin,(72,71,68));c=mix(c,.88*bare,(134,132,126));m=m+.75*bare;r=r-.06*bare;h=h-.10*bare
 sx=step(q.scr,.36,.85);c=mix(c,.42*sx,(104,102,97));r=r+.05*sx;gr=step(q.hand+.3*G1,.3,1.);c=mix(c,.25*gr,(58,55,50));r=r-.10*gr;up_=step(p.N[...,2],.55,.95);c=mix(c,.62*up_*step(G1+.6*G2+.9,-.5,1.),(116,109,95));r=r+.30*up_
 return dirt(p,q,c,sat(np.clip(r,.2,.95)),sat(m),h,s,grime=(52,47,39),dust=(128,121,106))
def board(p,w):
 c,r,m,h,s=black(p,w,(33,33,35),.52,.035);x,z=p.x,p.z
 for a in(-117,117):
  for b in(200,300,420,560,700,830):d=np.hypot(x-a,z-b);kk=step(d,3.4,2.8)*(p.key.startswith('board'));c=mix(c,.95*kk,(8,8,8));h=h-.3*kk;s=s+folds(p,-1.*kk)
 return c,r,m,h,s
def paint(p,w):
 c,r,m,h,s=black(p,w,(27,27,30),.36,.028)
 if p.key.startswith('lower') and p.key.split('/')[1]=='f':
  for cx,cz,a,b,rr in((-37,303,57,73,8),(66,292,21,47,3)):d=np.hypot(np.maximum(np.abs(p.x-cx)-a+rr,0),np.maximum(np.abs(p.z-cz)-b+rr,0))-rr;kk=ga(d-.8,1.3);c=mix(c,.7*kk,(9,9,9));s=s+folds(p,-.5*kk)
 return c,r,m,h,s
def cardim():
 "Everything printed on the steel plate, 190 by 347 mm, 7 pixels per mm: color and cover."
 Q=7;i=Image.new('RGBA',(190*Q,347*Q),(0,0,0,0));d=ImageDraw.Draw(i);K=(24,25,28,255);B=(24,92,166,255);R=(196,44,48,255);W=(236,234,226,255);G=(92,92,92,255);X=lambda x:int((x+95)*Q);Y=lambda y:int(y*Q)
 def t(x,y,s,h,b=0,f=K):d.text((X(x),Y(y)),s,f,font=fnt(b,int(h*Q)))
 d.rectangle((X(-90),Y(8),X(-36),Y(52)),fill=(202,201,194,255))
 for y,s in((10,'DEPOSIT'),(15.4,'COINS'),(24,'LISTEN'),(29.4,'FOR TONE'),(38,'MAKE'),(43.4,'CALL')):t(-87.5,y,s,5.4,1)
 for k,y in enumerate((17,31,45)): # coin hand, ear, dialling finger, drawn as simple signs
  x=-45
  if k==0:d.ellipse((X(x-4),Y(y-6),X(x+4),Y(y+2)),outline=K,width=4);t(x-2.6,y-5.4,'25',4.4,1);d.line((X(x-6),Y(y+4),X(x+2),Y(y+5.4),X(x+6),Y(y+2)),fill=K,width=5)
  if k==1:
   d.arc((X(x-3),Y(y-6),X(x+6),Y(y+5)),150,60,fill=K,width=5);d.arc((X(x),Y(y-3),X(x+4),Y(y+3)),150,60,fill=K,width=4)
   for q in(0,2.4):d.arc((X(x-9-q),Y(y-4-q),X(x-3+q),Y(y+4+q)),130,230,fill=K,width=3)
  if k==2:
   for a in range(3):
    for b in range(3):d.rectangle((X(x-4+a*3),Y(y-5+b*3),X(x-2.4+a*3),Y(y-3.4+b*3)),fill=K)
   d.line((X(x+6),Y(y+6),X(x+1),Y(y-.5)),fill=K,width=8)
 t(-13,11,'5-10-25',7,1);t(-13,24,'U.S.',6.2,1);t(-13,31.4,'COINS',6.2,1);t(-13,38.8,'ONLY',6.2,1);t(48,48,'COIN RELEASE',5.2,1)
 d.rounded_rectangle((X(-86),Y(65),X(86),Y(128)),3*Q,fill=W);d.rectangle((X(-83),Y(68),X(-2),Y(84)),fill=B);d.rectangle((X(-2),Y(68),X(83),Y(84)),outline=B,width=9)
 d.ellipse((X(-81),Y(70),X(-69),Y(82)),outline=(255,255,255,255),width=5);t(-77.2,71.3,'U',9,1,(255,255,255,255));t(-66,70.4,'ULTOR Telephone',7,1,(255,255,255,255));t(-66,78,'A Stilwater company',3.6,0,(255,255,255,255))
 for j,s in enumerate(('0+ and 1+ calls are handled by ULTOR TELEPHONE','where authorized. Other long distance companies','serving this area can be reached from this phone','by dialing the access code provided by them.')):t(0,70+j*3.1,s,2.7,0,R if j==2 else B)
 for x,hd,ls in((-83,'Local calls',('Deposit 25c before','dialing','Change not provided','','Repair Service','           611')),(-40,'Station-to-Station calls',('Local.............Number','Toll  Within this Area','Code      1+ Number','Toll  Outside this Area','Code      1+ Area Code')),(4,'Calling Card, Collect,',('Person to Person calls','Within this Area Code','        0+ Number','Outside this Area Code','0+ Area Code + Number')),(47,'Directory Assistance',('Charges may apply','Within this Area Code','          1+ 555-1212','Dial 911','for Emergency Help'))):
  t(x,87,hd,3.9,1,B);d.line((X(x-2),Y(87),X(x-2),Y(124)),fill=B,width=2)
  for j,s in enumerate(ls):t(x,92+j*4.9,s,3.8,j>2 and x==47,R if s=='Dial 911' else K)
 t(-20,122.6,'OPERATOR ASSISTED TOLL CALLS FROM THIS PHONE',3.4,1)
 d.rounded_rectangle((X(-86),Y(298),X(86),Y(341)),3*Q,fill=W);t(-72,299,'OUT OF CHANGE?',14,1,R);t(-64,314,'You can charge this call to a calling card',5.4);t(-34,320,'DIAL 0 + NUMBER',6,1);t(-52,326.6,'OPERATOR ASSISTED RATES APPLY',5,0,G);d.ellipse((X(-46),Y(332.4),X(-38),Y(340.2)),outline=B,width=4);t(-43.6,333,'U',6.4,1,B);t(-35,332,'ULTOR Telephone',7,1,B)
 a=np.array(i,'f');return a[...,:3],a[...,3]/255
def plate(p,w):
 x,y=p.x,769.6-p.z;c,r,m,h,s=brushed(p,w,(168,168,164),.27,4.,.8);G0,G1,G2,G3,G4=G_(p);col,al=once('card',cardim);A_=look(al,7.,x+95,y);C_=cv.remap(col,np.float32((x+95)*7),np.float32(y*7),cv.INTER_LINEAR)
 box=lambda a,b,cx,cy,rr=3.:np.hypot(np.maximum(np.abs(x-cx)-a+rr,0),np.maximum(np.abs(y-cy)-b+rr,0))+np.minimum(np.maximum(np.abs(x-cx)-a+rr,np.abs(y-cy)-b+rr),0)-rr
 d1,d2,d3=box(86,31.5,0,96.5),box(86,21.5,0,319.5),box(27,22,-63,30,1.);H=np.zeros(p.shape,'f')
 for d,a in((d1,1.),(d2,1.),(d3,.4)):H=H+a*(1.1*ga(d-2.4,1.5)-.8*step(d,.7,-.5));kk=ga(d,.55);c=mix(c,.75*kk,(30,29,27));m=m*(1-.6*kk)
 H=H-.9*ga(y-57,1.4)*step(np.abs(x),94,90) # fold between the coin panel and the plate
 win=step(np.minimum(d1,d2),.5,-.3);A_=A_*(1-.0*win);c=c*(1-A_)[...,None]+C_*A_[...,None];m=m*(1-A_);r=r*(1-A_)+(.24*win+.5*(1-win))*A_;s=s*(1-.9*A_)[...,None]+folds(p,H)
 d=np.hypot(x-3,y-56.5);kk=step(d,1.8,1.3);c=mix(c,kk,(16,16,16));m=m*(1-kk)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);q=soil(p);steel=1-A_
 # scratches fan out from the coin slot, keys and lever leave their own
 g=np.random.default_rng(8);S_=np.zeros(p.shape,'f')
 for i in range(120):
  if i<70:a,b,t,l=-24+g.normal(0,7),31+g.normal(0,14),g.normal(1.57,.6),g.uniform(4,24)
  else:a,b,t,l=g.uniform(-88,88),g.uniform(135,292),g.uniform(0,3.14),g.uniform(6,42)
  u=(x-a)*np.cos(t)+(y-b)*np.sin(t);v=-(x-a)*np.sin(t)+(y-b)*np.cos(t);S_=np.maximum(S_,g.uniform(.3,1)*step(np.abs(v),.34,.08)*step(np.abs(u),l/2,l/2-2))
 c=mix(c,.55*S_*steel,(214,214,210));r=r+.12*S_;s=s+folds(p,-.10*S_);c=mix(c,.30*S_*A_,(238,237,230))
 fm=step(q.hand+.25*G2,.25,.9);r=r+.10*fm*steel;c=mix(c,.20*fm*steel,(128,124,114));c=mix(c,.30*step(G0+.7*G1,-.2,1.5)*steel,(134,132,124));pol=ga(np.hypot(x-3,(y-228)*.8),62)*steel;r=r-.05*pol
 ed=np.minimum(np.minimum(94.6-np.abs(x),y),346.2-y);c=mix(c,.6*step(ed+1.5*G4+1.2*G3,5,.5),(48,43,35));r=r+.2*step(ed,4,.5)
 # cards: yellowed rim, water mark, rubbed print
 yl=step(np.maximum(d1,-99)*(d1<1)+np.where(d1<1,0,-99),-7,0)+step(np.where(d2<1,d2,-99),-7,0);c=mix(c,.42*sat(yl+.3*step(G1,-.5,1.))*A_*(y>60),(196,166,108));wa=np.hypot(x+86,(y-341)*1.3)-46-5*G2-2*G3;c=mix(c,.6*ga(wa,1.3)*win*(y>290),(136,98,54));c=mix(c,.16*step(wa,0,-6)*win*(y>290),(180,146,92));old=step(G4+.8*G3+.5*G2,1.3,2.1)*A_;c=mix(c,.5*old,(214,210,198))
 # sticker of a card company, torn off, on the right of the keys
 e=np.maximum(np.abs(x-66)-21,np.abs(y-215)-34)+2.*G3+1.2*G4;tr=step((x-66)*.5+(y-215)*.55+9*G2+5*G3,6,-4);st=step(e,.6,-.6);c=mix(c,.92*st*tr,(206,176,58));c=mix(c,.85*st*(1-tr),(176,170,156));m=m*(1-st);r=r*(1-st)+.62*st;L=once('stick',stick);v=look(L,8.,x-45,y-181);c=mix(c,.9*v*st*tr,(148,30,32));s=s+folds(p,.35*st*tr)
 return dirt(p,q,c,sat(np.clip(r,.14,.9)),sat(m),h,s,grime=(58,51,41),dust=(140,134,120))
def stick():
 i=Image.new('L',(336,544),0);d=ImageDraw.Draw(i)
 for y,t,z,b in((14,'COLLECT',62,1),(80,'CALLS',74,1),(160,'DIAL',50,1),(214,'*88',150,1),(382,'POR COBRAR',44,1),(436,'MARQUE *88',46,1)):f=fnt(b,z);d.text(((336-d.textlength(t,font=f))/2,y),t,255,font=f)
 return np.array(i,'f')/255
def bare(p,w,tone,rough,dirtk=.6):
 c,r,m,h,s=brushed(p,w,tone,rough,3.,.7);G0,G1,G2,G3,G4=G_(p)
 if w:p.ao=np.maximum(p.ao,.42);q=soil(p);e=step(.6*G3+.6*G4+.5*G2,.3,2.4);c=mix(c,.85*dirtk*e,(98,88,72));r=r+.22*e;m=m*(1-.4*e);sx=step(q.scr,.4,.9);c=mix(c,.35*sx,(208,206,200));return dirt(p,q,c,sat(np.clip(r,.1,.9)),sat(m),h,s,grime=(52,46,37),dust=(140,133,118))
 return c,r,m,h,s
def chrome(p,w):
 c,r,m,h,s=bare(p,w,(186,185,182),.16,.45)
 if p.key.startswith('lock') or p.key.startswith('side lock'):
  a,b=(p.x+37,p.z-303) if p.key.startswith('lock') else (p.y-128,p.z-610);kk=np.maximum(step(np.hypot(a,b+1),2.2,1.7),step(np.maximum(np.abs(a)-.8,np.abs(b-1.6)-3.4),.4,-.2));c=mix(c,kk,(12,12,12));m=m*(1-kk);r=r+.5*kk
 if p.key.startswith('eye'):kk=step(np.hypot(p.x+76,p.z-512),6.6,6.);c=mix(c,kk,(10,10,10));m=m*(1-kk);r=r+.6*kk
 return c,r,m,h,s
def steel(p,w):
 c,r,m,h,s=bare(p,w,(160,160,156),.32)
 if p.key.startswith('slot'):d=np.hypot((p.x+24)/1.75,np.maximum(np.abs(p.z-739)-11,0));kk=step(d,1.1,.8);c=mix(c,kk,(8,8,8));m=m*(1-kk);r=r+.5*kk;c=mix(c,.5*ga(d-1.3,.5),(214,213,208))
 if p.key.startswith('screw'):
  q=np.min([np.abs(np.hypot(p.x-a,p.y-b)) for a,b in((-150,-70),(150,-70),(-150,60),(150,60))],0);kk=step(q,2.1,1.7)*step(p.N[...,2],.5,.8);c=mix(c,.9*kk,(24,20,16));m=m*(1-kk)
  if w:G=G_(p);e=step(G[4]+.6*G[3]+.6,.1,1.1);c=mix(c,.75*e,(112,72,46));m=m*(1-.75*e);r=r+.3*e
 return c,r,m,h,s
def door(p,w):
 c,r,m,h,s=bare(p,w,(166,165,161),.22,.5)
 if w:G0,G1,G2,G3,G4=G_(p);k=step(-p.z+4*G3,-262,-236);c=mix(c,.35*k,(120,112,98));r=r+.15*k;d=np.hypot((p.x+58)/1.5,p.z-335)+2*G3;s=s+folds(p,-2.2*ga(d,9.));dr=step(soft(77,p.x/9,p.z/170),.9,2.)*step(p.z,372,300);c=mix(c,.4*dr,(108,98,82));r=r+.15*dr
 return c,r,m,h,s
def flap(p,w):
 c,r,m,h,s=bare(p,w,(158,157,153),.28)
 def im():
  i=Image.new('L',(310,620),0);d=ImageDraw.Draw(i)
  for y,t,z in((370,'PUSH',74),(446,'FOR',74),(522,'COIN',74)):f=fnt(1,z);d.text(((310-d.textlength(t,font=f))/2,y),t,255,font=f)
  d.line((155,330,155,120),fill=255,width=14);d.polygon([(155,60),(120,140),(190,140)],fill=255);return np.array(i,'f')/255
 v=look(once('flap',im),10.,p.x-50.5,317-p.z)*step(-p.N[...,1],.6,.9);c=mix(c,(.92-.3*w)*v,(26,25,24));m=m*(1-.7*v);r=r+.3*v;s=s+folds(p,-.3*v)
 return c,r,m,h,s
def keyim():
 "Twelve key tops, 70 by 90 mm, 12 pixels per mm."
 i=Image.new('L',(840,1080),0);d=ImageDraw.Draw(i)
 for j,(l,n_) in enumerate((('','1'),('ABC','2'),('DEF','3'),('GHI','4'),('JKL','5'),('MNO','6'),('PRS','7'),('TUV','8'),('WXY','9'),('','*'),('OPER','0'),('','#'))):
  X,Y=(13+22*(j%3))*12,(12+22*(j//3))*12;f=fnt(1,44);d.text((X-d.textlength(l,font=f)/2,Y-78),l,255,font=f);f=fnt(1,96 if l else 120);d.text((X-d.textlength(n_,font=f)/2,Y-(42 if l else 68)),n_,255,font=f)
 return np.array(i,'f')/255
def key(p,w):
 c,r,m,h,s=bare(p,w,(164,163,159),.26,.4);v=look(once('keys',keyim),12.,p.x-3+3+35,580-p.z)*step(-p.N[...,1],.6,.9);c=mix(c,(.95-.25*w)*v,(20,20,20));m=m*(1-.8*v);r=r+.3*v;s=s+folds(p,-.18*v);return c,r,m,h,s
def handset(p,w):
 G0,G1,G2,G3,G4=G_(p);a=sc1(p,'Plastic010','Roughness',3,5);x,y,z=p.x,p.y,p.z;c=full(p,(25,25,26))*(1+.02*a)[...,None];r=.22+.02*a;m=np.zeros(p.shape,'f');h=.55+.01*a;s=p.slope('Plastic010',3.,1.4,5)
 if p.key.startswith('cap'):
  bk=step(p.N[...,1],.7,.95);H=np.zeros(p.shape,'f')
  for i in range(19):
   rr=0 if i<1 else 8. if i<7 else 16.;t=i*1.0472 if i<7 else (i-7)*.5236;H=np.maximum(H,step(np.hypot(x-rr*np.cos(t),z-631.6-rr*np.sin(t)),1.7,1.2)*bk)
  c=mix(c,.95*H,(6,6,6));s=s+folds(p,-.8*H)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);q=soil(p);seam=ga(y-(Y0_-6.),.45)*(p.key.startswith('grip'));c=mix(c,.6*seam,(8,8,8));s=s+folds(p,-.3*seam)
 dl=step(.7*G2+.5*G1+.35*G3+1.1*ga(z-541,70),.2,1.5);c=mix(c,.42*dl,(49,48,45));r=r+.20*dl;e=1.5*p.crest+.5*G3+.4*G4;wr=step(e,.9,1.6);c=mix(c,.6*wr,(88,86,80));r=r+.12*wr;sx=step(q.scr,.34,.85);c=mix(c,.5*sx,(100,98,92));r=r+.12*sx
 for a_,b_,l,t_ in((-6,600,26,1.2),(4,500,40,.9),(10,575,18,-.4),(-9,470,22,.2)):u=(x-a_)*np.cos(t_)+(z-b_)*np.sin(t_);v=-(x-a_)*np.sin(t_)+(z-b_)*np.cos(t_);kk=step(np.abs(v),.6,.15)*step(np.abs(u),l/2,l/2-5)*step(-p.N[...,1],.4,.8);c=mix(c,.7*kk,(122,119,112));s=s+folds(p,-.35*kk)
 return dirt(p,q,c,sat(np.clip(r,.16,.9)),m,h,s,grime=(54,49,41),dust=(126,120,106))
Y0_=55.
def sleeve(p,w):
 G0,G1,G2,G3,G4=G_(p);c=full(p,(52,112,132))*(1+.03*G4)[...,None];r=.5+.02*G4;m=np.zeros(p.shape,'f');h=.5+.01*G4;s=folds(p,.25*np.sin(p.z*2.1)*step(p.z,402,398)+.05*G4)
 if w:p.ao=np.maximum(p.ao,.45);k=step(G3+.6*G4+.5*G2,.0,1.5);c=mix(c,.5*k,(62,72,70));r=r+.15*k
 return c,sat(r),m,h,s
def cord(p,w):
 L,A_=(p.v,p.u) if np.ptp(p.v)>np.ptp(p.u) else (p.u,p.v);G0,G1,G2,G3,G4=G_(p);f=(L/3.4+A_/28.3)%1;t=np.abs(f-.5)*2;H=.75*np.sqrt(np.clip(1-t**2,0,1));gr=step(t,.78,.97);b=sc1(p,'Metal041A','Roughness',2.,4);c=full(p,(152,149,142))*(1+.03*b)[...,None];r=.30+.03*b;m=np.ones(p.shape,'f');h=.55-.2*gr;c=mix(c,.8*gr,(38,35,30));m=m*(1-.5*gr);r=r+.3*gr;s=folds(p,H)
 if w:p.ao=np.maximum(p.ao,.45);k=step(G2+.6*G3,.1,1.5);c=mix(c,.42*k,(94,85,70));r=r+.18*k;m=m*(1-.3*k);ru=step(G2+.7*G3+.4*G4+.5*step(p.z,70,10),1.1,1.8);c=mix(c,.55*ru,(112,76,50));m=m*(1-.6*ru);r=r+.2*ru
 return c,sat(r),sat(m),sat(h),s
if __name__=='__main__':run(globals())
