"""Clean and worn surfaces of the mouse pad. Millimetres, x and y as the pad lies on the desk. Knit, rubber, stains, lint and scratches come from library scans."""
import sys,cv2 as cv,numpy as np
from pathlib import Path
from pbr import write_set
import scans as sc
cv.setNumThreads(4);D=Path(__file__).resolve().parent;sat=lambda a:np.clip(a,0,1);n=sc.norm
HX,HY,R=123.3,89.6,22.
def setup(W,sd):
 global w,h,k,U,Z,g,seed
 w,h=W,W*3//4;k=w/256.;seed=sd;g=np.random.default_rng(sd);Z,U=np.mgrid[:h,:w].astype('f');U=(U+.5)/k-128;Z=(h/2-Z-.5)/k
def S(id,kind,mm=8.9,i=0):
 """Library scan at mm scan pixels to a millimetre."""
 return sc.grab(id,kind,w,h,mm/k,ox=517*i+331*seed,oy=701*i+149*seed).astype('f')
def noise(a,b):return cv.resize(g.standard_normal((b,a),dtype='f'),(w,h),interpolation=cv.INTER_CUBIC)
blur=lambda a,s:cv.GaussianBlur(np.asarray(a,'f'),(0,0),max(.3,s*k))
def bell(a,b,sx,sz,r=0.):c,d=np.cos(r),np.sin(r);u=U-a;v=Z-b;return np.exp(-((c*u+d*v)/sx)**2-((c*v-d*u)/sz)**2)
def lay(c,a,col):a=np.asarray(a,'f')[...,None]*np.ones((h,w,1),'f');return c*(1-a)+a*np.asarray(col,'f')
def edge(i=0.):
 """Distance to the outline, positive inside."""
 r=R;a=np.maximum(abs(U)-(HX-i-r),0);b=np.maximum(abs(Z)-(HY-i-r),0);m=np.minimum(np.maximum(abs(U)-(HX-i-r),abs(Z)-(HY-i-r)),0);return r-np.hypot(a,b)-m
def curve(rows,wd,sub=1):
 m=np.zeros((h,w),np.uint8)
 for p in rows:p=np.asarray(p,float);cv.polylines(m,[np.int32(np.round(np.stack(((p[:,0]+128)*k,h/2-p[:,1]*k),-1)*16))],False,255,max(1,round(wd*k)),cv.LINE_AA,4)
 return m.astype('f')/255
def hairs(num,lo,hi,sd,keep=None):
 """Lint and hair: thin curling fibres."""
 r=np.random.default_rng(sd);out=[]
 for _ in range(num):
  x,y=r.uniform(-HX,HX),r.uniform(-HY,HY);a=r.uniform(0,6.28);b=r.normal()*.045;P=[]
  for _ in range(int(r.uniform(lo,hi)/.4)):P.append((x,y));x+=.4*np.cos(a);y+=.4*np.sin(a);a+=b;b+=r.normal()*.022;b*=.985
  if len(P)>2:out.append(P)
 return out
def wearfields():
 return dict(film=sat(S('SurfaceImperfections016','Opacity',9,1)*1.5),speck=sat(S('SurfaceImperfections014','Opacity',9,2)*1.5),lint=S('SurfaceImperfections013','Opacity',9,3),blot=n(S('SurfaceImperfections008','Opacity',10,4)),blot2=n(blur(S('SurfaceImperfections008','Opacity',4.2,9),.6)),hair=S('Scratches003','Opacity',8,5),stain=n(S('Plastic018B','Color',7,6)))
