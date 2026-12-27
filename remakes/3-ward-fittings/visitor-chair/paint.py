"""python -X utf8 paint.py [sheet names] [clean] [worn]. Visitor chair: black channelled vinyl worn grey where people sit, dull metal edge strip, tarnished square tube."""
from math import pi
from pathlib import Path
_s=(Path.cwd().parents[1]/'AirSupply/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'air_paint','exec'))
A_=lambda q,b=1:font('arialbd.ttf' if b else 'arial.ttf',int(q))
SP=426/13.;BP=330/14.;LEAN=.0405
def back_place(p):e=1/np.hypot(1,LEAN);y,z=p.y-271.,p.z-581.;return z*e+y*LEAN*e,-(y*e-z*LEAN*e) # up the pad, toward the sitter
def grain(p,base):
 a=n(p.S('Leather026','Color',7,1));b=n(p.S('Leather026','Roughness',7,1));c=full(p,base)*(1+.035*a)[...,None];return c,.45+.05*b,np.zeros(p.shape,'f'),np.full(p.shape,.5,'f')+.02*a,p.slope('Leather026',7,11.,1)+.4*p.slope('Leather032',4,7.,2)
def torn(p,c,r,h,s,cut):
 wv=n(p.S('Fabric031','Color',9,5));t=full(p,(138,128,108))*(1+.13*wv)[...,None];c=c*(1-cut[...,None])+t*cut[...,None];r=r*(1-cut)+.92*cut;h=h-.16*cut+.03*cut*wv;s=s*(1-cut[...,None])+p.slope('Fabric031',9,10.,5)*cut[...,None];lip=sat(cv.GaussianBlur(cut,(0,0),1.1*p.s)*1.8-cut);return mix(c,.5*lip,(92,86,76)),r,h,s
def vinyl(p,w):
 "Seams of the channels run left to right as in the game: groove, thread, small puckers pulled in by every stitch."
 c,r,m,h,s=grain(p,(33,32,31));seat=p.key.startswith('seat');x=p.x
 if seat:v,P0,N_,top=p.y+213,SP,13,p.N[...,2]
 else:v,P0,N_,top=back_place(p)[0],BP,14,-p.N[...,1]
 i=np.clip(np.rint(v/P0),1,N_-1);d=v-i*P0;g=ga(d,1.5);h=h-.26*g;c=c*(1-.45*g[...,None]);t=((x+i*1.7)/3.6)%1;on=step(np.abs(t-.5),.40,.30)*step(np.abs(d),.7,.3);c=mix(c,.75*on,(64,62,58));h=h+.22*on
 j=np.random.default_rng(4).normal(0,1,N_+2);pk=np.sin(x*2*pi/(9.5+1.5*j[i.astype(int)])+j[i.astype(int)]*3+1.6*np.sin(x/23+i))*np.exp(-np.abs(d)/4.2)*(1-g);h=h+.10*pk;c=c*(1+.07*pk)[...,None]
 if not w:return c,sat(r),m,h,s
 q=soil(p);f1,f2=cl(p,.8,21),cl(p,1.3,22);c=c*(1+.05*q.cloud+.03*f1)[...,None];hi=sat(np.abs(np.sin(pi*v/P0))*1.6-.6) # crowns of the channels
 wr=crease(p,31,1.5,30,1.3 if seat else .2,1.)+.6*crease(p,32,1.1,18,.5 if seat else 1.2,1.);h=h+.07*wr*sat(.5+.5*f2);c=c*(1+.07*np.minimum(wr,0)*sat(.5+.5*f2))[...,None]
 if seat:
  y=p.y;use=sat(1.05*(ga(x-86,72)+ga(x+84,74))*ga(y-20,150)*sat(.8+.3*f2));bias=.95*np.exp(-np.maximum(y+196,0)/15)*ga(x+88,72)*sat(.4+.6*f2)+.8*np.exp(-np.maximum(y+196,0)/9)*ga(x-122,44)*sat(.3+.7*f2)+.52*use*hi*sat(.1+.6*f2)
  for x0,y0,a,l,wd in((-60,-150,.35,95,2.2),(70,-158,-.30,86,2.4),(-128,-60,1.2,70,2.),(134,-48,-1.15,74,2.),(8,60,.05,110,1.8)): # folds of a slack cover
   T_=(x-x0)*np.cos(a)+(y-y0)*np.sin(a);D_=-(x-x0)*np.sin(a)+(y-y0)*np.cos(a)-.0018*T_*T_;k=ga(D_,wd)*sat(1-(T_/l)**2)*sat(.7+.4*f2);h=h-.24*k;c=mix(c,.35*k,(92,88,80))
  ring=ga(np.hypot(x+118,y-108)+3*f2-27,1.6);c=mix(c,.30*ring,(96,88,72));k=(np.abs((x-128)*.8+(y-60)*.6)<17)*ga((x-128)*.6-(y-60)*.8+1.2*np.sin(x/3),.7);c=mix(c,.7*k,(120,116,106));h=h-.2*k
 else:
  b=v;use=sat(1.05*ga(x,112)*ga(b-160,92)*sat(.8+.3*f2));bias=.9*np.exp(-np.maximum(318-b,0)/7)*sat(.2+.7*f2)+.45*use*hi*sat(.1+.6*f2)
 c=mix(c,.44*use*(.45+.55*hi),(101,97,90));r=r-.13*use*hi+.05*(1-hi)*use;s=s*(1-.5*(use*hi)[...,None])
 k=hi*sat(.25+.4*f1);c=mix(c,.18*k,(92,89,83));sc_=sat(n(p.S('Scratches003',k=3.2,i=66))*.6)*sat(.5+.5*q.cloud);c=mix(c,.38*sc_,(108,104,96));r=r+.12*sc_;h=h-.05*sc_
 cut=step(bias+.33*spots(p,11,3.,.5)-1.0,0,.12)*step(top,.05,.3);c,r,h,s=torn(p,c,r,h,s,cut)
 net=sat(cl(p,4,41)-.1)*step(n(p.S('PaintedMetal014','Rust',5,42)),1.,2.)*sat(use+.2);c=mix(c,.5*net,(118,111,98));h=h-.1*net
 k=ga(d,2.6)*sat(.55+.5*q.film);c=mix(c,.55*k,(104,96,82));r=r+.2*k;q.dust=q.dust*.7 # crumbs and dust in the seams
 return dirt(p,q,c,sat(r),m,h,s)
def vinyl_rear(p,w):
 c,r,m,h,s=grain(p,(37,36,35));s=s*.28;h=.5+.3*(h-.5);b,_=back_place(p)
 if w:
  q=soil(p);f1,f2=cl(p,.8,21),cl(p,1.3,22);c=c*(1+.05*q.cloud)[...,None];wr=crease(p,31,1.6,40,.3,1.);h=h+.08*wr;k=ga(b-30,34)*sat(.3+.6*f2);c=mix(c,.35*k,(98,92,82))
  k=arcs(p,p.x,b,51,26,260,300,(20,120),(.3,1.3),.6);c=mix(c,.5*k,(112,107,98));h=h-.08*k;k=ga(b-196,2.2)*(np.abs(p.x)>66)*sat(.6+.5*f2);c=mix(c,.5*k,(150,146,136)) # rubs along the ward wall
  cut=step(.95*ga(np.hypot(p.x+92,b-24),17)*sat(.6+.6*f2)+.33*spots(p,11,3.,.5)-1.,0,.12);c,r,h,s=torn(p,c,r,h,s,cut);c,r,m,h,s=dirt(p,q,c,sat(r),m,h,s)
 return c,sat(r),m,h,s
def welt(p,w):
 c,r,m,h,s=grain(p,(35,34,33));t=((p.gu if p.t['w']>p.t['h'] else p.gv)/3.6)%1;h=h+.05*np.sin(t*2*pi)
 if w:
  q=soil(p);f2=cl(p,1.3,22);k=sat(.25+.5*f2);c=mix(c,.4*k,(98,94,86));fr_=(p.y<-196)&(p.z<500)|(p.z>890);cut=step(sat(.1+.75*f2)*fr_+.4*spots(p,11,2.6,.5)-1.,0,.12);c,r,h,s=torn(p,c,r,h,s,cut);k=sat(.35+.4*q.film);c=mix(c,.35*k,(98,90,76))
 return c,sat(r),m,h,s
def band(p,w):
 "Edge strip after Eagle A-219: soft bright aluminium, three grooves, both edges falling away, joined at the back."
 seat=p.key.startswith('seat');v=(p.z-407) if seat else back_place(p)[1]-3;v=v if seat else 40-v;H_=44. if seat else 40.;side=np.abs(p.N[...,0])>(np.abs(p.N[...,1]) if seat else np.abs(p.N[...,2]));u=np.where(side,p.y if seat else p.z,p.x)
 c,r,m,h,s=metal(p,w,(158,158,154),'Metal009',4.,2.,.33,.06,.6,.0,.8);face=(v>2.)&(v<H_-2.);gr=np.zeros(p.shape,'f')
 for k in(.25,.5,.75):gr=np.maximum(gr,ga(v-k*H_,.6)*face)
 h=h-.42*gr;c=c*(1-.45*gr[...,None]);r=r+.2*gr;fall=sat((3.2-v)/3.2)+sat((v-H_+2.4)/2.4);h=h-.3*fall;c=c*(1-.08*fall)[...,None]
 if seat:j=(p.y>150)*(np.abs(p.N[...,1])>.5)*ga(p.x-22,.35)
 else:j=(p.z<640)*(p.N[...,2]<-.5)*ga(p.x+18,.35)
 h=h-.4*j;c=mix(c,.85*j,(40,37,33))
 if w:
  q=soil(p);f=cl(p,1.6,81);f2=cl(p,5.,22);k=sat(.42+.35*f+.2*q.cloud);c=mix(c,.40*k,(108,105,96));r=r+.12*k;m=m*(1-.3*k)
  k=gr*sat(.6+.5*q.film)+.5*ga(gr-.4,.3)*sat(.3+.4*q.film);c=mix(c,.7*sat(k),(46,41,35));r=r+.2*sat(k);m=m*(1-.6*sat(k))
  k=arcs(p,u,v,61,60,440,44,(6,60),(.12,.6),.5)*face;c=mix(c,.6*k,(196,197,192));h=h-.07*k
  k=arcs(p,u,v,62,18,440,30,(10,46),(1.,3.4),.2)*face;c=mix(c,.6*k,(58,54,49));r=r+.2*k;m=m*(1-.5*k) # heels and trolleys
  k=step(spots(p,5,3.,.10)+.3*f2,.1,.9);c=mix(c,.10*k,(176,176,168));r=r+.12*k;m=m*(1-.15*k) # white oxide bloom
  for a,v0,rd in((-150.,30,9.),(96.,14,7.)):D=np.hypot(u-a,(v-v0)*1.3);k=np.exp(-(D/rd)**2)*(~side)*(p.N[...,1]<0);h=h-.5*k;c=c*(1-.10*k)[...,None]
  k=ga(v-H_+1.2,1.4)*sat(.5+.5*q.film);c=mix(c,.7*k,(42,38,33));k=ga(v,1.8)*sat(.5+.5*q.film);c=mix(c,.6*k,(54,48,41))
 return c,sat(r),sat(m),h,s
def chrome(p,w):
 "Chrome dulled grey in patches, as on the ribbed cantilever set; a few rust pits on the floor loop."
 c,r,m,h,s=metal(p,w,(196,196,193),'Metal009',6.,.5,.17,.025,.10,.15,.25)
 if w:
  q=soil(p);f=cl(p,1.1,21);f2=cl(p,5.,22);z=p.z;low=np.exp(-np.maximum(z-6,0)/46.);k=sat(.38+.35*f+.2*q.cloud);c=mix(c,.30*k,(128,126,121));r=r+.10*k;m=m*(1-.08*k)
  pit=step(spots(p,5,1.2,.05)+.62*low*sat(.55+.5*f2)+.12*sat(-p.N[...,2])*sat(.4+.5*f)+.2*f-1.02,0,.4);c=mix(c,.88*pit,(92,58,38));r=r+.42*pit;m=m*(1-.85*pit);h=h-.05*pit;halo=sat(cv.GaussianBlur(pit,(0,0),1.5*p.s)*1.6-pit);c=mix(c,.30*halo,(140,116,92))
  k=(p.y<-150)*(z<170)*(p.N[...,1]<.2)*sat(.2+.7*f2);c=mix(c,.30*k,(72,69,64));r=r+.14*k;m=m*(1-.35*k) # shoe polish where feet hook round the legs
  k=arcs(p,p.gu,p.gv,71,34,900,60,(5,40),(.1,.5),1.);c=mix(c,.5*k,(168,168,164));h=h-.05*k
  k=sat(p.N[...,2])*sat(.35+.45*q.film)*(z<60);c=mix(c,.16*k,(150,143,130));r=r+.10*k;m=m*(1-.15*k)
 return c,sat(r),sat(m),h,s
def print_on(p,im,x0,y0,k):
 "How dark a drawn picture is at each place under the seat, read from below."
 a=1-np.asarray(im.convert('L'),'f')/255.;return cv.remap(a,((x0-p.x)*k).astype('f'),((y0-p.y)*k).astype('f'),cv.INTER_LINEAR,borderValue=0)
def cloth(p,w):
 "Fibre board under the seat after the Daystrom chair of 1972: tan paper face, cover folded over the rim and stapled, two holes, date stamp."
 n1=n(p.S('Fabric030','Color',6,3));c=full(p,(158,122,78));f0=cl(p,.7,5);c=c*(1+.05*f0+.025*n1)[...,None];r=.82+.02*n1;m=np.zeros(p.shape,'f');h=.5+.01*n1;s=.35*p.slope('Fabric030',6,5.,3);x,y=p.x,p.y
 lim=214.3-.078*y;a_,b_=lim-np.abs(x),212-np.abs(y);rc=np.where(y<0,60.,42.);e=np.where((a_<rc)&(b_<rc),rc-np.hypot(np.maximum(rc-a_,0),np.maximum(rc-b_,0)),np.minimum(a_,b_));along_=np.where(212-np.abs(y)<lim-np.abs(x),x,y)
 rag=9.5+3.2*cl(p,3.2,31)+1.4*cl(p,9.,32);fold=step(e,rag+.7,rag-.7);lth=n(p.S('Leather026','Color',7,1));c=mix(c,fold,(36,34,33));c=c*(1+.05*lth*fold)[...,None];h=h+.24*fold;r=r*(1-fold)+.55*fold;c=c*(1-.35*np.exp(-np.maximum(e-rag,0)/2.2)*(1-fold))[...,None]
 u=(along_%38)-19;st=step(np.abs(e-6.),.55,.35)*step(np.abs(u),5.6,5.2);h=h+.2*st;c=mix(c,st,(148,140,122));m=np.maximum(m,.8*st);r=r*(1-st)+.42*st
 for x0,y0 in((-78,92),(78,92)):
  D=np.hypot(x-x0,y-y0);k=step(D,6.6,6.);c=c*(1-.9*k)[...,None];h=h-.45*k;c=mix(c,.4*ga(D-7,.6),(120,92,60))
 im=Image.new('L',(1100,130),255);ImageDraw.Draw(im).text((550,65),'B07OCT1994  G 118',font=font('courbd.ttf',100),fill=20,anchor='mm');c=mix(c,.8*sat(print_on(p,im,62,-8,11.)*(1.05+.35*cl(p,8,33))),(38,34,34))
 if w:
  q=soil(p);f2=cl(p,1.3,22);k=sat(.2+.4*q.film+.25*f2);c=mix(c,.30*k*(1-fold),(104,82,56));c=mix(c,.6*st*sat(.3+.6*f2),(106,64,40))
  for a,b,ra,rb,o in((132,-128,44,30,.5),(-60,140,58,30,.35),(40,-160,70,22,.3)):D=np.hypot((x-a)/ra,(y-b)/rb)+.18*f2;c=mix(c,(1-fold)*(o*ga(D-1,.05)+.35*o*step(D,1.,.9)),(96,66,38)) # old water rings
  k=crease(p,33,1.2,40,.6,1.)*(1-fold);h=h+.05*k;c=c*(1+.05*np.minimum(k,0))[...,None]
 return c,sat(r),m,h,s
def glide(p,w):
 c,r,m,h,s=plastic(p,w,(34,34,34),.5,relief=7.)
 if w:q=soil(p);k=sat(-p.N[...,2]+.1)*sat(.6+.4*q.film);c=mix(c,.5*k,(104,99,90));r=r+.2*k;k=np.exp(-np.maximum(p.z,0)/2.4)*sat(.5+.5*q.film);c=mix(c,.55*k,(112,100,76))
 return c,sat(r),m,h,s
def tag(p,w):
 "Law label as stuffed furniture has to carry it in the United States, two by four and a half inches."
 k=20;W2,H2=51,127;im=Image.new('RGB',(W2*k,H2*k),(196,184,158));d=ImageDraw.Draw(im);I=(40,37,36)
 def T(y,t,q,b=1,x=25.5):d.text((x*k,y*k),t,font=A_(q*k,b),fill=I,anchor='mm')
 L=lambda y:d.line((3*k,y*k,48*k,y*k),fill=I,width=int(.3*k))
 T(6,'UNDER PENALTY OF LAW',3.6);T(10.6,'THIS TAG NOT TO BE REMOVED',2.5);T(13.8,'EXCEPT BY THE CONSUMER',2.5);L(17);T(21,'ALL NEW MATERIAL',3.6);T(25.2,'CONSISTING OF',2.5);T(31,'URETHANE FOAM  80%',3.3);T(35.6,'COTTON FELT  20%',3.3);L(40);T(43.6,'REG. NO.  SW 1206',2.8);L(47)
 for i,t in enumerate(('Certification is made by the manufacturer','that the materials in this article are','described in accordance with law.')):T(51+3.4*i,t,2.15,0)
 L(61.4);T(65.4,'MADE BY',2.4,0);im.paste(wordmark(I,30,8,(196,184,158),.95).resize((30*k,8*k)),(int(10.5*k),68*k));T(80,'SEATING DIVISION',3.);T(84.4,'STILWATER',2.8);L(88);T(92,'Date of Delivery',2.4,0);T(97,'Part No.  1206-S',2.8);T(104,'COVER BLACK   FRAME CHROME',2.2,0);L(109);T(114,'THIS ARTICLE CONTAINS NEW',2.3,0);T(117.6,'MATERIAL ONLY',2.3,0)
 im=im.resize((51*k,116*k),Image.LANCZOS)
 c,r,m,h,s=paperlike(p,im,w,(160,142,110),.72)
 if w:f=cl(p,3,9);D=p.v-90-7*f;k=step(D,-2,2);c=mix(c,.25*k,(126,96,60));c=mix(c,.45*ga(D,1.1),(98,68,40))
 return c,sat(r),sat(m),h,s
if __name__=='__main__':run(globals())
