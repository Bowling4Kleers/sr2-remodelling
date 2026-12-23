"""Worn cord jackets, one unique atlas per desk, and the wall plates. Dirt follows the settled route: floor, desk and handled ends differ."""
import sys,cv2 as cv,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from pbr import write_set
import scans as sc,cords as K
cv.setNumThreads(2)
D=Path(__file__).resolve().parent;sat=lambda a:np.clip(a,0,1);n=sc.norm
def cordset(b):
 rows,_=K.strips(b);TW,TH,PI,US=K.TW,K.TH,K.PITCH,K.USE;span=TW-48;ppm=span/K.RUN/1000 # pixels per game mm along the cord
 sets={w:[np.zeros((TH,TW,3),'f')+90,np.full((TH,TW),.6,'f'),np.full((TH,TW),.5,'f'),np.ones((TH,TW),'f'),np.zeros((TH,TW,2),'f')] for w in('clean','worn')}
 for ki,k in enumerate(K.kinds(b)):
  US=K.use(k);PH=int(K.tall(k)*PI)
  q=K.R[b][k];p,s,t,A,B=K.frames(q['points']);L=s[-1];N=int(np.ceil(L/K.RUN*span));g=np.random.default_rng(40*int(b)+ki);x=(np.arange(-8,N+40)+.5)/span*K.RUN;W=len(x);xs=np.clip(x,0,L)
  z=np.interp(xs,s,p[:,2]);az,bz=[np.interp(xs,s,a[:,2]) for a in(A,B)];th=2*np.pi*(np.arange(US)+.5)/US;up=np.cos(th)[:,None]*az+np.sin(th)[:,None]*bz
  def S(id,kind='Opacity',m=1.,i=0):
   # a scan is shorter than a cord. Fresh pieces of it, each from another place, size and way round, are laid one after another, so no stain comes back
   gs=np.random.default_rng([i,ki,int(b),len(id)]);a=None;x0=0;H=2*US+24;blend=int(60*ppm)
   while x0<W:
    l=int(gs.uniform(210,420)*ppm);z_=float(gs.choice((.8,1.,1.27)));q_=sc.grab(id,kind,l+blend,H,6.1/ppm*m*z_,ox=int(gs.integers(9999)),oy=int(gs.integers(9999))).astype('f')
    for ax in(0,1):
     if gs.random()<.5:
      q_=np.flip(q_,ax)
      if q_.ndim==3:q_=q_*np.array([1,-1] if ax==0 else [-1,1],'f')
    if a is None:a=np.zeros((H,W)+q_.shape[2:],'f')
    e=min(W,x0+l+blend);w_=np.ones(l+blend,'f')
    if x0:k_=np.linspace(0,1,blend,dtype='f');w_[:blend]=k_*k_*(3-2*k_)
    w_=w_[:e-x0].reshape(1,-1,*[1]*(a.ndim-2));a[:,x0:e]=a[:,x0:e]*(1-w_)+q_[:,:e-x0]*w_;x0+=l
   f=np.linspace(0,1,24,dtype='f').reshape(-1,1,*[1]*(a.ndim-2));a[:24]=a[:24]*f+a[2*US:]*(1-f);a=a[:2*US];return a.reshape(US,2,*a.shape[1:]).mean(1)
  def wander(mm,seed=0):
   m=max(4,int(L*1000/mm));v_=np.random.default_rng(seed+9*ki+int(b)).standard_normal(m);return np.interp(xs,np.linspace(0,L,m),v_)[None].astype('f')
  black=k in('pc_power','mouse');base=np.array([74,77,84] if k=='mouse' else [206,198,178] if k=='keyboard' else [34,34,35] if black else [212,205,186] if k=='strip' else [206,197,173],'f')
  c=np.zeros((US,W,3),'f')+base+(n(S('Plastic013B','Color'))*(1. if black else 1.6)+wander(260)*1.4)[...,None]
  rough=(.40 if black else .42)+.05*n(S('Plastic013B','Roughness'))+.025*wander(140,3);sl=sc.relief(S('Plastic010','Normal',1.4)+.4*S('Plastic004','Normal',2.4),4);h=.5+.012*n(S('Plastic004','Height',1.6))
  # extrusion lines and the faint lay of the twisted conductors under the jacket
  lay=np.sin(3*(th[:,None]+2*np.pi*xs/.11));h=h+.010*lay+.006*np.repeat(g.standard_normal((US,1)),W,1)
  # legend printed along the jacket, as on the photographed cords, repeated every 0.45 m
  mark=Image.new('L',(W,US),0);d=ImageDraw.Draw(mark);line={'video':'STYLE 20276  80°C  30V  VW-1  SHIELDED  COMPUTER CABLE','monitor_power':'SVT  60°C  3/C  18AWG (0.824mm²)  300V  VW-1','strip':'SJT  60°C  3/C  14AWG (2.08mm²)  300V  VW-1','pc_power':'SJT  60°C  3/C  18AWG (0.824mm²)  300V  VW-1  FT-1','keyboard':'AWM 2464  80°C  300V  28AWG  VW-1','mouse':'AWM 2464  80°C  300V  28AWG  VW-1'}[k];thin=K.tall(k)<1;hl=10 if thin else 14
  f_=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',26);tw=int(d.textlength(line,font=f_))
  for i in range(int(L/.45)+1):
   im=Image.new('L',(tw+4,34),0);ImageDraw.Draw(im).text((2,1),line,255,font=f_);im=im.resize((int((tw+4)*hl/14),hl),Image.LANCZOS);mark.paste(im,(int((.12+.45*i)/K.RUN*span),US//4-hl//2))
  ink=np.asarray(mark,'f')/255;tone=np.array([150,148,142] if black else [96,92,84],'f')
  cc=c*(1-.75*ink[...,None])+.75*ink[...,None]*tone
  ao=np.ones((US,W),'f')
  # --- wear
  film=sat(S('SurfaceImperfections016',i=1)*1.5);speck=sat(S('SurfaceImperfections014',i=2)*1.5);lint=S('SurfaceImperfections013',i=3);blot=n(S('SurfaceImperfections008',m=1.4,i=4));hair=np.maximum(S('Scratches003',i=5),.9*S('Scratches002',i=6));touch=S('Fingerprints002',m=1.35,i=7)
  floor=sat((.045-z)/.03)[None];dz=.16 if b=='4' else 0;desk=sat((z-.72-dz)/.02)[None]*sat((.80+dz*.75-z)/.02)[None];end=np.exp(-np.minimum(xs,L-xs)/.09)[None];top=sat(.25+.95*up);under=sat(-up)
  age=sat(.38+.13*wander(420,11)+.10*blot*.5+.18*desk+.12*n(S('Plastic018B','Color',m=1.15,i=8)))
  c=c*(1-ink[...,None]*(.75*sat(.95-.35*floor-.45*sat(hair*2)+.15*wander(60,8)))[...,None])+tone*(ink*.75*sat(.95-.35*floor-.45*sat(hair*2)+.15*wander(60,8)))[...,None]
  if not black:c=c*(1-age[...,None]*np.array([.075,.115,.235],'f'))
  else:c=c+age[...,None]*np.array([10,9.5,8],'f') # black PVC greys as its plasticiser blooms
  dirt=sat(floor*(.48+.35*under+.34*sat(wander(170,5)+.3))*(.45+.9*film)+.30*end*(.3+touch)+.10*film)
  # places where shoes and chair casters have run over the cord
  run=np.zeros(W,'f')
  for a in g.uniform(.1,L-.1,max(6,int(L*7))):run=np.maximum(run,g.uniform(.5,1)*np.exp(-(abs(xs-a)/g.uniform(.006,.02))**3))
  run=(run[None]*floor)*sat(.35+.8*up)*sat(.45+.45*blot+.7*hair)
  dust=sat(top*(.52*floor+.34*desk+.16)*(.35+.85*film+.25*speck)+.5*sat(lint-.22)*(.3+.7*top)*(.4+.6*floor))
  sc_=sat((.35+.65*floor)*(1.1*hair)*(.4+.6*sat(wander(90,17)+.5)))
  mud=np.array([84,72,56],'f');grey=np.array([139,131,117],'f');scuff=np.array([38,36,34] if not black else [96,93,87],'f')
  for a,tone_,kf in((dirt,mud if not black else np.array([92,83,68],'f'),.62 if not black else .45),(run,scuff,.62),(dust,grey,.48 if not black else .52)):c=c*(1-kf*a[...,None])+kf*a[...,None]*tone_
  c=c+(sc_*(18 if not black else 34))[...,None]*np.array([1,.99,.95],'f')*(1 if not black else .8)
  rw=np.clip(rough+.24*dust+.14*dirt+.10*run-.14*end*sat(touch*1.6)+.10*sc_+.03*blot-.05*(1-floor),.16,.96);hw=h+.010*dust*speck-.02*sc_-.012*run
  slw=sl*(1-.35*end[...,None])
  for i in range(int(np.ceil(L/K.RUN))):
   y=int(rows[k]*PI)+i*PH;x0=i*span;m=min(TW,W-x0);r_=np.arange(-4,PH-4)%US
   for w,vals in(('clean',(cc,rough,h,ao,sl)),('worn',(c,rw,hw,ao-.18*dirt*under,slw))):
    for a,o in zip(vals,sets[w]):
     o[y:y+PH,:m]=a[r_,x0:x0+m]
     if m<TW:o[y:y+PH,m:]=o[y:y+PH,m-1:m]
 for w,root in(('clean',D/'Clean'),('worn',D)):
  c,r,h,ao,sl=sets[w];write_set(root,'Cord'+b,c,r,0*r,sat(h),sat(ao),2.2,slope=sl)
def plates():
 w=h=2048;U=((np.arange(w)+.5)/w*150)[None]%75-37.5;Z=62.5-((np.arange(h)+.5)/h*125)[:,None];U=np.repeat(U,h,0).astype('f');Z=np.repeat(Z,w,1).astype('f');two=np.arange(w)[None]>=w//2
 g=np.random.default_rng(77);s=6.1*1.46*62.5/1024;S=lambda id,kind='Opacity',m=1.,i=0:sc.grab(id,kind,w,h,s*m,ox=517*i,oy=701*i)
 noise=lambda a,b_:cv.resize(g.standard_normal((b_,a),dtype='f'),(w,h),interpolation=cv.INTER_CUBIC)
 edge=lambda a,b_:np.maximum(abs(U)-a,abs(Z)-b_)
 ins=edge(17.1,34)<0;c=np.where(ins[...,None],np.array([224,213,186],'f'),np.array([221,212,191],'f'))+(n(S('Plastic013B','Color'))*1.5)[...,None]
 r=.38+.045*n(S('Plastic013B','Roughness'))+.02*noise(6,5);sl=sc.relief(S('Plastic004','Normal',2.4),7);hh=.5+.01*n(S('Plastic004','Height',1.6));ao=1-.55*np.exp(-abs(edge(17.1,34))/.5)
 for q in(19.05,-19.05):
  for a,b_,ww,hh_ in((-6.35,4,2.2,8.3),(6.35,4,2,6.8),(0,-7.9,5,5)):ao=np.minimum(ao,1-.5*np.exp(-np.maximum(np.maximum(abs(U-a)-ww/2,abs(Z-q-b_)-hh_/2),0)/.45))
 write_set(D/'Clean','Plate',c,r,0*r,sat(hh),ao,2.2,slope=sl)
 film=sat(S('SurfaceImperfections016',i=1)*1.5);speck=sat(S('SurfaceImperfections014',i=2)*1.5);lint=S('SurfaceImperfections013',i=3);blot=n(S('SurfaceImperfections008',m=1.4,i=4));hair=np.maximum(S('Scratches003',i=5),.9*S('Scratches002',i=6));touch=S('Fingerprints002',m=1.35,i=7);stain=n(S('Plastic018B','Color',m=1.15,i=2))
 seam=np.exp(-abs(edge(17.1,34))/.55);rim=np.exp(-np.maximum(-edge(34,56),0)/2.2);foot=sat((-Z-20)/36);head=sat((Z-46)/9)
 holes=np.zeros((h,w),'f');fan=np.zeros((h,w),'f');stab=np.zeros((h,w),'f')
 for q in(19.05,-19.05):
  for a,b_,ww,hh_ in((-6.35,4,2.2,8.3),(6.35,4,2,6.8),(0,-7.9,5,5)):holes=np.maximum(holes,np.exp(-np.maximum(np.maximum(abs(U-a)-ww/2,abs(Z-q-b_)-hh_/2),0)/.8))
  sc_=np.hypot(U,abs(Z)-48.4);holes=np.maximum(holes,.8*np.exp(-abs(sc_-3.55)/.28)) # dirt in the ring round each plate screw
  fan=np.maximum(fan,np.exp(-(np.hypot(U/12,(Z-q)/13))**4)*(1. if q<0 else .75))
  # stabs of plug blades that missed the slots
  for _ in range(26):
   a,b_=g.normal(0,7),q+g.normal(-1,6);an=g.normal(1.5,.35);l=g.uniform(1,5);d1=(U-a)*np.cos(an)+(Z-b_)*np.sin(an);d2=-(U-a)*np.sin(an)+(Z-b_)*np.cos(an);stab=np.maximum(stab,g.uniform(.4,1)*np.exp(-(d2/.13)**2)*(abs(d1)<l)*(two==(g.random()<.5)))
 # an old arc mark beside one hot slot
 arc=np.exp(-(np.hypot((U-7.6),(Z+13.2)*.8)/3.4)**1.6)*two*(.6+.5*film)
 age=sat(.42+.14*noise(5,6)+.12*stain+.16*ins);dirt=sat(.80*seam+.62*holes+.42*rim*(.5+film)+.38*foot*film+.42*fan*(.25+touch)+.10*film);dust=sat(.55*head*(.4+film)+.30*foot*(.3+speck)+.45*sat(lint-.25)+.14*film)
 scr=sat(.42*hair+.8*stab+.25*fan*hair)
 drip=np.exp(-(((U-22-1.2*np.sin(Z*.12))/1.5)**2))*sat((Z+58)/20)*(Z<30)*(~two)*(.5+.5*film);c=c*(1-age[...,None]*np.array([.075,.10,.165],'f'))
 for a,t_,kf in((dirt,np.array([82,68,50],'f'),.66),(dust,np.array([140,131,116],'f'),.45),(.8*arc,np.array([44,34,26],'f'),.85),(drip,np.array([120,96,62],'f'),.30)):c=c*(1-kf*a[...,None])+kf*a[...,None]*t_
 c=c+(scr*16)[...,None]*np.array([1,.97,.9],'f')-(stab*26)[...,None]
 r=np.clip(r+.26*dust+.20*dirt+.10*scr-.11*fan*sat(touch*1.8)+.035*blot+.2*arc,.14,.95)
 write_set(D,'Plate',c,r,0*r,sat(hh+.006*dust-.02*scr-.05*stab),sat(ao-.12*dirt),2.6,slope=sl)
def strip():
 """Surge strip housing. The atlas is 300 mm square; every texel knows its place on the case (see strip.py)."""
 N=4096;k=N/300;U=((np.arange(N,dtype='f')+.5)/k)[None].repeat(N,0);W=(300-(np.arange(N,dtype='f')+.5)/k)[:,None].repeat(N,1)
 top=W>232;spare=W<31;bot=(W<99)&~spare;end=(W>=99)&(W<143);sideL=(W>=143)&(W<187);sideR=(W>=187)&~top;side=sideL|sideR|end
 Y=U-150;Xx=np.where(top,265-W,np.where(bot,W-66,28.7));Zz=np.where(sideR,W-190,np.where(sideL,W-146,np.where(end,W-102,np.where(top,36,0))))
 X=np.where(end,np.where(U<80,U-40,U-120),Xx)
 Y=np.where(end,np.where(U<80,-149.,149.),Y);X=np.where(sideL,-28.7,X) # ends and the left side know which way they face
 g=np.random.default_rng(610);s=6.1/k;S=lambda id,kind='Opacity',m=1.,i=0:sc.grab(id,kind,N,N,s*m,ox=733*i,oy=911*i)
 noise=lambda a,c:cv.resize(g.standard_normal((c,a),dtype='f'),(N,N),interpolation=cv.INTER_CUBIC);ex=lambda d,w:np.exp(-np.maximum(d,0)/w)
 blades=[-32.5+28.5*i for i in range(6)];slot=np.full((N,N),9e9,'f')
 for y in blades:
  for x,yy,ww,hh in((-6.35,y,2.2,8.3),(6.35,y,2,6.8),(0,y+11.9,5,4.6)):slot=np.minimum(slot,np.maximum(abs(X-x)-ww/2,abs(Y-yy)-hh/2))
 slot=np.where(top,slot,99);sw=np.where(top,np.maximum(abs(X)-7.3,abs(Y+93)-13.25),99);lip=np.where(top,abs(-54-10*np.sqrt(np.clip(1-(X/20.1)**2,0,1))-Y),99)
 c=np.array([221,216,201],'f')+(n(S('Plastic013B','Color'))*1.5)[...,None];r=.42+.05*n(S('Plastic013B','Roughness'))+.02*noise(9,9);sl=sc.relief(S('Plastic004','Normal',1.8),8.5);h=.5+.012*n(S('Plastic004','Height',1.4))
 ao=1-.6*ex(slot,.45)-.45*ex(abs(sw),.6)*(sw<4)-.5*ex(abs(Zz-14.4)-.35,.35)*side
 # lettering, reading from the cord end as on the photographed strip
 ink=Image.new('L',(N,N),0);d=ImageDraw.Draw(ink);F=lambda mm,b_=0:ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if b_ else 'arial.ttf'),int(mm*k*1.38))
 def text(t,x,y,mm,b_=0):
  f_=F(mm,b_);w=int(d.textlength(t,font=f_))+6;im=Image.new('L',(w,int(mm*k*1.7)),0);ImageDraw.Draw(im).text((3,0),t,255,font=f_);im=im.rotate(90,expand=True);ink.paste(im,(int((y+150)*k-im.width/2),int(N-(265-x)*k-im.height/2)))
 text('ULTOR',0,-131,3.8,1);text('OFF',0,-112.5,2.6);text('ON/RESET',0,-76.9,2.5);text('Protection',-1.6,-74.2,1.6);text('Working',-1.6,-72.,1.6)
 lab=(bot&(abs(X)<17)&(abs(Y)<44));f1,f2=F(3.4,1),F(2.1)
 for i,(t,f_) in enumerate((('ULTOR  SURGE PROTECTOR',f1),('MODEL SP-6    125V~  60Hz  15A  1875W MAX',f2),('FOR INDOOR USE ONLY.  DO NOT PLUG INTO ANOTHER',f2),('RELOCATABLE POWER TAP.  6 GROUNDED OUTLETS',f2),('RESETTABLE CIRCUIT BREAKER     MADE IN TAIWAN',f2),('S/N  0698-41137',f2))):d.text(((150-41)*k,N-(66+14.5-i*5)*k),t,255,font=f_)
 t_=np.asarray(ink,'f')/255
 film=sat(S('SurfaceImperfections016',i=1)*1.5);speck=sat(S('SurfaceImperfections014',i=2)*1.5);lint=S('SurfaceImperfections013',i=3);blot=n(S('SurfaceImperfections008',m=1.4,i=4));hair=np.maximum(S('Scratches003',i=5),.9*S('Scratches002',i=6));touch=S('Fingerprints002',m=1.35,i=7);stain=n(S('Plastic018B','Color',m=1.15,i=2))
 labc=np.array([198,197,190],'f')+(n(S('Plastic013B','Color',i=2))*1.6)[...,None]
 # the red lens over its neon lamp, the pilot lamp
 rk=spare&(U<48);led=spare&(U>=48)&(U<85);wall=spare&(U>=85);inn=sat((W-7.3)/6)*wall;red=np.array([128,30,14],'f')+(n(S('Plastic013B','Color',i=3))*2.5)[...,None];lamp_=np.array([104,30,20],'f')+(n(S('Plastic013B','Color',i=4))*2.)[...,None]
 # inside the switch and lamp openings: only the distant models, which have no opening, ever show these
 far_sw=top&(abs(X)<3.8)&(abs(Y+93)<8.8);far_led=top&(np.hypot(X-9.8,Y+72.6)<1.1)
 def lay(c):
  c=np.where(lab[...,None],labc,c);c=np.where((rk|far_sw)[...,None],red,c);c=np.where(far_led[...,None],lamp_,c);return np.where(led[...,None],lamp_,c)
 r=np.where(rk|led,.22+.03*noise(12,12),np.where(lab,.36+.03*n(S('Plastic013B','Roughness',i=2)),r));dark=np.array([52,51,50],'f')
 ao=ao*(1-.6*inn) # the plastic down inside the slots
 clean=lay(c)*(1-.88*inn[...,None]);cc=clean*(1-.9*t_[...,None])+.9*t_[...,None]*dark;hole=sat((-slot-.35)/.25)*top;cc=cc*(1-hole[...,None])+hole[...,None]*np.array([24,23,22],'f')
 write_set(D/'Clean','Strip',cc,r,0*r,sat(h),sat(ao),2.2,slope=sl*np.where(rk|led|lab,.3,1)[...,None])
 # --- wear: years on the floor under a desk
 flat=np.where(top,sat((25.5-abs(X))/9)*sat((146-abs(Y))/10),0);flat=flat*flat*(3-2*flat) # 1 on the open top, 0 where the case turns down, so both sides of that seam carry the same dirt
 case=~(rk|led|lab);ang=np.where(top,Y/30,Y/30);yel=sat(.74+.10*np.sin(Y/19+.7)+.07*np.sin(Y/7.3)+.12*stain*flat+.16*flat-.30*bot)
 w=clean*(1-(yel*case)[...,None]*np.array([.085,.150,.300],'f'))
 seam=ex(abs(Zz-14.4)-.3,.7)*side;low=sat((9-Zz)/9)*side;shoulder=np.where(top,sat((abs(X)-19)/7),0)+np.where(top,sat((abs(Y)-138)/8),0);shoulder=sat(shoulder+np.where(side,sat((Zz-27)/6),0))
 used=np.zeros((N,N),'f');stab=np.zeros((N,N),'f')
 for i,y in enumerate(blades):used=np.maximum(used,(1,.45,.7,.8,1,.3)[i]*np.exp(-(np.hypot(X/13,(Y-y-4)/13))**4)*top)
 for _ in range(130):
  i=int(g.choice(6,p=[.22,.12,.18,.18,.22,.08]));a=g.normal(0,7);b_=blades[i]+g.normal(2,7);an=g.normal(1.57,.4);l=g.uniform(1,5.5);x0,x1,y0,y1=[int(q) for q in((b_+150-8)*k,(b_+150+8)*k,N-(265-a+8)*k,N-(265-a-8)*k)]
  q=np.s_[max(0,y0):y1,x0:x1];d1=(X[q]-a)*np.cos(an)+(Y[q]-b_)*np.sin(an);d2=-(X[q]-a)*np.sin(an)+(Y[q]-b_)*np.cos(an);stab[q]=np.maximum(stab[q],g.uniform(.4,1)*np.exp(-(d2/.12)**2)*(abs(d1)<l))
 finger=np.exp(-(np.hypot(X/13,(Y+93)/19))**4)*top
 dirt=sat(wall*(.25+.35*film+.25*inn)+.82*seam*(.55+.6*film)+.75*ex(slot,.8)*top+.62*ex(abs(sw)-.1,1.)*(sw<6)+.55*ex(lip,2.2)*(.4+.8*film)*top+.85*low*(.45+.8*film)+.55*shoulder*flat*sat(.5*film+.25*blot+.3*noise(40,40))+.40*finger*(.25+1.1*touch)+.30*used*(.2+touch)+.34*film+.25*bot*film+.42*sat(noise(18,18)*.5+.25*blot-.15)*film*(flat+.6*side))
 dust=sat(flat*(.62+.30*blot*.5+.36*noise(6,6)*.5)*(.5+.8*film+.35*speck)*(1-.7*finger)*(1-.5*used)+.75*sat(lint-.2)*(flat+.3*side)+.10*speck)
 # shoe rubs across the case, and corners knocked back to brighter plastic
 rub=np.zeros((N,N),'f')
 for yy,wd,sl_ in((-22,5,.25),(63,8,-.3),(121,6,.15),(-128,7,.4)):rub=np.maximum(rub,np.exp(-(abs(Y-yy-sl_*(X if True else 0))/wd)**3)*np.where(top,sat((abs(X)-9)/15)*(X>0 if yy>0 else X<0),np.where(sideR if yy>0 else sideL,sat((Zz-10)/14),0)))
 rub=rub*sat(.25+.8*hair*1.6+.35*blot);scr=sat((.55*hair*(.5+.7*shoulder*np.where(top,flat,1))+.85*stab+.25*bot*hair*1.6));chip=sat((shoulder*(.55+.55*noise(70,70)+.3*blot)-.72)*3)*np.where(top,flat*4,1).clip(0,1)
 fade=sat(.93-.5*finger*sat(touch*1.6)-.9*hair-.25*sat(noise(26,26)));w=w*(1-(.9*t_*np.where(lab,.95,fade))[...,None])+(.9*t_*np.where(lab,.95,fade))[...,None]*dark
 for a,tone,kf in((dirt,np.array([84,70,52],'f'),.70),(rub,np.array([48,45,42],'f'),.62),(chip,np.array([206,194,166],'f'),.16),(dust,np.array([146,137,121],'f'),.62)):
  a=a*np.where(rk|led,.45,1);w=w*(1-kf*a[...,None])+kf*a[...,None]*tone
 w=w+(scr*17-stab*24)[...,None];w=w*(1-hole[...,None])+hole[...,None]*np.array([26,24,21],'f')
 w=w*(1-.88*inn[...,None])
 rw=np.clip(r+.27*dust+.17*dirt+.10*scr+.08*rub-.12*finger*sat(touch*1.8)-.06*used+.03*blot,.13,.95)
 # the switch is on: a neon lamp glows behind the lens, brightest over its two electrodes, held back by grime on top
 along=np.where(far_sw,Y+93,U-22);across=np.where(far_sw,X,np.where(W<19.5,W-14,3.4));e=sum(np.exp(-((along-q)/3.6)**2-(across/2.5)**2) for q in(-2.6,2.6));e=e/1.25;body=.30+.10*np.exp(-(along/7.)**2)
 heat=sat(e)[...,None];glow=np.array([232,62,10],'f')*body[...,None]*(1-heat)+np.array([255,176,84],'f')*heat;small=np.array([235,70,24],'f')*(.75 if True else 1)
 glow=np.where((rk|far_sw)[...,None],glow,np.where((led|far_led)[...,None],small,0))*(1-.55*sat(dirt*.9+.35*dust)-.10*sat(hair))[...,None]
 for l in range(4):
  z_=2048>>l;cv.imwrite(str(D/'game/textures'/f'Strip_LOD{l}_Emissive.png'),np.uint8(np.clip(cv.resize(glow.astype('f'),(z_,z_),interpolation=cv.INTER_AREA),0,255))[...,::-1])
 write_set(D,'Strip',w,rw,0*rw,sat(h+.008*dust*speck-.02*scr-.05*stab-.01*chip),sat(ao-.12*dirt),2.5,slope=(sl*np.where(rk|led|lab,.3,1)[...,None])*(1-.4*finger)[...,None])