def cloth():
 setup(4096,3);d=edge();kn=15. # knit rows about .6 mm apart
 col=S('Fabric031','Color',kn);yarn=n(col-cv.GaussianBlur(col,(0,0),2.2*k));sl=sc.relief(S('Fabric031','Normal',kn),33);H=.5+.07*n(S('Fabric031','Height',kn));ao=sat(.90+.05*n(S('Fabric031','Height',kn)));rg=.80+.035*n(S('Fabric031','Roughness',kn))
 base=np.zeros((h,w,3),'f')+np.array([222,219,206],'f');base+=(yarn*8)[...,None];write_set(D/'Clean','Cloth',base,rg,0*rg,sat(H),ao,2.,levels=1,slope=sl)
 F=wearfields();film,speck,lint,blot,blot2,hair,stain=[F[a] for a in('film','speck','lint','blot','blot2','hair','stain')];low=sat(.5-.5*n(S('Fabric031','Height',kn)))
 # where the ball rolled the nap is flat and grey; round it, and where the heel of the hand rests, skin grease has gone in
 roll=np.exp(-(np.hypot((U-2)/63,(Z-14)/45)**4));rim=sat(np.exp(-((np.hypot((U-2)/66,(Z-14)/48)-1.03)/.24)**2)*(.35+.32*blot2+.35*film)*sat(.42+.5*noise(5,4)));wrist=sat(1.05*bell(21,-61,44,20,.08)+.75*bell(55,-48,24,22,.5)+.45*bell(-22,-70,34,13));old=sat(.46+.13*noise(6,5)+.16*blot2+.07*blot);dirt=sat(np.exp(-np.maximum(d,0)/7.)*(.55+.25*blot2+.35*film))
 corner=sat(.9*bell(-104,74,24,20,-.6)+.8*bell(110,-76,20,18)+.5*bell(106,76,22,16))
 c=base+(stain*2.2+blot*1.6)[...,None]*np.array([.95,1,1.15],'f')
 c=lay(c,.80*old,[151,137,106]);c=lay(c,.36*roll*sat(.7+.18*blot2),[131,127,115]);c=lay(c,.46*rim,[112,98,73]);c=lay(c,.40*sat(.35*noise(9,7)+.25*blot2-.12),[118,106,82]);c=lay(c,.80*wrist*sat(.62+.20*blot2+.35*film),[78,67,50]);c=lay(c,.5*corner*sat(.6+.25*blot2),[104,91,69]);c=lay(c,.55*dirt,[84,75,60])
 # dirt sits between the loops, the crowns stay lighter
 grub=sat(.25+.5*old+.6*wrist+.35*rim+.4*dirt);c=c*(1-.30*grub*low)[...,None]
 # half a mug ring, one spill and a pen that slipped
 t=np.hypot(U-86,Z-52);an=np.arctan2(Z-52,U-86);br=sat(.42+.55*np.sin(an*1.+2.2)+.35*blot2);ring=np.exp(-((t-34.2-.35*np.sin(3*an))/.75)**2)*br+.55*np.exp(-((t-35.6)/.4)**2)*br+.10*(t<34);c=lay(c,.62*sat(ring),[86,58,33])
 q=np.hypot((U+72)/13,(Z+34)/8.5)+.10*np.sin(5*np.arctan2(Z+34,U+72)+1)+.05*blot2;spill=.20*(q<1)+.65*np.exp(-((q-1)/.055)**2);c=lay(c,.55*sat(spill),[101,72,42])
 pen=curve([[(-88+11*s+1.8*np.sin(26*s),39+7*s+3.2*np.sin(26*s+1.2)) for s in np.linspace(0,1,90)],[(-70+15*s,37+2.4*s-3*s*s) for s in np.linspace(0,1,14)]],.42);c=lay(c,.62*blur(pen,.05)*sat(.55+.35*yarn+.3*blot),[47,56,104])
 # pills round the rubbed area, pulled loops, lint and hair
 r_=np.random.default_rng(8);P=np.zeros((h,w),'f');num=3800;x=r_.uniform(-HX,HX,num);y=r_.uniform(-HY,HY,num);e=np.exp(-((np.hypot((x-2)/66,(y-14)/48)-1.)/.28)**2)*.9+np.exp(-((x-21)/50)**2-((y+61)/24)**2)*.7+.07
 pick=r_.random(num)<e
 for a,b in zip(x[pick],y[pick]):
  s=max(2,int(r_.gamma(3.,.075)*k));i,j=int((a+128)*k),int(h/2-b*k);cv.ellipse(P,(i,j),(s,max(1,int(s*r_.uniform(.5,1)))),r_.uniform(0,180),0,360,float(r_.uniform(.35,1)),-1,cv.LINE_AA)
 P=cv.GaussianBlur(P,(0,0),.09*k);c=lay(c,.55*P,[158,149,128]);sh=np.roll(np.roll(P,3,0),2,1);c*=(1-.22*sat(sh-P))[...,None]
 ln=curve(hairs(230,1.,6.,4),.09);dk=curve(hairs(15,7.,28.,5),.08);c=lay(c,.75*ln,[214,209,196]);c=lay(c,.8*dk,[44,36,31]);pull=curve([[(-46+24*s,52+.5*np.sin(9*s)) for s in np.linspace(0,1,30)],[(34,-20+13*s) for s in np.linspace(0,1,12)],[(98+9*s,-30-6*s) for s in np.linspace(0,1,10)]],.30);c=lay(c,.35*pull,[196,188,168])
 crumbs=sat(sat(speck-.45)*2.4)*sat(.3+.5*film);c=lay(c,.38*crumbs,[92,80,61]);c=lay(c,.30*sat(lint-.3),[186,180,165])
 # cut edge: yarn ends stand up pale over dark dirt
 r3=np.random.default_rng(12);yn=[]
 for x,y,c_ in((-109,82,3),(-86,88,2),(-122,52,2),(118,-72,3),(61,-88,3),(20,-88,1),(122,20,1),(-60,-88,1),(100,86,1)):
  for _ in range(c_):
   a_=r3.uniform(0,6.28);b_=r3.normal()*.22;q_=[(x+r3.normal()*3,y-np.sign(y)*r3.uniform(0,1.8))]
   for _ in range(int(r3.uniform(6,16))):q_.append((q_[-1][0]+.3*np.cos(a_),q_[-1][1]+.3*np.sin(a_)));a_+=b_;b_+=r3.normal()*.09
   yn.append(q_)
 yn=curve(yn,.17);c*=(1-.3*sat(np.roll(np.roll(yn,4,0),3,1)-yn))[...,None];c=lay(c,.8*yn,[206,199,182])
 fr=sat(1-abs(d-.4)/1.8);fz=np.clip(g.standard_normal((h,w),dtype='f'),-2,2);fz=n(cv.blur(fz,(3,3)));c=lay(c,sat(fr*(.35+.35*fz)),[172,164,144])
 flat=sat(.62*roll+.8*wrist);rr=rg-.17*roll*sat(.7+.2*blot2)-.26*wrist*sat(.7+.2*blot2)+.07*dirt+.05*old+.06*sat(ring)+.03*blot
 write_set(D,'Cloth',c,np.clip(rr,.38,.97),0*rr,sat(H+.10*P+.05*ln+.10*yn+.05*pull+.05*fr*fz-.02*flat),sat(ao-.12*grub*low-.06*fr),2.4,slope=sl*(1-.42*flat)[...,None])
