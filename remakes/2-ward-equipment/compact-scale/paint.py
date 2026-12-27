"""python -X utf8 paint.py [sheet names] [clean] [worn]. Compact scale: gray grained plastic, dark front label, pebbled mat on a steel pan, red lit digits."""
from math import pi
from pathlib import Path
_s=(Path.cwd().parents[1]/'BenchScale/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'scale_paint','exec'))
SM=((157.4+118)/2,23.5);SD=np.array([-39.4,35.]);SD=SD/np.linalg.norm(SD);WY,V0=66.,1.2
def slope(p):return p.y,(p.x-SM[0])*SD[0]+(p.z-SM[1])*SD[1]
def grain(p,w,col,relief=13.):
 c,r,m,h,s=mould(p,w,col,relief);return c,r,m,h,s
def case(p,w):
 c,r,m,h,s=grain(p,w,(66,66,64));x,y,z=p.x,p.y,p.z;N=p.N;u,v=slope(p);st=step(N[...,0],.55,.65)*step(N[...,2],.55,.65)*(x>116);up=step(N[...,2],.85,.97);re=step(-N[...,0],.8,.95);sd=step(np.abs(N[...,1]),.7,.9)
 a=np.zeros(p.shape,'f')
 X,Y=-y,z-22.6;im2,d,P,f=sheet_im(300,40,20);d.text(P(118,9.6),'9 V DC',font=f(3.4),fill=255,anchor='mm');d.ellipse((*P(99.,1.6),*P(102.2,-1.6)),outline=255,width=8);d.line((*P(102.2,0),*P(106,0)),fill=255,width=8);d.line((*P(95,0),*P(99,0)),fill=255,width=8);b=lay(p,im2,300,40,X,Y)*re*(x>-162.5)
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
def label(p,w):
 "Printed plastic label glued into the sloped front."
 c,r,m,h,s=mould(p,w,(37,38,39),5.);u,v=slope(p);on=(p.N@np.array([SD[1],0,-SD[0]],'f')>.8)*1.
 im,d,P,f=sheet_im(300,50,20);F=font('ariblk.ttf',int(8.4*20));d.text(P(-141,5.6),'BLUE2',font=F,fill=255,anchor='lm');d.text(P(-141,-4.6),'DIGITAL S',font=font('ariblk.ttf',int(5.*20)),fill=255,anchor='lm');d.text(P(98,-16.4),'Max 600 g   d = 0.1 g',font=f(3.),fill=255,anchor='rm')
 for g_,t_ in((4,2),):d.rounded_rectangle((*P(-147.6,19.2),*P(147.6,-20.4)),radius=30,outline=255,width=7)
 a=lay(p,im,300,50,u,v)*on;f2=cl(p,3.,22)
 if w:a=a*(1-.35*step(f2+.6*cl(p,9.,23),.7,1.2))
 c=mix(c,.86*a,(192,190,180));r=r-.08
 if w:
  q=soil(p);K=1-.6*a;c=c*(1+.07*q.cloud+.05*f2)[...,None];k=ga(np.hypot(u+20,(v-1)*1.7),52)*sat(.35+.5*q.film)*on;r=r-.12*k
  k=sat(.12+.45*q.film+.2*f2)*on;c=mix(c,.26*k,(120,114,100));r=r+.14*k;k=arcs(p,u,v,17,40,150,22,(6,60),(.12,.6),.35)*on;c=mix(c,.5*k*K,(118,116,108));h=h-.04*k
  k=sat(p.crease)*sat(.6+.4*q.film);c=mix(c,.7*k,(116,108,90));r=r+.15*k;e=np.minimum(150-np.abs(u),22-np.abs(v+.6));k=np.exp(-np.maximum(e,0)/1.6)*sat(.5+.5*q.film);c=mix(c,.5*k,(112,104,88));k=sat(p.crest*(.5+.5*q.cloud));c=mix(c,.5*k,(120,118,110))
 return c,sat(r),m,h,s
def key(p,w):
 c,r,m,h,s=grain(p,w,(50,50,49),6.);u,v=slope(p);f2=cl(p,2.,22);im,d,P,f=sheet_im(140,30,24);d.text(P(-48,.6),'ON',font=f(5.4),fill=255,anchor='mm');d.text(P(8,.6),'TARE',font=f(5.4),fill=255,anchor='mm');t=lay(p,im,140,30,u,v)*(p.N@np.array([SD[1],0,-SD[0]],'f')>.8)
 if w:t=t*(1-.3*step(f2+.5*ga(np.hypot(u-8,v-1),7),.8,1.2))
 c=mix(c,.88*t,(196,194,184))
 if w:
  q=soil(p);d_=np.minimum(np.hypot(u+48,(v-1)*1.4),np.hypot(u-8,(v-1)*1.4));k=ga(d_,11)*sat(.5+.4*q.film);r=r-.17*k;c=mix(c,.2*k,(74,71,64));k=sat(p.crest*(.7+.4*q.cloud));c=mix(c,.55*k,(128,126,118));k=arcs(p,u,v,15,22,66,12,(3,20),(.1,.4),.5);c=mix(c,.5*k,(120,118,110));k=sat(p.crease+.8*step(d_,15,19)*0);c=mix(c,.6*k,(110,102,84))
 return c,sat(r),m,h,s
def under(p,w):
 c,r,m,h,s=grain(p,w,(60,61,62),14.);x,Y=p.x,-p.y;on=step(-p.N[...,2],.8,.95)
 # smooth field with raised small print, below the item label
 F=(np.maximum(np.abs(x-52)-32,np.abs(Y+16)-41)<0)*on;s=s*(1-.85*F)[...,None];r=r-.10*F
 im,d,P,f=sheet_im(82,64,26);T=('THIS DEVICE COMPLIES WITH THE REQUIREMENTS','OF PART 15, CLASS B, OF THE FCC RULES.','OPERATION IS SUBJECT TO THE FOLLOWING','TWO CONDITIONS: (1) THIS DEVICE MAY NOT','CAUSE HARMFUL INTERFERENCE. (2) THIS','DEVICE MUST ACCEPT ANY INTERFERENCE','RECEIVED, INCLUDING INTERFERENCE THAT','MAY CAUSE UNDESIRABLE OPERATION.')
 for i_,t_ in enumerate(T):d.text(P(-37,26-i_*4.4),t_,font=f(2.8),fill=255,anchor='lm')
 d.line((*P(-37,-12),*P(37,-12)),fill=255,width=6);d.text(P(-37,-18),'OPERATING HUMIDITY 10 to 80% RH',font=f(2.8),fill=255,anchor='lm');d.text(P(-37,-23),'OPERATING TEMP.: 10 to 40 C',font=f(2.8),fill=255,anchor='lm')
 a=lay(p,im,82,64,Y+16,-(x-52))*F;h=h+.30*a;c=mix(c,.14*a,(150,150,144))
 if w:
  q=soil(p);f2=cl(p,2.,22);c=mix(c,.35*a*sat(.6+.5*f2),(118,116,108));k=on*sat(.25+.45*q.film+.2*f2);c=mix(c,.36*k,(116,109,94));r=r+.12*k;k=arcs(p,x,Y,15,70,150,140,(10,110),(.2,1.4),1.)*on;c=mix(c,.5*k,(128,126,117));h=h-.04*k
  for a_,b_ in((-128,-108),(-128,108),(126,-108),(126,108)):R=np.hypot(x-a_,p.y-b_);k=ga(R-26.4,1.8)*on;c=mix(c,.6*k,(120,111,92));k=sat((R-25)/3)*np.exp(-np.maximum(R-25,0)/16)*sat(.4+.5*f2)*on;c=mix(c,.3*k,(40,38,34))
  k=sat(p.crease)*sat(.6+.4*q.film);c=mix(c,.55*k,(112,104,86));k=sat(p.crest*(.6+.4*q.cloud));c=mix(c,.5*k,(130,128,120))
 return c,sat(r),m,h,s
def under2(p,w):
 c,r,m,h,s=grain(p,w,(55,56,57),12.);x,Y=p.x,-p.y;k0=p.key.split('/')[0]
 if k0=='door':
  im,d,P,f=sheet_im(32,61,30)
  for t_,v_ in(('BATTERY',17.5),('HOOK',-15.5),('STORAGE',-20.5)):d.text(P(0,v_),t_,font=f(4.2),fill=255,anchor='mm')
  t=lay(p,im,32,61,Y-78,-(x+63))*(p.N[...,2]<-.8);h=h+.35*t;c=mix(c,.12*t,(150,150,144))
  if w:c=mix(c,.4*t,(126,124,115))
 if w:
  q=soil(p);k=sat(p.crest*(.8+.4*q.cloud));c=mix(c,.6*k,(134,132,124));k=sat(.2+.5*q.film);c=mix(c,.32*k,(116,109,94));r=r+.1*k;k=arcs(p,x+63,Y-78,25,22,30,60,(6,30),(.12,.6),.05);c=mix(c,.5*k,(126,124,116));k=sat(p.crease);c=mix(c,.6*k,(110,102,85))
  if k0=='door_catch':k=ga(x+94.,.8);c=mix(c,.6*k,(150,149,142)) # whitened by bending
 return c,sat(r),m,h,s
def cell(p,w):
 "Aluminium load cell seen through the opening."
 c,r,m,h,s=metal(p,w,(200,201,200),'Metal049B',4.,1.,.26,.02,.03,0.,.3);x,y=p.x,-p.y
 g=step(y,27.8,28.);c=mix(c,g,(112,150,84));m=m*(1-g);r=r+(.55-r)*g # edge of the green circuit board
 g=np.maximum(step(-x,53.9,54.1),np.exp(-((y-27.6)/.35)**2));c=mix(c,g,(14,14,14));m=m*(1-g);r=r+(.8-r)*g # gap beside the metal bar
 if w:k=sat(soil(p).film*.8);c=mix(c,.18*k,(92,88,78));r=r+.06*k
 return c,sat(r),sat(m),h,s
def brass(p,w):
 c,r,m,h,s=metal(p,w,(196,158,92),'Metal041A',5.,1.6,.38,.05,.35,.2,.4)
 if w:k=sat(soil(p).film*.7);c=mix(c,.35*k,(110,84,46));r=r+.1*k
 return c,sat(r),sat(m),h,s
def pan(p,w):
 "Brushed stainless tray with a turned-down skirt."
 c,r,m,h,s=metal(p,0,(182,181,176),'Metal009',5.,2.2,.40,.03,.3,0.,.8);x,y,z=p.x,p.y,p.z
 if not w:return c,r,m,h,s
 q=soil(p);f2=cl(p,3.,22);k=arcs(p,x+y,z-49,15,70,300,8,(10,120),(.15,.8),.05);c=c*(1+.14*k)[...,None];r=r+.12*k;h=h-.04*k
 k=sat(.15+.45*q.film);c=mix(c,.24*k,(122,115,98));r=r+.13*k;m=m*(1-.15*k);k=np.exp(-np.maximum(z-42,0)/3)*sat(.4+.5*q.film);c=mix(c,.5*k,(112,103,85));m=m*(1-.4*k);r=r+.1*k;k=sat(p.crease);c=mix(c,.5*k,(104,96,79));m=m*(1-.4*k)
 k=step(np.maximum(np.abs(x+81.4)-76.,np.abs(y-.4)-130.5)+.5*f2,3.2,.2)*(z>56);c=mix(c,.4*k,(112,103,86));r=r+.15*k;m=m*(1-.3*k);k=sat(p.crest*(.6+.5*q.cloud));c=c*(1+.10*k)[...,None];r=r-.08*k
 return c,sat(r),sat(m),h,s
def cover(p,w):
 "Pebbled vinyl: short irregular ridges, dust in the valleys, polished where things are set down."
 a=n(p.S('Leather032','Roughness',3.,3)) if 0 else n(p.S('Leather026','Roughness',5.,3));g=n(p.S('Plastic018B','Roughness',9,5));c=full(p,(47,46,43))*(1+.05*a+.05*g)[...,None];r=.66+.04*a;m=np.zeros(p.shape,'f');h=.5+.05*a+.02*g;s=p.slope('Leather026',5.,26.,3)+.6*p.slope('Plastic018B',9,14.,5)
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
  k=step(p.z,.9,.0)*sat(.5+.5*cl(p,3.,22));c=mix(c,.4*k,(98,95,88));r=r-.1*k;k=sat(p.crease)*.6;c=mix(c,k,(110,103,88))
 return c,sat(r),m,h,s
def black(p,w):
 c,r,m,h,s=plastic(p,w,(34,34,34),.42,relief=6.)
 if w:q=soil(p);k=sat(p.crest*(.8+.4*q.cloud));c=mix(c,.5*k,(110,108,101));k=sat(p.crease);c=mix(c,.5*k,(108,100,84))
 return c,sat(r),m,h,s
def _item():
 im=Image.new('RGB',(2880,660),(222,221,214));d=ImageDraw.Draw(im);B=(24,24,26);t=lambda x,y,s_,z,b=1,a='lm':d.text((x,y),s_,font=A_(z,b),fill=B,anchor=a)
 t(80,150,'ITEM NO.  CS-6010',150);t(1500,150,'CAPACITY: 600 x 0.1 g',118);t(80,370,'POWER: +6 to 12 VDC 70 mA MAX',82);t(1500,370,'BATTERY REQ.: (1) 9V ALKALINE',82);t(80,530,'SPAN CALIBRATION WEIGHT: 300 g',82);t(1500,530,'MFD FOR BLUE2 SCIENCE-TECHNOLOGY',74)
 return im
def _serial():
 im=Image.new('RGB',(1920,592),(226,226,222));d=ImageDraw.Draw(im);x=230;rg=np.random.default_rng(5)
 while x<1690:b_=int(rg.integers(1,4))*29;d.rectangle((x,40,x+b_-1,420),fill=(22,22,24));x+=b_+int(rg.integers(1,4))*29
 d.text((960,520),'BL204517',font=A_(150),fill=(22,22,24),anchor='mm');return im
_ii,_si=_item(),_serial()
def paper(p,w,im,W_,H_,X,Y):
 c=stamp(p,im,W_,H_,np.clip(X+W_/2,0,W_),np.clip(Y+H_/2,0,H_));a=n(p.S('Plastic010','Roughness',6,3));c=c*(1+.02*a)[...,None];r=.40+.04*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.008*a;s=p.slope('Plastic010',7.,6.,3)
 if w:
  q=soil(p);f2=cl(p,2.,22);k=sat(.2+.5*q.film);c=mix(c,.34*k,(150,140,116));r=r+.14*k;k=arcs(p,X,Y,15,26,W_/2,H_/2,(4,30),(.08,.35),.4);c=mix(c,.5*k,(120,116,106));e=np.maximum(np.abs(X)-W_/2,np.abs(Y)-H_/2);k=np.exp(e/1.1)*sat(.5+.5*f2);c=mix(c,.6*k,(92,84,68));r=r+.1*k;k=step(X-Y-(W_+H_)/2+2.6+.8*f2,-.3,.3);c=mix(c,k,(112,108,98))
 return c,sat(r),m,h,s
def item(p,w):return paper(p,w,_ii,96.,22.,-p.y+24,-(p.x+18))
def serial(p,w):return paper(p,w,_si,48.,14.8,-p.y+108,p.z-22.6)
def _digits(d,k):
 on,off=(255,58,40),(46,9,8);seg(d,33.*k,6.2*k,8.2*k,14.*k,'0',on,off);seg(d,47.6*k,6.2*k,8.2*k,14.*k,'0',on,off);seg(d,18.4*k,6.2*k,8.2*k,14.*k,'',on,off);d.ellipse((43.6*k,19.*k,45.4*k,20.8*k),fill=on);d.rounded_rectangle((1.5*k,1.5*k,64.5*k,24.5*k),radius=1.4*k,outline=(26,9,9),width=int(.35*k))
_win=windowed(66.,26.,WY,V0,(17,5,6),_digits)
def window(p,w):
 c,r,m,h,s,_,e=_win(p,w);u,v=slope(p);X,Y=u-WY,v-V0
 if w:
  q=soil(p);k=arcs(p,X,Y,5,34,33,13,(4,30),(.06,.2),.35);c=mix(c,.5*k,(128,122,116));e=e*(1-.4*k)[...,None];r=r+.2*k;k=sat(p.S('Fingerprints002',k=13,i=7))*ga(np.hypot(X-20,Y+3),13);r=r+.3*k;c=mix(c,.14*k,(122,116,108));k=np.exp(np.maximum(np.abs(X)-33,np.abs(Y)-13)/1.1)*sat(.5+.5*q.film);c=mix(c,.7*k,(112,103,88));r=r+.4*k;e=e*(1-.8*k)[...,None]
 return c,sat(r),m,h+.003*n(p.S('Plastic010','Roughness',6,3)),s,None,e
if __name__=='__main__':run(globals())
