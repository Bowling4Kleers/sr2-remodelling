"""python -X utf8 paint.py [sheet names] [clean] [worn]. Bench air source: blotchy grey-green paint, printed gauge and plates, dark back."""
from math import pi
from pathlib import Path
_s=(Path.cwd().parents[1]/'Bed/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'bed_paint','exec'))
cl=lambda p,k,i:n(p.S('SurfaceImperfections008',k=k,i=i))
def arcs(p,x,y,seed,n_,W_,H_,L,b,ang=.5):
 "Marks left by things pushed across a flat face: long, bent, each its own weight."
 g=np.random.default_rng(seed);k=np.zeros(p.shape,'f')
 for _ in range(n_):
  x0,y0,l,w,an,cu,t=g.uniform(-W_,W_),g.uniform(-H_,H_),g.uniform(*L),g.uniform(*b),g.normal(0,ang),g.normal(0,.0012),g.uniform(.3,1.);u=(x-x0)*np.cos(an)+(y-y0)*np.sin(an);v=-(x-x0)*np.sin(an)+(y-y0)*np.cos(an)-cu*u*u;k=np.maximum(k,t*ga(v,w)*step(np.abs(u),l*.5,l*.3))
 return k*sat(.45+.4*cl(p,2.2,seed))
def chipped(p,q,c,r,m,h,bias,rust,mm=3.6,prime=(148,147,141),pits=1.):
 ch=step(bias+.30*spots(p,11,mm,.5)-.90,0,.10);ch=np.maximum(ch,.9*pits*step(spots(p,15,mm,.006)-.6*(1-sat(.2+q.cloud)),0,.35));deep=step(spots(p,12,mm*.6,.5),-.1,.5)*ch;ru=step(spots(p,14,mm*.8,.35)+rust,0,.5)*deep
 t=full(p,prime);t=mix(t,deep,(122,119,113));t=mix(t,ru,(108,64,38));c=c*(1-ch[...,None])+t*ch[...,None];r=r*(1-ch)+.58*ch;m=m+.55*ch*deep*(1-ru);h=h-.09*ch;halo=sat(cv.GaussianBlur(ru,(0,0),2.2*p.s)*1.7-ch);return mix(c,.45*halo,(128,86,54)),r+.1*halo,sat(m),h
def paintc(p,w,base):
 a=n(p.S('PaintedMetal014','Roughness',6,61));c=full(p,base)*(1+.012*n(p.S('Metal041A','Color',5,62))+.008*a)[...,None];r=.46+.035*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.004*a;s=1.*p.slope('Plastic010',4,7.,64);return c,r,m,h,s

FT=3.6
BR_=lambda:None
def base(p,w,col=(156,165,157)):
 "Hammer-smooth air-dried paint with the game's soft pale and warm clouds."
 a=n(p.S('PaintedMetal014','Roughness',14,61));b1=n(p.S('SurfaceImperfections016',k=3.,i=5));b2=n(p.S('SurfaceImperfections008',k=1.6,i=6));c=full(p,col)*(1+.012*a)[...,None]
 c=c*(1+.018*b1+.016*b2)[...,None];c=c*(1+sat(.5*b2)[...,None]*np.array([.015,.0,-.02],'f'));r=.47+.035*a+.05*b1;h=np.full(p.shape,.5,'f')+.006*a;s=1.1*p.slope('Plastic013B',14,8.,64);return c,r,np.zeros(p.shape,'f'),h,s
def slits(a,b,c,st,n,rows,hw,hh):
 "Dark punched slots for the far levels, where the holes are closed: along a from c in steps st, rows at b."
 i=np.clip(np.rint((a-c)/st),0,n-1);da=np.abs(a-c-i*st);db=np.minimum(*[np.abs(b-q) for q in rows]);return (np.hypot(da,np.maximum(db-(hh-hw),0))<hw+.24).astype('f') # reaches a hair past the hole, so the dark and not the paint fills the hole on the far levels
def cover(p,w):
 c,r,m,h,s=cover_(p,w);y,z=p.y,p.z-FT;k=slits(y,z,17.6,49.8/7,8,(38,56),1.02,6.9)*(np.abs(p.x)>59.9)+slits(y,p.x,17.6,49.8/7,8,(-12.75,9.75),1.02,9.1)*(z>93.9);return mix(c,k,(20,20,19)),r+.2*k,m,h*(1-k)+.2*k,s
def cover_(p,w):
 c,r,m,h,s=base(p,w,(114,141,131));r=r-.07;x,y,z=p.x,p.y,p.z-FT;N=p.N
 seam=ga(y-(91.5-7.6),.28)*(np.abs(N[...,1])<.5);h=h-.12*seam;c=mix(c,.55*seam,(70,72,66)) # folded rear flange shows as a line round the box
 if not w:return c,sat(r),m,h,s
 q=soil(p);f=cl(p,3.,81);f2=cl(p,8.,22);c=c*(1-sat(.4+.4*f)[...,None]*np.array([.0,.02,.07],'f'))
 up=step(N[...,2],.6,.9);dn=step(N[...,2],-.6,-.9);sd=(1-up)*(1-dn)
 fr=np.maximum(ga(y+92,1.6),.7*ga(y-91.5,1.6));e=np.minimum(60-np.abs(x),47-np.abs(z-47));bend=ga(np.hypot(np.maximum(np.abs(x)-57,0),np.maximum(np.abs(z-47)-44,0))-3,.9)
 c,r,m,h=chipped(p,q,c,r,m,h,1.0*p.crest*(.5+.45*q.cloud)+.62*fr*sat(.35+.6*f2)+.42*bend*sat(.25+.6*f),-.6,1.3,(128,130,122),.1)
 k=arcs(p,x+0*y,y,5,46,70,100,(8,70),(.12,.5),.6)*up;c=mix(c,.55*k,(104,106,98));h=h-.03*k;r=r+.08*k
 k=arcs(p,y,z-47,9,30,95,46,(8,60),(.15,.7),.12)*sd;c=mix(c,.55*k,(66,66,62));r=r+.03*k
 d=np.hypot(x+16,y+38);k=(ga(d-31,.8)+.5*ga(d-29.4,.5))*sat(.45+.5*np.sin(np.arctan2(y+38,x+16)*2+1)+.4*f)*up;c=mix(c,.5*k,(116,92,62)) # cup ring
 dx,dy=x-26,y+58;u=dx*.96+dy*.28;v=-dx*.28+dy*.96;t=step(np.maximum(np.abs(u)-21,np.abs(v)-8)+.35*f2,.4,-.4)*up;c=mix(c,.30*t,(178,166,132));r=r+.2*t;k=ga(np.maximum(np.abs(u)-21,np.abs(v)-8),.4)*up;c=mix(c,.55*k,(106,90,64)) # glue of a tape strip
 k=up*sat(.22+.45*q.film);c=mix(c,.34*k,(140,134,118));r=r+.14*k # dust
 vy=np.abs(y-43)-26;k=np.exp(-np.maximum(np.maximum(vy,np.abs(z-47)-17),0)/7)*sd*sat(.35+.55*q.film);c=mix(c,.38*k,(92,86,72));k=step(z,16,2)*sd*sat(.4+.5*q.film);c=mix(c,.45*k,(88,80,64));r=r+.1*k
 k=dn*sat(.45+.4*q.film);c=mix(c,.35*k,(110,102,86))
 d=np.hypot(x+49,y-80);k=ga(d-5.6,.7)*dn;c=mix(c,.8*k,(104,82,48));k=step(d,5.4,4.9)*dn;c=mix(c,.4*k,(150,132,92)) # glue ring of the lost foot
 k=sat(p.crease)*.8;c=mix(c,.7*k,(56,53,44));r=r+.15*k;return c,sat(r),sat(m),h,s
def front(p,w):
 c,r,m,h,s=base(p,w,(180,192,185));x,z=p.x,p.z-FT-47;K_=(48,50,48);k=26
 im=Image.new('L',(116*k,90*k),0);rd=Image.new('L',(116*k,90*k),0);d=ImageDraw.Draw(im);R_=ImageDraw.Draw(rd);P=lambda X,Z:((X+58)*k,(45-Z)*k)
 # red brush lettering like the game's, over a dark line of small print
 g=np.random.default_rng(4);t=Image.new('L',(60*k,18*k),0);f=font('impact.ttf',int(13*k));ImageDraw.Draw(t).text((30*k,9*k),'ULTOR',font=f,fill=255,anchor='mm');t=t.transform(t.size,Image.AFFINE,(1,.16,-1.4*k,0,1,0),Image.BICUBIC);ta=np.asarray(t).astype('f')/255;yy=np.linspace(0,1,ta.shape[0])[:,None];st=cv.GaussianBlur(g.standard_normal(ta.shape,dtype='f'),(0,0),sigmaX=22,sigmaY=1.6);st/=st.std();ta=ta*np.clip(1.15+.5*st-.7*np.clip(np.linspace(0,1,ta.shape[1])[None]-.72,0,1)*4,0,1);rd.paste(Image.fromarray((np.clip(ta,0,1)*255).astype('uint8')),(int(P(-5,0)[0]),int(P(0,42)[1])))
 d.text(P(25,22.8),'AIR SOURCE  MODEL 101',font=font('arialbd.ttf',int(3.1*k)),fill=255,anchor='mm')
 for i in range(6):
  a=np.radians(232-i*56.8);d.line((*P(22+19*np.cos(a),-18+19*np.sin(a)),*P(22+21.6*np.cos(a),-18+21.6*np.sin(a))),fill=255,width=int(.6*k));d.text(P(22+25*np.cos(a),-18+25*np.sin(a)),str(i),font=font('arialbd.ttf',int(4.2*k)),fill=255,anchor='mm')
 d.text(P(22,-41.4),'SET PRESSURE',font=font('arialbd.ttf',int(2.9*k)),fill=255,anchor='mm');d.text(P(-28.2,-10.6),'OUTPUT',font=font('arialbd.ttf',int(2.9*k)),fill=255,anchor='mm')
 d.text(P(-28.2,-15.),'MAX. 100 PSI',font=font('arial.ttf',int(2.5*k)),fill=255,anchor='mm')
 on=p.N[...,1]<-.6;A=stamp(p,im,116.,90.,np.clip(x+58,0,116),np.clip(z+45,0,90))/255*on;B=stamp(p,rd,116.,90.,np.clip(x+58,0,116),np.clip(z+45,0,90))/255*on
 if w:
  f2=cl(p,8.,22);wear=step(spots(p,17,1.3,.18),0,.4);dk=np.hypot(x-22,z+18);A=A*(1-.8*wear)*(1-.75*ga(np.hypot(x-40,z+8),7));B=B*(1-.6*wear)
 c=mix(c,.92*B,(140,40,34));c=mix(c,.88*A,K_);h=h+.012*(A+B);r=r-.05*(A+B)
 if not w:return c,sat(r),m,h,s
 q=soil(p);f=cl(p,3.,81);c=c*(1-sat(.4+.4*f)[...,None]*np.array([.0,.02,.07],'f'));c,r,m,h=chipped(p,q,c,r,m,h,.3*ga(np.hypot(np.abs(x)-51,np.abs(z)-38)-4,1.6)*sat(.4+.5*f2),-.3,1.1,(128,130,122),.25)
 k=ga(dk-19,5)*sat(.45+.5*q.film);c=mix(c,.36*k,(98,88,70));r=r-.04*k;e=np.minimum(58.6-np.abs(x),45.6-np.abs(z));k=np.exp(-np.maximum(e,0)/1.5)*sat(.55+.5*q.film);c=mix(c,.72*k,(66,60,48));r=r+.15*k;k=step(z,-32,-45)*sat(.3+.5*q.film);c=mix(c,.3*k,(98,90,74))
 k=arcs(p,x,z,15,22,55,42,(4,26),(.1,.35),.9)*on;c=mix(c,.5*k,(186,190,180));h=h-.03*k;d=np.abs(np.hypot(x+28.2,z-15.2)-23.2);k=np.exp(-d/1.3)*sat(.5+.5*q.film);c=mix(c,.55*k,(70,64,52));return c,sat(r),sat(m),h,s
def back(p,w):
 c,r,m,h,s=back_(p,w);z=p.z-FT-47;k=slits(-p.x,z,8.-18.9,37.8/7,8,(17,31),1.02,4.9)*(p.N[...,1]>.6);return mix(c,k,(10,10,10)),r+.2*k,m,h*(1-k)+.2*k,s
def back_(p,w):
 c,r,m,h,s=plastic(p,w,(58,60,58),.48,relief=4.);x,z=-p.x,p.z-FT-47;k=26;im=Image.new('L',(116*k,90*k),0);d=ImageDraw.Draw(im);P=lambda X,Z:((X+58)*k,(45-Z)*k);f=lambda a,b=1:font('arialbd.ttf' if b else 'arial.ttf',int(a*k))
 for i,(t,b) in enumerate((('CAUTION - SHOCK HAZARD.',1),('DO NOT REMOVE COVERS.',0),('SERVICE ONLY BY',0),('QUALIFIED PERSONNEL.',0))):d.text(P(-52,30-i*3.1),t,font=f(2.35,b),fill=255,anchor='lm')
 for i,(t,b) in enumerate((('FOR CONTINUED PROTECTION',0),('REPLACE FUSE WITH SAME',0),('TYPE AND RATING ONLY.',0))):d.text(P(-52,15.8-i*3.1),t,font=f(2.35,b),fill=255,anchor='lm')
 d.text(P(-29,4.4),'115 V   60 Hz   0.8 A',font=f(2.5),fill=255,anchor='mm');d.text(P(-29,-37.6),'FUSE 1 A  SLO-BLO',font=f(2.3),fill=255,anchor='mm');d.text(P(25.5,-10.4),'AIR OUTPUT',font=f(2.7),fill=255,anchor='mm');d.text(P(25.5,-14.2),'10 - 100 PSI',font=f(2.2,0),fill=255,anchor='mm')
 d.rectangle((*P(1,4),*P(46,-6)),fill=255);d.text(P(2.4,1.2),'ULTOR',font=f(3.4),fill=0,anchor='lm');d.text(P(45,1.2),'MODEL 101',font=f(2.4),fill=0,anchor='rm');d.text(P(2.4,-3.2),'SERIAL NO.  0639-88',font=f(2.4),fill=0,anchor='lm')
 on=p.N[...,1]>.6;A=stamp(p,im,116.,90.,np.clip(x+58,0,116),np.clip(z+45,0,90))/255*on
 lab=step(x,.6,1.2)*step(x,46.4,45.8)*step(z,-6.4,-5.8)*step(z,4.4,3.8) # typed label: scuffed, never eaten away over its words
 if w:A=A*(1-(.55-.47*lab)*step(spots(p,17,1.0,.07),0,.4));A=A*(1-.8*lab*step(x-z+1.5*cl(p,1.5,23),46.5,48.5))
 c=mix(c,.88*A,(172,171,162));h=h+.01*A
 if w:
  q=soil(p);f2=cl(p,5.,22);k=arcs(p,x,z,15,34,55,42,(5,40),(.12,.5),.8)*on;c=mix(c,.55*k,(120,120,114));h=h-.03*k;r=r+.05*k;d=np.hypot(x-25.5,z+29);k=ga(d-14,3.6)*sat(.4+.6*f2);c=mix(c,.42*k,(116,115,108));r=r-.05*k;k=step(z,-28,-45)*sat(.45+.5*q.film);c=mix(c,.55*k,(116,108,92));r=r+.2*k;e=np.minimum(58.6-np.abs(x),45.6-np.abs(z));k=np.exp(-np.maximum(e,0)/2.)*sat(.5+.5*q.film);c=mix(c,.5*k,(104,97,82));r=r+.12*k
 return c,sat(r),m,h,s
def dial(p,w):
 "Gauge face: pounds outside, bar inside, green, yellow and red arcs, two face screws."
 k=60;S=int(36*k);im=Image.new('RGB',(S,S),(226,225,217));d=ImageDraw.Draw(im);C=S/2;P=lambda R,a:(C+R*k*np.cos(a),C-R*k*np.sin(a));A=lambda v:np.radians(225-v/140*270);K_=(30,31,32)
 for a,b,c_ in((0,20,(190,150,40)),(20,100,(58,116,66)),(100,140,(164,44,36))):q=np.linspace(A(a),A(b),40);d.polygon([P(12.9,t) for t in q]+[P(11.7,t) for t in q[::-1]],fill=c_)
 for v in range(0,141,5):big=v%20==0;d.line((*P(16.2,A(v)),*P(13.4 if big else 14.6,A(v))),fill=K_,width=int((.42 if big else .22)*k))
 for v in range(0,141,20):d.text(P(9.4,A(v)),str(v),font=font('arialbd.ttf',int(2.5*k)),fill=K_,anchor='mm')
 d.text((C,C+6.4*k),'psi',font=font('arialbd.ttf',int(2.6*k)),fill=K_,anchor='mm');d.text((C,C-5.*k),'ULTOR',font=font('arialbd.ttf',int(2.1*k)),fill=(140,40,34),anchor='mm')
 for s_ in(-1,1):x,y=C+s_*4.6*k,C+9.6*k;d.ellipse((x-1.1*k,y-1.1*k,x+1.1*k,y+1.1*k),fill=(128,127,120));d.line((x-.8*k,y-.3*k,x+.8*k,y+.3*k),fill=(60,58,52),width=int(.3*k))
 g=((p.x+28.2)/1.1,(p.z-(47+FT+15.2))/1.1);c=stamp(p,im,36.,36.,g[0]+18,g[1]+18);r=np.full(p.shape,.42,'f');h=np.full(p.shape,.5,'f');s=p.slope('Paper004',12,1.,3)
 if w:q=soil(p);R=np.hypot(*g);c=c*np.array([1.,.985,.94],'f');k=sat((R-13)/5)*sat(.35+.6*q.film);c=mix(c,.30*k,(140,118,78));k=step(g[1],-9,-17)*sat(.4+.5*q.film);c=mix(c,.26*k,(140,124,94));k=step(spots(p,5,.6,.02),0,.4);c=mix(c,.7*k,(104,74,44))
 c=np.minimum(c*(.93/(.45+.55*sat(p.ao*1.25)))[...,None],235) # it lies in a bright metal cup: no second shadow under the glass
 return c,sat(r),np.zeros(p.shape,'f'),h,s
def glass(p,w):
 c=full(p,(196,200,196));r=np.full(p.shape,.07,'f');al=np.full(p.shape,.03,'f');h=.5+.004*n(p.S('Fingerprints002',k=16,i=7));X,Z=(p.x+28.2)/1.1,(p.z-(47+FT+15.2))/1.1
 if w:
  q=soil(p);R=np.hypot(X,Z);k=arcs(p,X,Z,3,30,17,17,(3,16),(.05,.14),1.2);al=al+.2*k;h=h-.05*k;k=sat((R-15)/2.4)*sat(.4+.5*q.film);al=al+.35*k;c=mix(c,k,(128,118,98));k=sat(p.S('Fingerprints002',k=16,i=7))*ga(np.hypot(X-5,Z-4),8);r=r+.3*k;al=al+.05*k;r=r+.10*sat(.4+.5*q.film);al=al+.01*sat(q.film)
 return c,sat(r),np.zeros(p.shape,'f'),h,np.zeros((*p.shape,2),'f'),sat(al)
def grey(p,w):
 c,r,m,h,s=plastic(p,w,(40,41,42),.40,relief=8.);k0=p.key.split('/')[0];X,Z=p.x-22,p.z-(47+FT-18.2);a=np.radians(14);kn=k0=='knob';u=X*np.cos(a)+Z*np.sin(a);v=-X*np.sin(a)+Z*np.cos(a)
 if kn:ln=step(np.abs(v),.62,.45)*(u<0);c=c*.62;r=r-.2;h=h-.12*ln;c=mix(c,(.7 if w else .95)*ln,(196,195,184))
 if w:
  q=soil(p);f=cl(p,5.,21);dz=.35 if kn else 1.;k=dz*sat(p.crest*(.8+.4*f));r=r-.14*k;c=mix(c,.5*k,(92,92,88));k=dz*sat(p.crease*1.2)*sat(.6+.4*q.film);c=mix(c,.6*k,(84,77,63));r=r+.12*k;k=dz*sat(.2+.4*q.film);c=mix(c,.22*k,(120,113,98))
 return c,sat(r),m,h,s
def spun(p,w):
 "Disc of spun aluminum: fine rings round the middle, scratched and dull at the rim."
 c,r,m,h,s=metal(p,w,(186,185,178),'Metal009',8.,2.,.27,.06,.4,.8,.5);X,Z=p.x-22,p.z-(47+FT-18.2);R=np.hypot(X,Z);k=np.sin(R*2*pi/.34)+.6*np.sin(R*2*pi/.79+1);h=h+.012*k;r=r+.02*k;an=np.arctan2(Z,X);c=c*(.80+.20*np.abs(np.cos(an-.9))**3+.10*np.abs(np.cos(an+.5))**9+.02*k)[...,None]
 if w:q=soil(p);k=arcs(p,X,Z,31,16,21,21,(2,14),(.05,.16),.9);h=h-.03*k;c=mix(c,.3*k,(120,118,110));k=sat((R-8.6)/2)*sat(.4+.6*q.film);c=mix(c,.5*k,(96,88,72));r=r+.2*k;m=m*(1-.4*k)
 return c,sat(r),sat(m),h,s
def dark(p,w):
 c=full(p,(21,21,20));mesh=(np.sin(p.u*2*pi/1.3)*np.sin(p.v*2*pi/1.3)>.0).astype('f');c=c*(1+.7*mesh)[...,None];r=np.full(p.shape,.75,'f');h=np.full(p.shape,.5,'f')+.05*mesh
 if w:q=soil(p);k=sat(.3+.5*q.film);c=mix(c,.4*k,(88,82,70))
 return c,r,np.zeros(p.shape,'f'),h,np.zeros((*p.shape,2),'f')
def black(p,w):
 c,r,m,h,s=plastic(p,w,(38,38,37),.44,relief=6.)
 if w:
  q=soil(p);k=sat(p.crest*(1.+.5*q.cloud));k0=p.key;scr='screw' in k0;c=mix(c,(.4 if scr else .8 if 'gauge' in k0 else .4)*k,(142,140,132));m=m+(.3*k if scr else .6*k if 'gauge' in k0 else 0);k=sat(p.crease)*sat(.6+.4*q.film);c=mix(c,.6*k,(92,84,70));r=r+.15*k;k=sat(.15+.4*q.film);c=mix(c,.25*k,(104,97,84))
 return c,sat(r),sat(m),h,s
def nickel(p,w):
 wa=p.key.startswith('washer');c,r,m,h,s=metal(p,w,(180,178,170) if wa else (164,161,152),'Metal041A',10.,2.,.33,.06,.4,.8,.6)
 if w:q=soil(p);k=sat(p.crest*(.9+.4*q.cloud));c=mix(c,(.05 if wa else .4)*k,(200,197,188));k=(.45 if wa else 1.)*sat(p.crease)*sat(.6+.4*q.film);c=mix(c,.75*k,(88,66,42));m=m*(1-.5*k);r=r+.2*k;k=sat(.25+.4*q.film);c=mix(c,.3*k,(112,103,86));r=r+.12*k
 return c,sat(r),sat(m),h,s
def brass(p,w):
 c,r,m,h,s=metal(p,w,(160,132,82),'Metal009',8.,2.,.36,.06,.4,1.,.7);return c,sat(r),sat(m),h,s
def rubber(p,w):return rubberlike(p,w,(44,43,41),1.)
def hose(p,w):
 "Air hose gone milky and yellow, grey dirt under the last hand's width, one white kink."
 c,r,m,h,s=plastic(p,w,(172,173,164),.36,relief=3.);x,y=p.x,p.y
 if w:
  q=soil(p);f=cl(p,1.2,21);c=c*(1-sat(.5+.4*f)[...,None]*np.array([.02,.05,.16],'f'));R=np.hypot(x+222,y-18);k=step(R,62,44)*(x<-150)*sat(.5+.5*q.film);c=mix(c,.42*k,(112,104,88));r=r+.15*k;k=sat(p.N[...,2])*sat(.3+.5*q.film);c=mix(c,.28*k,(134,126,108));r=r+.12*k;k=sat(-p.N[...,2])*sat(.4+.5*q.film);c=mix(c,.35*k,(104,96,80));d=np.hypot(x+300,y-10);k=ga(d,5)*step(np.abs(y-10+.4*(x+300)),1.6,.4);c=mix(c,.7*k,(206,205,197));r=r+.2*k
 return c,sat(r),m,h,s
if __name__=='__main__':run(globals())