def sponge():
 setup(3072,7);d=edge();face=sat((d-.9)*k*.5) # below .85 mm the map runs up the cut side
 # moulded tread measured on the photo: slots .6 of the spacing, each row stepped sideways. The size in millimetres is worked out from the thickness of the lint in the photo
 a=np.array([2.40,.106]);b=np.array([-.623,.605]);M=np.linalg.inv(np.stack([a,b],1));s,t=[M[i,0]*U+M[i,1]*(-Z) for i in(0,1)]
 # thin, sharp, torn slits: pointed at both ends, a little ragged, each one slightly different. Between their ends the rubber stands up in short lumps
 jag=blur(g.standard_normal((h,w),dtype='f'),.10);jag/=jag.std();bow=blur(g.standard_normal((h,w),dtype='f'),.55);bow/=bow.std()
 s=s+.022*bow;t=t+.045*bow+.022*jag;ft=t-np.round(t);s=s-.26*ft;fs=s-np.round(s);cell=np.sin(np.round(s)*12.9898+np.round(t)*78.233)*43758.5453;cell=(cell-np.floor(cell)).astype('f');half=.31+.06*(cell-.5)
 lens=np.maximum(1-(np.abs(fs-.03*(cell-.5))/half)**2.2,0);slot=sat((.215*lens*(1+.2*jag)-np.abs(ft-.05*fs))*9.)*(lens>0);crown=np.exp(-((ft-.24)/.14)**2)*lens;pillow=np.cos(np.pi*np.clip(ft-.5*np.sign(ft),-.5,.5))**2;stub=np.exp(-((np.abs(fs)-.5)/.085)**2)*sat(1.3-(np.abs(ft+.1)/.42)**4)*sat(.75+.3*jag)
 rub=n(S('Rubber004','Color',16));sl=sc.relief(S('Rubber004','Normal',22),30);r_=np.random.default_rng(3);pore=np.zeros((h,w),'f');rimp=np.zeros((h,w),'f')
 for x,y,q in zip(r_.uniform(0,w,42000),r_.uniform(0,h,42000),r_.gamma(2.4,.030,42000)):
  rad=max(7,int(q*k*8));e=(rad,max(6,int(rad*r_.uniform(.7,1.))));ang=r_.uniform(0,180);o=(int(x*8),int(y*8));cv.ellipse(rimp,o,(e[0]+7,e[1]+7),ang,0,360,1.,-1,cv.LINE_AA,3);cv.ellipse(pore,o,e,ang,0,360,1.,-1,cv.LINE_AA,3)
 pore=cv.GaussianBlur(pore,(0,0),.45);rimp=sat(cv.GaussianBlur(rimp,(0,0),.6)-pore)
 H=.46+face*(.08*pillow+.16*crown-.46*slot+.34*stub)-.26*pore+.04*rimp+.012*rub;ao=sat(1-face*.75*slot-.6*pore);gr=cv.GaussianBlur(g.standard_normal((h,w),dtype='f'),(0,0),.8);gr/=gr.std();H=H+(.035+.01*face)*gr*(1-face*slot);c=np.zeros((h,w,3),'f')+np.array([41,41,45],'f')+(gr*6)[...,None];c+=(rub*5.2+face*(stub*26+crown*15+pillow*3)+rimp*9)[...,None];c*=sat(1-.95*face*slot-.88*pore)[...,None];r=.80+.03*rub+.08*face*slot-.06*face*pillow
 write_set(D/'Clean','Sponge',c,r,0*r,sat(H),ao,4.2,levels=1,slope=sl)
 F=wearfields();film,speck,lint,blot,blot2,hair,stain=[F[a_] for a_ in('film','speck','lint','blot','blot2','hair','stain')]
 # desk grime packed in the slots, crowns rubbed shiny where the hand presses, pale crushed rubber along the rim
 press=sat(.9*bell(18,56,50,26)+.7*bell(0,-12,62,40)+.4*blot2);rim=np.exp(-((d-.9)/1.7)**2);dust=sat(.30+.30*film+.16*blot2+.35*sat(lint-.25));ring=np.exp(-((np.hypot(U+58,Z+30)-21)/.9)**2)*sat(.5+.4*blot2)
 c+=(stain*1.6+blot*1.3)[...,None];c=lay(c,face*.13*dust*(1+1.2*np.exp(-((d-.9)/4.)**2))*(1-.35*press)*(1-.9*slot),[121,113,99]);c=lay(c,.5*face*sat(rimp+.5*pore)*sat(.1+.8*film+.3*blot2),[128,112,82]);c=lay(c,.10*face*slot*sat(.05+.6*film+.3*blot2),[104,95,80]);c=lay(c,.35*face*press*pillow*(1-slot),[34,34,37]);c=lay(c,.30*face*rim*sat(.45+.5*film+.25*blot2),[112,107,99])
 c=lay(c,.30*sat(bell(-66,-38,30,15,.4)+bell(88,30,14,26))*sat(.6+.4*blot2),[139,120,92]);c=lay(c,.40*ring,[128,116,98]);c=lay(c,(1-face)*sat(.75*pore*sat(.2+film)+.5*np.exp(-np.maximum(.9-d,0)/.45)*sat(.15+.6*film+.25*blot2)+.05*film),[108,101,90])
 ln=blur(curve(hairs(240,.6,3.6,14),.08),.05);dk=blur(curve(hairs(22,6.,22.,15),.09),.05);cr=np.zeros((h,w),'f')
 for x,y,q in zip(r_.uniform(0,w,900),r_.uniform(0,h,900),r_.gamma(2.,.09,900)):cv.ellipse(cr,(int(x),int(y)),(max(2,int(q*k*1.3)),max(1,int(q*k*.8))),r_.uniform(0,180),0,360,float(r_.uniform(.4,1)),-1,cv.LINE_AA)
 cr=cv.GaussianBlur(cr,(0,0),.9);c=lay(c,.6*ln,[176,170,157]);c=lay(c,.5*dk,[150,140,122]);c=lay(c,.55*cr,[158,144,117]);cut=sat(hair*1.3)*sat(.3+.4*blot2);c+=(cut*26)[...,None]
 rr=r+.10*dust*face+face*(.030*blur(blot2+.6*blot,.8)+.026*noise(9,7))-.03-.20*face*press*pillow+.06*rim+.05*ln;write_set(D,'Sponge',c,np.clip(rr,.36,.97),0*rr,sat(H+.05*cr+.03*ln-.04*cut),sat(ao+.05*face*slot*film),4.2,slope=sl*(1-.3*press*face)[...,None])
for a in sys.argv[1:] or ('cloth','sponge'):globals()[a]();print('Painted',a,flush=True)
