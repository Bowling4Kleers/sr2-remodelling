"""python -X utf8 paint.py [sheet names] [clean] [worn]. Compact scale: charcoal grained plastic, pebbled vinyl on a black steel pan, red lit digits."""
from math import pi
from pathlib import Path
_s=(Path.cwd().parents[1]/'BenchScale/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'scale_paint','exec'))
SM=((157.4+118)/2,23.5);SD=np.array([-39.4,35.]);SD=SD/np.linalg.norm(SD);WY,V0=66.,1.2
def slope(p):return p.y,(p.x-SM[0])*SD[0]+(p.z-SM[1])*SD[1]
def grain(p,w,col,relief=13.):
 c,r,m,h,s=mould(p,w,col,relief);return c,r,m,h,s
def case(p,w):
 c,r,m,h,s=grain(p,w,(66,66,64));x,y,z=p.x,p.y,p.z;N=p.N;u,v=slope(p);st=step(N[...,0],.55,.65)*step(N[...,2],.55,.65)*(x>116);up=step(N[...,2],.85,.97);re=step(-N[...,0],.8,.95);sd=step(np.abs(N[...,1]),.7,.9)
 # brand at the left end of the strip, range line under the window
 im,d,P,f=sheet_im(300,50,20);F=font('ariblk.ttf',int(8.4*20));d.text(P(-141,5.6),'BLUE2',font=F,fill=255,anchor='lm');F2=font('ariblk.ttf',int(6.4*20));q=P(-141,-4.6);d.text(q,'DIGITAL S',font=F2,fill=0,anchor='lm',stroke_width=7,stroke_fill=255);d.text((q[0],q[1]),'DIGITAL S',font=F2,fill=0,anchor='lm');d.text(P(98,-14.8),'max. 100 g   d = 0.1 g',font=f(2.9),fill=255,anchor='rm')
 a=lay(p,im,300,50,u,v)*st
 X,Y=-y,z-22.6;im2,d,P,f=sheet_im(300,40,20);d.text(P(134,0),'9V',font=f(5.2),fill=255,anchor='mm');b=lay(p,im2,300,40,X,Y)*re*(x>-162.5)
 f2=cl(p,3.,22)
 if w:a=a*(1-.3*step(f2+.6*cl(p,9.,23),.75,1.2));b=b*(1-.3*step(f2,.5,1.))
 c=mix(c,.88*sat(a+b),(192,190,180))
 # carrying sticker of the ward store, on the bare left of the deck
 im=Image.new('RGB',(1000,440),(206,202,186));d=ImageDraw.Draw(im);d.text((500,86),'STILWATER MEMORIAL HOSPITAL',font=A_(56),fill=(30,34,52),anchor='mm');d.line((40,140,960,140),fill=(30,34,52),width=6);d.text((50,216),'LAB',font=A_(80),fill=(30,34,52),anchor='lm');d.text((950,216),'NO. 0644',font=A_(80),fill=(30,34,52),anchor='rm');d.text((50,346),'CHECKED',font=A_(56),fill=(30,34,52),anchor='lm');d.text((380,342),'4-18-05  K.D.',font=font('segoesc.ttf',92),fill=(28,30,72),anchor='lm')
 th=np.radians(2.2);X1,Y1=y+104,-(x-36);X1,Y1=X1*np.cos(th)+Y1*np.sin(th),-X1*np.sin(th)+Y1*np.cos(th);c,r,m,h,s,t,e=lab(p,c,r,m,h,s,im,50.,22.,X1,Y1,up*(z>40),.34)
 if not w:return c,sat(r),m,h,s
 q=soil(p);far=cl(p,1.2,81);f8=cl(p,8.,23);K=1-t;c=c*(1+.06*q.cloud+.05*far+.03*f2)[...,None]
 k=t*sat(.3+.4*q.film);c=mix(c,.45*k,(142,124,86));k=ga(e+.6,.8)*t;c=mix(c,.45*k,(96,84,62));k=step(X1+Y1-32+.8*f2,-.3,.3)*t;c=mix(c,.9*k,(150,146,130));r=r+.15*k;k=ga(e-.3,.5)*up;c=mix(c,.5*k,(120,112,94))
 # palms and sleeves have polished the edges paler
 k=sat(p.crest*(.55+.5*q.cloud+.3*f2))*K;c=mix(c,.6*k,(132,130,122));r=r-.07*k
 ed=(ga(np.abs(y)-152.5,2.2)*up+ga(x-117.5,2.4)*(z>38))*sat(.3+.5*f2+.3*q.cloud)*K;c=mix(c,.42*ed,(122,120,112))
 k=arcs(p,x,y,15,54,170,150,(16,130),(.15,.8),.25)*up*K;c=mix(c,.55*k,(128,126,118));h=h-.05*k;r=r+.05*k;k=arcs(p,x,y,16,14,150,140,(14,90),(.4,2.4),.25)*up*K;c=mix(c,.4*k,(112,110,102));r=r+.1*k
 k=arcs(p,u,v,17,34,150,22,(6,60),(.12,.6),.35)*st;c=mix(c,.5*k,(130,128,120));h=h-.04*k;k=arcs(p,x+y,z-22,18,40,300,18,(10,120),(.2,1.),.06)*(re+sd);c=mix(c,.5*k,(124,122,114))
 # powder dust: thick in the trough, thinner over the deck
 tr=sat((40.4-z)/5.)*(np.abs(x-92)<21.5)*(np.abs(y+2)<146.5)*step(N[...,2],.3,.6);k=tr*sat(.45+.45*f2+.3*np.abs(y)/140);c=mix(c,.62*k,(146,139,122));r=r+.2*k;k=sat(p.S('Fingerprints002',k=9,i=7))*tr*.5;c=mix(c,.4*k,(84,82,76))
 k=up*(z>40)*K*sat(.12+.45*q.film+.25*f2);c=mix(c,.36*k,(134,128,113));r=r+.13*k
 ex=np.maximum(np.abs(x+81.6)-81.5,np.abs(y)-136);k=ga(np.maximum(ex,0),3.6)*up*(z>40)*sat(.5+.5*q.film);c=mix(c,.7*k,(122,114,96));r=r+.12*k # crumbs along the pan
 for a_,b_,R in((60,96,9.),(24,-30,6.5),(104,-6,5.)):d_=np.hypot(x-a_,y-b_)+.8*f2;k=(ga(d_-R,.55)+.16*step(d_,R,R-.8))*up*(z>30)*K;c=mix(c,.65*k,(152,144,124));r=r-.06*k # dried drops
 # keys and their surround darkened by fingers, window corner scuffed
 k=(ga(np.hypot(u+20,(v-1)*1.7),52)*st)*sat(.35+.5*q.film);c=mix(c,.4*k,(48,46,41));r=r-.10*k
 k=np.exp(-np.maximum(z-6,0)/5)*(re+sd+.6*st)*sat(.5+.5*q.film);c=mix(c,.55*k,(112,104,88));r=r+.1*k
 k=sat(p.crease)*sat(.6+.4*q.film);c=mix(c,.6*k,(108,100,82));r=r+.12*k
 k=step(np.hypot((x-157)*1.,y-149)+2.2*f2,9,7.2)*(1-up);c=mix(c,.55*k,(104,102,96));h=h-.12*k;return c,sat(r),m,h,s # bruised front corner
def key(p,w):
 c,r,m,h,s=grain(p,w,(50,50,49),6.);u,v=slope(p);f2=cl(p,2.,22);im,d,P,f=sheet_im(140,30,24);d.text(P(-48,.6),'ON',font=f(5.4),fill=255,anchor='mm');d.text(P(8,.6),'TARE',font=f(5.4),fill=255,anchor='mm');t=lay(p,im,140,30,u,v)*(p.N@np.array([SD[1],0,-SD[0]],'f')>.8)
 if w:t=t*(1-.3*step(f2+.5*ga(np.hypot(u-8,v-1),7),.8,1.2))
 c=mix(c,.88*t,(196,194,184))
 if w:
  q=soil(p);d_=np.minimum(np.hypot(u+48,(v-1)*1.4),np.hypot(u-8,(v-1)*1.4));k=ga(d_,11)*sat(.5+.4*q.film);r=r-.17*k;c=mix(c,.2*k,(74,71,64));k=sat(p.crest*(.7+.4*q.cloud));c=mix(c,.55*k,(128,126,118));k=arcs(p,u,v,15,22,66,12,(3,20),(.1,.4),.5);c=mix(c,.5*k,(120,118,110));k=sat(p.crease+.8*step(d_,15,19)*0);c=mix(c,.6*k,(110,102,84))
 return c,sat(r),m,h,s
def under(p,w):
 c,r,m,h,s=grain(p,w,(58,58,57),14.);x,Y=p.x,-p.y;on=step(-p.N[...,2],.8,.95)
 # raised lettering beside the battery door
 im,d,P,f=sheet_im(110,60,22);d.text(P(0,14),'CAUTION',font=f(5.6),fill=255,anchor='mm');d.text(P(0,4.5),'USE 9 VOLT BATTERY ONLY',font=f(4.4),fill=255,anchor='mm');d.text(P(0,-4),'DISCONNECT ADAPTER BEFORE',font=f(3.2),fill=255,anchor='mm');d.text(P(0,-9.5),'OPENING THE CASE',font=f(3.2),fill=255,anchor='mm');d.text(P(0,-19),'MADE IN U.S.A.',font=f(3.6),fill=255,anchor='mm');a=lay(p,im,110,60,x+24,Y-62)*on;h=h+.30*a;r=r-.05*a;c=mix(c,.10*a,(150,148,140))
 if w:
  q=soil(p);f2=cl(p,2.,22);c=mix(c,.35*a*sat(.6+.5*f2),(118,116,108));k=on*sat(.25+.45*q.film+.2*f2);c=mix(c,.42*k,(116,109,94));r=r+.12*k;k=arcs(p,x,Y,15,70,150,140,(10,110),(.2,1.4),1.)*on;c=mix(c,.5*k,(128,126,117));h=h-.04*k
  for a_,b_ in((-128,-108),(-128,108),(126,-108),(126,108)):R=np.hypot(x-a_,p.y-b_);k=ga(R-26.4,1.8)*on;c=mix(c,.6*k,(120,111,92));k=sat((R-25)/3)*np.exp(-np.maximum(R-25,0)/16)*sat(.4+.5*f2)*on;c=mix(c,.3*k,(40,38,34))
  k=sat(p.crease)*sat(.6+.4*q.film);c=mix(c,.55*k,(112,104,86));k=arcs(p,x+24,Y,21,16,44,24,(6,26),(.15,.5),.05)*on;c=mix(c,.55*k,(150,148,140))
 return c,sat(r),m,h,s
def under2(p,w):
 c,r,m,h,s=grain(p,w,(48,48,47),12.);x,Y=p.x,-p.y;k0=p.key.split('/')[0]
 if k0.startswith('door'):
  im=Image.new('L',(400,400),0);ImageDraw.Draw(im).polygon([(40,200),(250,60),(250,340)],fill=255);t=stamp(p,im,10.,10.,np.clip(-(x+17)+5,0,10),np.clip(Y+5,0,10))/255*(p.N[...,2]<-.8)*(np.maximum(np.abs(x+17),np.abs(Y))<4.9);h=h-.3*t;c=mix(c,.4*t,(28,28,27))
 if w:q=soil(p);k=sat(p.crest*(.8+.4*q.cloud));c=mix(c,.6*k,(134,132,124));k=sat(.2+.5*q.film);c=mix(c,.35*k,(116,109,94));r=r+.1*k;k=arcs(p,x+24,Y,25,20,40,24,(6,30),(.12,.6),.05);c=mix(c,.55*k,(126,124,116));k=sat(p.crease);c=mix(c,.6*k,(110,102,85))
 if w and k0.startswith('tongue'):k=ga(x-11.5,.8);c=mix(c,.6*k,(150,149,142)) # whitened by bending
 return c,sat(r),m,h,s
def pan(p,w):
 a=n(p.S('PaintedMetal014','Roughness',6,61));c=full(p,(56,56,55))*(1+.02*a)[...,None];r=.40+.03*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.01*a;s=p.slope('Plastic013B',5,7.,4)
 if not w:return c,r,m,h,s
 x,y,z=p.x,p.y,p.z;q=soil(p);f2=cl(p,3.,22);f1=cl(p,1.1,81);cr=step(np.minimum(np.hypot(x,y-136),np.hypot(x,y+136)),30,6)
 c,r,m,h=chipped(p,q,c,r,m,h,1.1*p.crest*(.5+.5*q.cloud)+.9*cr*ga(z-56,2.4)+.35*ga(z-57,1.)*sat(.3+f2),-.25,2.2,(138,136,130))
 k=arcs(p,x+y,z-49,15,60,300,8,(10,120),(.15,.8),.05);c=mix(c,.5*k,(126,124,117));h=h-.04*k;k=sat(.15+.45*q.film);c=mix(c,.34*k,(122,115,98));r=r+.13*k;k=np.exp(-np.maximum(z-42,0)/3)*sat(.4+.5*q.film);c=mix(c,.6*k,(112,103,85));k=sat(p.crease);c=mix(c,.55*k,(104,96,79));return c,sat(r),sat(m),h,s
def cover(p,w):
 "Pebbled vinyl: short irregular ridges, dust in the valleys, polished where things are set down."
 a=n(p.S('Leather032','Roughness',3.,3)) if 0 else n(p.S('Leather026','Roughness',5.,3));g=n(p.S('Plastic018B','Roughness',9,5));c=full(p,(60,58,54))*(1+.05*a+.05*g)[...,None];r=.66+.04*a;m=np.zeros(p.shape,'f');h=.5+.05*a+.02*g;s=p.slope('Leather026',5.,26.,3)+.6*p.slope('Plastic018B',9,14.,5)
 if not w:return c,sat(r),m,h,s
 x,y=p.x,p.y;q=soil(p);f2=cl(p,3.,22);f8=cl(p,8.,23);far=cl(p,1.2,81);c=c*(1+.10*far+.08*f2)[...,None]
 v_=sat(.5-.5*a);k=v_*sat(.35+.4*f2+.4*far)*step(np.hypot((x+81)/76,(y)/130),.35,1.);c=mix(c,.62*k,(150,143,124)) # trapped powder
 k=step(np.hypot((x+81)/62,(y+6)/96)+.18*f2,1.,.45);r=r-.20*k*sat(.6+.4*a);c=mix(c,.24*k*sat(.5+.5*a),(118,115,106));s=s*(1-.35*k)[...,None]
 for a_,b_,R,C in((-52,72,17,(124,112,86)),(-110,-60,23,(130,122,102)),(-94,28,14,(76,58,42))):d_=np.hypot(x-a_,y-b_)+1.3*f2;k=(.8*ga(d_-R,.9)+.24*step(d_,R,R-2))*sat(.7+.4*f8);c=mix(c,.7*k,C)
 cut=ga((x+34)-.18*(y-84),.35)*(np.abs(y-84)<21);c=mix(c,.7*cut,(24,23,21));h=h-.3*cut;k=ga((x+34)-.18*(y-84)-.9,.4)*(np.abs(y-84)<21);c=mix(c,.4*k,(118,115,106))
 k=arcs(p,x,y,15,46,80,130,(10,80),(.3,1.6),.1);c=mix(c,.36*k,(122,119,109));r=r-.06*k
 ex=np.maximum(np.abs(x+81.4)-77,np.abs(y-.4)-131.5);k=ga(ex,3.)*sat(.5+.5*q.film);c=mix(c,.5*k,(112,104,86));k=ga(ex-.1,.5);c=mix(c,.5*k,(38,36,32));k=sat(p.crest*(.5+.5*q.cloud));c=mix(c,.4*k,(124,121,112));return c,sat(r),m,h,s
def rubber(p,w):
 c,r,m,h,s=rubberlike(p,w,(44,44,43))
 if w:
  k=step(p.z,.6,.0)*sat(.5+.5*cl(p,3.,22));c=mix(c,.4*k,(98,95,88));r=r-.1*k;R=np.minimum.reduce([np.hypot(p.x-a,p.y-b) for a,b in((-128,-108),(-128,108),(126,-108),(126,108))]);k=step(R,16.4,15.)*sat(.5+.5*cl(p,6.,23));c=mix(c,.55*k,(124,117,102));r=r+.1*k
 return c,sat(r),m,h,s
def black(p,w):
 c,r,m,h,s=plastic(p,w,(34,34,34),.42,relief=6.)
 if w:q=soil(p);k=sat(p.crest*(.8+.4*q.cloud));c=mix(c,.5*k,(110,108,101));k=sat(p.crease);c=mix(c,.5*k,(108,100,84))
 return c,sat(r),m,h,s
def _rating():
 im=Image.new('RGB',(1680,660),(176,176,170));d=ImageDraw.Draw(im);B=(26,26,28);d.rectangle((14,14,1666,646),outline=B,width=7);d.text((60,110),'BLUE2',font=font('ariblk.ttf',120),fill=B,anchor='lm');d.text((60,250),'MODEL  7701',font=A_(84),fill=B,anchor='lm');d.text((60,372),'SERIAL NO.  12700',font=A_(84),fill=B,anchor='lm');d.text((60,520),'MADE IN U.S.A.',font=A_(60),fill=B,anchor='lm')
 for i,t in enumerate(('9 VOLT DC','50 mA','MAX. 100 g','d = 0.1 g')):d.text((1610,120+i*128),t,font=A_(76),fill=B,anchor='rm')
 return im
_ri=_rating()
def rating(p,w):
 X,Y=-p.y+112,p.z-22.6;c=stamp(p,_ri,56.,22.,np.clip(X+28,0,56),np.clip(Y+11,0,22));a=n(p.S('Metal009','Roughness',6,3));c=c*(1+.03*a)[...,None];r=.36+.05*a;m=np.full(p.shape,.55,'f');h=np.full(p.shape,.5,'f')+.01*a;s=p.slope('Metal009',6,3.,4)
 if w:q=soil(p);f2=cl(p,2.,22);k=sat(.2+.5*q.film);c=mix(c,.4*k,(124,114,90));r=r+.15*k;m=m*(1-.5*k);k=arcs(p,X,Y,15,34,28,11,(4,30),(.08,.35),.4);c=mix(c,.6*k,(206,205,198));k=np.exp((np.maximum(np.abs(X)-28,np.abs(Y)-11))/1.2)*sat(.5+.5*f2);c=mix(c,.6*k,(78,70,54));m=m*(1-.6*k);k=step(X+Y-36.5+.8*f2,-.3,.3);c=mix(c,k,(92,90,84))
 return c,sat(r),sat(m),h,s
def _digits(d,k):
 on,off=(255,58,40),(46,9,8);seg(d,33.*k,6.2*k,8.2*k,14.*k,'0',on,off);seg(d,47.6*k,6.2*k,8.2*k,14.*k,'0',on,off);seg(d,18.4*k,6.2*k,8.2*k,14.*k,'',on,off);d.ellipse((43.6*k,19.*k,45.4*k,20.8*k),fill=on);d.rounded_rectangle((1.5*k,1.5*k,64.5*k,24.5*k),radius=1.4*k,outline=(26,9,9),width=int(.35*k))
_win=windowed(66.,26.,WY,V0,(17,5,6),_digits)
def window(p,w):
 c,r,m,h,s,_,e=_win(p,w);u,v=slope(p);X,Y=u-WY,v-V0
 if w:
  q=soil(p);k=arcs(p,X,Y,5,34,33,13,(4,30),(.06,.2),.35);c=mix(c,.5*k,(128,122,116));e=e*(1-.4*k)[...,None];r=r+.2*k;k=sat(p.S('Fingerprints002',k=13,i=7))*ga(np.hypot(X-20,Y+3),13);r=r+.3*k;c=mix(c,.14*k,(122,116,108));k=np.exp(np.maximum(np.abs(X)-33,np.abs(Y)-13)/1.1)*sat(.5+.5*q.film);c=mix(c,.7*k,(112,103,88));r=r+.4*k;e=e*(1-.8*k)[...,None]
 return c,sat(r),m,h+.003*n(p.S('Plastic010','Roughness',6,3)),s,None,e
if __name__=='__main__':run(globals())