def nickel():
 """Nickel plated blades and pins: bright wiped steel from a scan, dulled by tarnish and scored lengthwise by the contacts."""
 w=1024;S=lambda id,kind='Opacity',m=1.,i=0,turn=False:sc.tile(id,kind,w,m,517*i,701*i,turn);g=np.random.default_rng(9)
 tone=n(S('Metal049B','Color'));c=np.array([181,177,166],'f')+(tone*3.)[...,None];r=.27+.045*n(S('Metal049B','Roughness'));flat=.5+.002*g.standard_normal((w,w),dtype='f')
 write_set(D/'Clean','Nickel',c,r,0*r+1,flat,0*r+1,1.)
 film=sat(S('SurfaceImperfections016',m=.8,i=1)*1.5);blot=n(S('SurfaceImperfections008',m=.8,i=4));hair=np.maximum(S('Scratches003',i=5),.9*S('Scratches002',i=6))
 score=cv.GaussianBlur(g.standard_normal((w,1),dtype='f'),(1,3),0);score=sat(np.repeat(score,w,1)-.9)*sat(.5+.4*blot)
 dull=sat(.30+.20*blot+.35*film);c=c*(1-dull[...,None]*np.array([.20,.24,.33],'f'))+(score*16+hair*14)[...,None];r=np.clip(r+.20*dull-.05*score+.10*hair,.14,.7)
 write_set(D,'Nickel',c,r,0*r+1,sat(flat-.02*score-.015*hair),0*r+1,1.6)
