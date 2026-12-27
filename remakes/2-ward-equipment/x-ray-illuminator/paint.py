"""python -X utf8 paint.py [sheet names] [clean] [worn]. X-ray viewers: yellowed white enamel, strip steel, opal sheets lit by two tubes each, and the four films made by films.py."""
from math import pi
from pathlib import Path
_s=(Path.cwd().parents[1]/'WardPhone/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'phone_paint','exec'))
CX=(-461.5,461.5);FILM=((CX[0]-223,.45),(CX[0]+222,-.55),(CX[1]-222,.3),(CX[1]+224,-.75));FW,FH,FZ=432.,350.,257.
COLD=np.array([206,226,250],'f');WARM=np.array([250,232,202],'f')
def tubes(x,z,i):
 "Two upright lamps behind every sheet: soft bright stripes, duller ends; the first film's pair has aged warm."
 xx=x-(CX[i//2]+(-1,1)[i%2]*221.75);k=.74+.26*(ga(xx+104,58)+ga(xx-104,58));k=k*(1-.24*np.abs((z-248)/182)**5);k=k*(1-.10*(i==3)*ga(xx-104,70));return k,(WARM if i==0 else COLD)
def _name():
 im=Image.new('RGB',(1500,520),(0,0,0));lg=Image.open(LB/'blue2-science-technology.png').convert('RGB');return lg.crop((3,3,lg.width-5,lg.height-4)).resize((1500,520),Image.LANCZOS)
_lg=_name()
def _tape():
 im=Image.new('RGB',(1720,190),(26,26,27));d=ImageDraw.Draw(im);d.text((860,98),'SIGN OUT ALL FILMS',font=font('consolab.ttf',132),fill=(214,214,206),anchor='mm');return im
def enamel(p,w):
 c,r,m,h,s=paintc(p,w,(201,198,187));r=sat(.5+1.2*(r-.5));x,y,z=p.x,p.y,p.z;N=p.N;i=(x>0).astype(int);cx=np.where(x<0,CX[0],CX[1]);u=x-cx;fr=step(-N[...,1],.6,.8);rail=fr*(z<62)*(y<-80);up=step(N[...,2],.75,.92);sd=step(np.abs(N[...,0]),.7,.9);out=sd*(np.abs(x)>900)
 # maker's plate printed at the left end of each lower rail, model line under it
 X,Y=u+421,z-37;e=np.maximum(np.abs(X)-20,np.abs(Y)-7);t=step(e,.1,-.1)*rail;q_=stamp(p,_lg,40.,14.,np.clip(X+20,0,40),np.clip(Y+7,0,14));c=c*(1-.94*t[...,None])+q_*.94*t[...,None];r=r-.05*t
 im,d,P,f=sheet_im(60,8,26);d.text(P(-29.6,0),'VIEWER  TL-2',font=f(3.),fill=255,anchor='lm');a=lay(p,im,60,8,u+411,z-26)*rail
 if w:a=a*(1-.3*step(cl(p,3.,22)+.5*cl(p,9.,23),.8,1.3))
 c=mix(c,.86*a,(46,50,58));t2=np.zeros(p.shape,'f')
 c,r,m,h,s,t2,e2=lab(p,c,r,m,h,s,_tape(),86.,9.5,(x-(CX[1]-108)),z-20+.012*(x-CX[1]),rail*(x>0),.34);h=h+.05*t2
 if not w:return c,sat(r),m,h,s
 q=soil(p);far=cl(p,.5,81);f=cl(p,1.2,82);f2=cl(p,3.,22);f8=cl(p,8.,23);K=1-.75*t2;c=c*(1+.022*far+.02*f)[...,None]
 ye=(.22+.42*sat(.4+.45*far)+.45*np.exp(-np.maximum(62-z,0)/16)*rail+.4*up)*K;c=c*(1-ye[...,None]*np.array([.005,.035,.17],'f')) # yellowed by the lamps' heat
 k=(up*sat(.45+.4*f+.25*f2))*K;c=mix(c,.62*k,(132,125,110));r=r+.26*k
 for sx in(-1,1): # thumbs round the switches
  d_=np.hypot((u-sx*225.25)*.6,(z-31)*1.1);k=np.exp(-np.maximum(d_-10,0)/9)*rail*sat(.55+.35*f2);c=mix(c,.66*k,(112,100,81));r=r-.05*k
 k=(.75*arcs(p,u,z-22,41,70,440,24,(8,120),(.15,.8),.10)+.5*arcs(p,u,z-12,43,26,440,12,(30,240),(.3,1.4),.03))*rail*K;c=mix(c,.70*sat(k),(92,88,82));r=r+.08*k # rubbed by trolleys and film edges
 k=arcs(p,y+38,z-224,45,44,38,224,(6,70),(.12,.5),1.2)*sd;c=mix(c,.5*k,(112,107,98))
 dr=sat(n(p.S('SurfaceImperfections003',k=2.2,i=9))*.7-.35)*np.exp(-np.maximum(z-0,0)/150)*sd;c=mix(c,.35*dr,(128,112,84))
 k=np.exp(-np.maximum(z,0)/7.)*(fr+sd)*sat(.5+.4*f);c=mix(c,.62*k,(100,90,72));k=sat(.10+.45*q.film+.25*far)*(fr+sd)*K;c=mix(c,.42*k,(140,130,108));k=sat(p.crease)*sat(.6+.4*q.film);c=mix(c,.62*k,(86,77,61));r=r+.12*k
 k=sat(p.crest*(.5+.5*q.cloud)+.15*f8*p.crest);c=mix(c,.35*k,(150,143,126))
 rim=np.exp(-np.minimum(np.abs(np.abs(u)-450.5),30)/5)*np.exp(-np.minimum(np.minimum(np.abs(z),np.abs(z-448)),200)/60)
 c,r,m,h=chipped(p,q,c,r,m,h,(.55*p.crest*(.5+.5*q.cloud)+1.05*rim*(fr+sd)*(.55+.4*f2)+.25*np.exp(-np.maximum(z,0)/8))*K,-.02,3.,(140,136,126))
 if t2.max()>0:k=t2*sat(.3+.5*q.film);c=mix(c,.3*k,(120,112,98));k=ga(e2-.35,.45)*rail*(x>0);c=mix(c,.6*k,(84,76,62));k=step((x-(CX[1]-108))-41+f2,-.4,.4)*t2;c=mix(c,.8*k,(176,172,160))
 return c,sat(r),m,h,s
def back(p,w):
 c,r,m,h,s=paintc(p,w,(190,188,178));k=sat(.5+.4*cl(p,1.,5))*w;return mix(c,.5*k,(124,117,102)),sat(r+.2*k),m,h,s
def dark(p,w):
 a=n(p.S('Rubber004','Roughness',4,9));c=full(p,(22,22,21))*(1+.08*a)[...,None];return (mix(c,.4*sat(.4+.4*cl(p,3.,5)),(74,69,59)) if w else c),.8+.02*a,np.zeros(p.shape,'f'),.5+.02*a,np.zeros((*p.shape,2),'f')
def ledge(p,w):
 c,r,m,h,s=paintc(p,w,(159,151,133));x,z=p.x,p.z;cx=np.where(x<0,CX[0],CX[1]);up=step(p.N[...,2],.3,.5)
 if w: # where every film is stood down: bright rubbed line, dust pressed into the corner
  q=soil(p);f=cl(p,2.,22);far=cl(p,.7,81);c=c*(1+.05*far)[...,None];k=ga(z-76.4,1.)*sat(.5+.4*f+.3*far);c=mix(c,.6*k,(178,175,165));r=r-.10*k;k=np.exp(-np.maximum(-p.y-73.6,0)/2.)*up*sat(.7+.3*f);c=mix(c,.75*k,(84,76,62));r=r+.2*k;k=arcs(p,x-cx,z-67,51,120,440,5,(4,60),(.1,.35),.05);c=mix(c,.5*k,(188,185,176));k=sat(p.crest*(.5+.5*q.cloud));c=mix(c,.5*k,(172,168,156));k=up*sat(.2+.4*q.film);c=mix(c,.3*k,(120,111,92));r=r+.12*k
 return c,sat(r),m,h,s
def steel(p,w):
 c,r,m,h,s=metal(p,w,(122,123,122),'Metal009',5.,2.6,.31,.05,.32,0.,.8);x,z=p.x,p.z;lip=np.exp(-np.maximum(z-417,0)/4.5)*(z<430)
 if w:
  q=soil(p);far=cl(p,.6,81);f=cl(p,2.4,22);f8=cl(p,8.,23);k=lip*sat(.55+.4*f+.3*far);c=mix(c,.55*k,(92,84,68));r=r+.16*k;m=m*(1-.35*k);cx=np.where(x<0,CX[0],CX[1])
  k=arcs(p,x-cx,z-431,61,130,440,16,(3,55),(.08,.35),.12);c=mix(c,.55*k,(206,206,201));r=r+.05*k;h=h-.05*k
  k=step(p.N[...,2],.75,.95)*sat(.5+.4*f);c=mix(c,.66*k,(134,127,111));r=r+.3*k;m=m*(1-.7*k);ru=step(spots(p,17,2.4,.10)*sat(.55+.35*f8)-.25*(z<440),.45,.8)*step(z,438,446);c=mix(c,.7*ru,(110,72,44));m=m*(1-.8*ru);r=r+.25*ru
  dull=sat(.25+.3*far+.25*q.film);c=mix(c,.30*dull,(134,130,119));r=r+.12*dull;k=sat(p.crest)*.5;c=mix(c,.5*k,(196,195,189));r=r-.06*k
 return c,sat(r),sat(m),h,s
def gripbar(p,w):
 "Film grip: extruded bar in the taupe enamel of the bottom holder, rubbed bare along its lower edge by the films."
 c,r,m,h,s=paintc(p,w,(168,158,137));x,z=p.x,p.z;cx=np.where(x<0,CX[0],CX[1]);lip=np.exp(-np.maximum(z-419.6,0)/4.5)*(p.N[...,1]<-.3)
 if w:
  q=soil(p);far=cl(p,.6,81);f=cl(p,2.4,22);c=c*(1+.03*far)[...,None];k=lip*sat(.35+.5*f+.3*far);c=mix(c,.5*k,(196,192,180));r=r-.08*k;k=arcs(p,x-cx,z-431,61,130,440,16,(3,55),(.08,.35),.12);c=mix(c,.5*k,(200,196,186));h=h-.05*k
  k=step(p.N[...,2],.75,.95)*sat(.55+.4*f);c=mix(c,.7*k,(122,113,96));r=r+.25*k;k=sat(p.crease)*sat(.6+.4*q.film);c=mix(c,.6*k,(82,74,60));k=sat(.1+.4*q.film);c=mix(c,.25*k,(128,118,98))
  c,r,m,h=chipped(p,q,c,r,m,h,.6*p.crest*(.5+.5*q.cloud),-.02,3.,(150,148,140))
 return c,sat(r),m,h,s
def roller(p,w):
 c,r,m,h,s=mould(p,w,(176,184,182),4.);r=r-.12
 if w:q=soil(p);k=sat(.25+.5*q.film);c=mix(c,.4*k,(120,112,94));r=r+.12*k
 return c,sat(r),m,h,s
def rivet(p,w):
 c,r,m,h,s=metal(p,w,(168,167,162),'Metal049B',5.,1.4,.26,.04,.25,.2,.3)
 if w:q=soil(p);k=sat(p.crease)*sat(.6+.4*q.film);c=mix(c,.6*k,(70,62,48));low=(p.z<100)*1.;k=sat(.25+.35*q.film+.35*low);c=mix(c,.45*k,(92,86,74));r=r+.15*k;m=m*(1-.4*k)
 return c,sat(r),sat(m),h,s
def bezel(p,w):
 "Ivory plastic frame of the rocker switch, gone yellow; dirt sits along its upper edge."
 c,r,m,h,s=mould(p,w,(202,195,174),5.)
 if w:q=soil(p);k=sat(p.crease);c=mix(c,.65*k,(84,74,56));k=np.exp(-np.maximum(39.5-p.z,0)/1.6)*sat(.55+.4*cl(p,3.,5));c=mix(c,.55*k,(118,104,84));k=sat(.1+.4*q.film);c=mix(c,.3*k,(146,132,104));r=r+.08*k
 return c,sat(r),m,h,s
def plugk(p,w):
 c,r,m,h,s=mould(p,w,(198,188,162),5.)
 if w:q=soil(p);k=sat(p.crease)*sat(.6+.4*q.film);c=mix(c,.6*k,(92,82,62));k=sat(.15+.45*q.film);c=mix(c,.3*k,(140,128,102))
 return c,sat(r),m,h,s
def rocker(p,w):
 c,r,m,h,s=mould(p,w,(198,191,170),5.);x,z=p.x,p.z;cx=np.where(x<0,CX[0],CX[1]);u=np.abs(x-cx)-225.25;u=-np.where(x<cx,-u,u);on=step(-p.N[...,1],.6,.8);v=z-31;WH_=(58,56,50);a=np.maximum(step(np.abs(u-6.4),1.6,1.4)*step(np.abs(v),.4,.2),ga(np.hypot(u+6.4,v)-1.4,.24))*on
 if w:q=soil(p);a=a*sat(1.05-.35*q.film-.25*cl(p,5.,3));k=ga(np.hypot(u-4,v*.9),5.)*on;r=r-.12*k;c=mix(c,.25*k,(150,138,112));k=sat(p.crease);c=mix(c,.6*k,(98,88,68));k=sat(.1+.4*q.film);c=mix(c,.25*k,(140,128,102))
 return mix(c,.9*a,WH_),sat(r),m,h,s
def _rating():
 k=20;im=Image.new('RGB',(68*k,42*k),(22,22,23));d=ImageDraw.Draw(im);W_=(190,189,178);T=lambda x,y,s,q,a='lm',b=1:d.text((x*k,y*k),s,font=A_(int(q*k),b),fill=W_,anchor=a)
 d.rectangle((14,14,68*k-14,42*k-14),outline=W_,width=4)
 def cell(x0,y0,x1,y1,s):d.rectangle((x0*k,y0*k,x1*k,y1*k),fill=(178,177,166));d.text(((x0+x1)/2*k,(y0+y1)/2*k+3),s,font=font('cour.ttf',int(5.4*k)),fill=(30,30,40),anchor='mm',stroke_width=2,stroke_fill=(30,30,40))
 T(13.,6.4,'MODEL',4.2);cell(30,3.2,64,9.4,'TL-2');T(13,14.4,'VOLTS',3.6);cell(26,11.4,38,17.2,'115');T(40,14.4,'CYCLES',3.4);cell(54.6,11.4,64,17.2,'60');T(3.4,22,'WATTS',3.6);cell(17,19.,36,25,'200');T(40,22,'CU.',3.6);cell(48,19.,64,25,'AC');T(3.4,30,'DATE',3.6);cell(17,27.,38,33,'06 97')
 T(3.4,37.8,'BLUE2 X-RAY',4.);T(41,38,'MADE IN U.S.A.',2.6,'lm')
 d.ellipse((3.4*k,3.2*k,10.2*k,10.*k),outline=W_,width=6);d.text((6.3*k,6.*k),'U',font=A_(int(3.4*k)),fill=W_,anchor='mm');d.text((7.8*k,7.4*k),'L',font=A_(int(3.4*k)),fill=W_,anchor='mm');T(6.8,11.8,'LISTED',1.7,'mm');T(6.8,14.2,'849C',1.7,'mm');return im
_rt=_rating().resize((1600,880),Image.LANCZOS)
def rating(p,w):
 u=np.where(p.x<0,-(p.y+27),p.y+27);v=p.z-150;c=stamp(p,_rt,40.,22.,np.clip(u+20,0,40),np.clip(v+11,0,22));a=n(p.S('SurfaceImperfections014',k=4.,i=3));r=.36+.04*a;h=np.full(p.shape,.5,'f')+.01*a;s=p.slope('Plastic013B',8,3.,4)
 if w:
  q=soil(p);f=cl(p,3.,22)+.6*(p.x<0);e=np.maximum(np.abs(u)-20,np.abs(v)-11);k=arcs(p,u,v,71 if p.x.mean()<0 else 72,18,20,11,(4,22),(.08,.3),1.2);c=mix(c,.65*k,(150,148,140));h=h-.05*k;k=np.exp(np.minimum(e,0)/1.2)*sat(.4+.5*f);c=mix(c,.6*k,(152,148,136));k=sat(.15+.45*q.film);c=mix(c,.30*k,(126,118,98));r=r+.15*k;k=step(u+v-27+1.*f,-.4,.4);c=mix(c,.95*k,(186,183,170))
 return c,sat(r),np.zeros(p.shape,'f'),h,s
_films=[np.load(f'films/film{i}.npy') for i in range(4)]
def opal(p,w):
 x,z=p.x,p.z;i=int(np.round(p.x.mean()<0)*0+(2 if x.mean()>0 else 0)+(1 if (x.mean()-CX[int(x.mean()>0)])>0 else 0));k_,t=tubes(x,z,i);e=k_[...,None]*t*.94;cx=CX[i//2]+(-1,1)[i%2]*221.75;d=np.minimum(220.75-np.abs(x-cx),np.minimum(z-66,430-z))
 e=e*(1-.35*np.exp(-np.maximum(d,0)/5.)[...,None]*np.array([.5,.8,1.2],'f'));c=full(p,(214,215,208))
 if w:k=arcs(p,x-cx,z-150,81+i,60,220,90,(20,160),(.12,.5),.2);e=e*(1-.18*k)[...,None];c=mix(c,.3*sat(.4+.4*cl(p,2.,6)),(186,172,138))
 return lit(p,w,c,e,.24,.30)
def _film(p,w,i):
 cx,t=FILM[i];t=np.radians(t);dx,dz=p.x-cx,p.z-FZ;u,v=dx*np.cos(t)+dz*np.sin(t),-dx*np.sin(t)+dz*np.cos(t);im=_films[i];P_=np.clip((u+FW/2)*4,0,FW*4-1).astype('f'),np.clip((FH/2-v)*4,0,FH*4-1).astype('f');a=cv.remap(im,*P_,cv.INTER_LINEAR);k_,tint=tubes(p.x,p.z,i)
 U,V_=np.abs(u)-FW/2,np.abs(v)-FH/2;co=np.hypot(np.maximum(U+16,0),np.maximum(V_+16,0))-16;bare=step(co,-.12,.12);v_=a*(1-bare)+1.02*bare # outside the round corners the bare lit sheet shows
 g=v_**1.18;blue=np.array([.80,.93,1.],'f')*(1-g[...,None])+np.array([.97,.99,1.],'f')*g[...,None];e=(.012+.955*g)[...,None]*blue*tint*k_[...,None]
 c=mix(full(p,(20,24,31)),.85*g,(150,162,172));c=mix(c,bare,(214,215,208))
 if i==2: # grease pencil: the break ringed, an arrow to it
  X0,Y0=(228/383-.5)*FW,(.5-(600-384)/383)*FH;R_=np.hypot((u-X0)*1.,(v-Y0)*1.15);th=np.arctan2(v-Y0,u-X0);q_=ga(R_-33-2.2*np.sin(2*th+.6)-1.1*np.sin(3*th),.75)*(np.abs(th-1.1)>.10)
  ax,ay=X0+58,Y0-66;L=np.array([-24.,33.]);l=np.hypot(*L);d_=L/l;s_=(u-ax)*d_[0]+(v-ay)*d_[1];n_=-(u-ax)*d_[1]+(v-ay)*d_[0];q_=np.maximum(q_,ga(n_-.6*np.sin(s_/9),.7)*step(np.abs(s_-l/2),l/2+.4,l/2-.4))
  for sg in(-1,1):q_=np.maximum(q_,ga(n_+sg*(l-s_)*.55,.7)*(s_>l-10)*(s_<l+.5))
  q_=q_*sat(.75+.3*n(p.S('PaintedMetal014','Roughness',14,3)));c=mix(c,.9*q_,(226,206,92));e=e*(1-.55*q_)[...,None]+q_[...,None]*np.array([72,58,10],'f')
 if w:
  q=soil(p);k=arcs(p,u,v,91+i,46,216,175,(18,200),(.05,.16),.35)+.8*arcs(p,u,v,97+i,30,216,175,(4,40),(.06,.2),1.4);k=sat(k)*(1-bare);e=e+(k*46*k_)[...,None]*np.array([.85,.95,1.],'f');c=mix(c,.35*k,(150,155,160)) # emulsion scratched through, as in the game's picture
  fp=sat(n(p.S('Fingerprints002','Roughness',3.4,7+i))*.5-.75);ed=np.exp(np.maximum(np.maximum(U,V_),-60)/16);k=fp*sat(ed+.12);c=mix(c,.5*k,(120,124,126));e=e*(1-.10*k)[...,None]
  k=ga(np.maximum(U,V_)+1.2,.9)*sat(.5+.4*cl(p,2.,8))*(1-bare);c=mix(c,.3*k,(170,170,160));e=e+(k*22)[...,None]
 if i==3 or i==0: # strip of old tape over the corner
  X1,Y1=(FW/2-26,FH/2-21) if i==3 else (-FW/2+30,-FH/2+3);an=np.radians(-38 if i==3 else 4);a1=(u-X1)*np.cos(an)+(v-Y1)*np.sin(an);b1=-(u-X1)*np.sin(an)+(v-Y1)*np.cos(an);k=step(np.maximum(np.abs(a1)-24-.5*np.sin(b1*2.6),(np.abs(b1)-8)),.15,-.15);cr=sat(.5+.4*n(p.S('Paper004','Roughness',9,3)));c=mix(c,.9*k,(196,176,120));e=e*(1-k[...,None]*(1-.42*np.array([1.,.80,.44],'f')*(.85+.3*cr[...,None])))
 c_,r,m,h,s,_,e=lit(p,w,c,e,.20,.05);s=s*.4
 if w:r=sat(r+.10*sat(cl(p,1.4,31)))
 return c_,r,m,h,s,None,e
def film0(p,w):return _film(p,w,0)
def film1(p,w):return _film(p,w,1)
def film2(p,w):return _film(p,w,2)
def film3(p,w):return _film(p,w,3)
if __name__=='__main__':run(globals())