def plugs():
 """The molded plugs. Shape detail comes from the sculpt; grain, dust, scuffs and handling follow the real position and curvature of each point."""
 b=np.load(D/'art/plugs_bake.npz');N=2048;tn=b['normal'].astype('f')*2-1;so=b['solid'].astype('f')*2-1;P=b['place'].copy();ao=b['ao'].astype('f');on=np.linalg.norm(b['solid'].astype('f'),axis=2)>.05
 which=np.clip(np.rint(P[...,0]/10),0,4).astype(int);P[...,0]-=which*10;P*=10 # real millimetres about each plug
 near=cv.distanceTransformWithLabels(np.uint8(~on),cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)[1];yy,xx=np.nonzero(on);look=np.zeros((near.max()+1,2),int);look[near[yy,xx]]=np.stack([yy,xx],1);fy,fx=look[near][...,0],look[near][...,1]
 fill=lambda a:a[fy,fx]
 so,P,ao,which=fill(so),fill(P),fill(ao),fill(which);tn=np.where(on[...,None],tn,np.array([0,0,1],'f'));so/=np.maximum(np.linalg.norm(so,axis=2,keepdims=True),1e-3)
 # curvature per mm: positive on crests and outer edges, negative in creases
 curve=np.zeros((N,N),'f')
 for ax in(0,1):
  dP=np.roll(P,-1,ax)-np.roll(P,1,ax);dN=np.roll(so,-1,ax)-np.roll(so,1,ax);l=(dP*dP).sum(2);curve+=np.where((l<.5)&(l>1e-5),(dP*dN).sum(2)/np.maximum(l,1e-4),0)
 curve=cv.GaussianBlur(np.clip(curve,-3,3),(0,0),1.2);crest=sat(curve/1.1);crease=sat(-curve/1.1)
 pick=np.abs(so).argmax(2);uvs=[(P[...,1],P[...,2]),(P[...,0],P[...,2]),(P[...,0],P[...,1])];U=np.choose(pick,[q[0] for q in uvs]);W=np.choose(pick,[q[1] for q in uvs])
 def S(id,kind='Opacity',m=1.,i=0):
  a=sc.raw(id,kind);k=9.*m;return cv.remap(a,np.float32((U*k+517*i+331*which+97*pick)%(a.shape[1]-1)),np.float32((W*k+701*i+173*which)%(a.shape[0]-1)),cv.INTER_LINEAR)
 film=sat(S('SurfaceImperfections016',i=1)*1.5);speck=sat(S('SurfaceImperfections014',i=2)*1.5);lint=S('SurfaceImperfections013',i=3);blot=n(S('SurfaceImperfections008',m=1.4,i=4));hair=np.maximum(S('Scratches003',i=5),.9*S('Scratches002',m=1.3,i=6));touch=S('Fingerprints002',m=1.35,i=7);stain=n(S('Plastic018B','Color',m=1.15,i=8))
 dark=(which==0)|(which==2);blue=which==4;t=P[...,1]
 base=np.where(dark[...,None],np.array([25,25,26],'f'),np.where(blue[...,None],np.array([47,69,110],'f'),np.array([208,200,178],'f')))
 grain=sc.relief(sc.grab('Plastic010','Normal',N,N,1.6)+.5*sc.grab('Plastic004','Normal',N,N,2.4),5.);tilt=tn[...,:2]/np.maximum(tn[...,2:],.2);flat=.5+.002*np.random.default_rng(5).standard_normal((N,N),dtype='f')
 c=base+(n(S('Plastic013B','Color'))*np.where(dark,.6,1.2))[...,None];r=np.where(dark,.33,np.where(blue,.37,.35))+.03*n(S('Plastic013B','Roughness'));deep=(.35+.65*sat(ao*1.25))[...,None]
 write_set(D/'Clean','Plug',c*deep,r,0*r,flat,sat(ao),1.,slope=tilt+grain)
 hold=sat(crest*.7+.25)*np.exp(-((t+24)/13)**2) # where fingers pull
 age=sat(.42+.16*stain+.10*blot);grime=sat((crease*.9+.55*sat(1-ao*1.15))*(.45+.8*film)+.22*hold*(.3+touch)+.07*film);dust=sat((.35*sat(so[...,2])+.45*crease)*(.25+.8*film+.25*speck)+.35*sat(lint-.3));rub=sat(crest*(.35+.9*sat(.5+.5*blot))*(.5+1.2*hair));scr=sat(hair*(.55+.5*sat(blot)))
 pale=~(dark|blue)
 c=np.where(pale[...,None],c*(1-age[...,None]*np.array([.06,.10,.20],'f')),np.where(dark[...,None],c+age[...,None]*np.array([7,6.6,6],'f'),c*(1-.10*age[...,None])+age[...,None]*9))
 for a,tone_,kd,kl in((grime,np.array([84,72,56],'f'),.30,.52),(dust,np.array([140,132,118],'f'),.30,.26)):k=(np.where(pale,kl,kd)*a)[...,None];c=c*(1-k)+k*tone_
 c=c+(rub*np.where(pale,-9,np.where(blue,20,15))+scr*np.where(pale,-14,17))[...,None]*np.array([1,.98,.94],'f')
 r=np.clip(r+.29*dust+.18*grime+.14*scr-.10*hold*(.4+touch)+.025*blot,.2,.92)
 write_set(D,'Plug',c*deep,r,0*r,sat(flat-.012*scr),sat(ao),1.6,slope=tilt+grain*(1-.4*sat(hold))[...,None])
for a in sys.argv[1:] or ['1','2','3','4','Plate','Strip','Plug','Nickel']:
 plates() if a=='Plate' else strip() if a=='Strip' else plugs() if a=='Plug' else nickel() if a=='Nickel' else cordset(a);print('painted',a,flush=True)
