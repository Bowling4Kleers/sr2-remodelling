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
 c,r,m,h,s=grain(p,(37,36,35));s=s*.6;b,_=back_place(p)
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
 "Reeded edge strip of soft bright aluminium, pinned every 60 mm, joined at the back."
 seat=p.key.startswith('seat');v=(p.z-407) if seat else back_place(p)[1]-3;v=v if seat else 40-v;H_=44. if seat else 40.;side=np.abs(p.N[...,0])>(np.abs(p.N[...,1]) if seat else np.abs(p.N[...,2]));u=np.where(side,p.y if seat else p.z,p.x)
 c,r,m,h,s=metal(p,w,(158,158,154),'Metal009',4.,2.,.33,.06,.6,.0,.8);face=(v>2.)&(v<H_-2.);gr=np.zeros(p.shape,'f')
 for k in(.17,.31,.69,.83):gr=np.maximum(gr,ga(v-k*H_,.55)*face)
 h=h-.42*gr;c=c*(1-.5*gr[...,None]);r=r+.2*gr;U=(u%60)-30;R=np.hypot(U,v-H_/2);pin=step(R,1.75,1.45)*face;h=h+.34*pin*np.sqrt(np.clip(1-(R/1.9)**2,0,1));ed=ga(R-2.1,.35)*face;c=mix(c,.7*ed,(52,48,42));c=mix(c,.5*pin,(170,166,152))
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
 "Chrome gone grey over the years, nearly black in the shade as in the game; rust comes through on the floor loop."
 c,r,m,h,s=metal(p,w,(126,125,122),'Metal009',6.,1.2,.24,.05,.5,.35,.5)
 if w:
  q=soil(p);f=cl(p,1.1,21);f2=cl(p,5.,22);z=p.z;low=np.exp(-np.maximum(z-6,0)/46.);k=sat(.38+.35*f+.2*q.cloud);c=mix(c,.30*k,(74,71,66));r=r+.12*k;m=m*(1-.15*k)
  pit=step(spots(p,5,1.2,.05)+.62*low*sat(.55+.5*f2)+.30*sat(-p.N[...,2])*sat(.4+.5*f)+.2*f-.32,0,.4);c=mix(c,.88*pit,(92,58,38));r=r+.42*pit;m=m*(1-.85*pit);h=h-.14*pit;halo=sat(cv.GaussianBlur(pit,(0,0),1.5*p.s)*1.6-pit);c=mix(c,.42*halo,(112,86,64))
  k=(p.y<-150)*(z<170)*(p.N[...,1]<.2)*sat(.2+.7*f2);c=mix(c,.42*k,(56,53,49));r=r+.2*k;m=m*(1-.5*k) # shoe polish where feet hook round the legs
  k=arcs(p,p.gu,p.gv,71,34,900,60,(5,40),(.1,.5),1.);c=mix(c,.5*k,(168,168,164));h=h-.05*k
  k=sat(p.N[...,2])*sat(.35+.45*q.film)*(z<60);c=mix(c,.5*k,(126,118,102));r=r+.3*k;m=m*(1-.6*k)
 return c,sat(r),sat(m),h,s
def weld(p,w):
 c,r,m,h,s=chrome(p,w);a=cl(p,14,5);h=h+.12*a;return c*(1-.14*sat(.5+a))[...,None],sat(r+.12),m,h,s
def cloth(p,w):
 "Black cambric dust cover stapled under the seat, sagging, torn at one corner."
 wv=n(p.S('Fabric030','Color',9,3));c=full(p,(38,37,36))*(1+.10*wv)[...,None];r=.90+.02*wv;m=np.zeros(p.shape,'f');h=.5+.03*wv;s=p.slope('Fabric030',9,12.,3);x,y=p.x,p.y
 lim=211-.078*y;a_,b_=lim-np.abs(x),212-np.abs(y);rc=np.where(y<0,60.,42.);e=np.where((a_<rc)&(b_<rc),rc-np.hypot(np.maximum(rc-a_,0),np.maximum(rc-b_,0)),np.minimum(a_,b_));along_=np.where(212-np.abs(y)<lim-np.abs(x),x,y);u=(along_%26)-13;st=step(np.abs(e-13),.55,.35)*step(np.abs(u),5.6,5.2);h=h+.3*st-.12*np.exp(-np.abs(e-13)/5)*np.cos(along_*2*pi/26);c=mix(c,st,(142,140,134));m=np.maximum(m,.9*st);r=r*(1-st)+.42*st
 if w:
  q=soil(p);f2=cl(p,1.3,22);k=sat(.4+.4*q.film+.2*f2);c=mix(c,.40*k,(106,99,86));lint=sat(n(p.S('SurfaceImperfections013',k=9,i=3))*.35-.25);c=mix(c,.10*lint,(140,134,122));c=mix(c,.7*st*sat(.3+.6*f2),(106,64,40))
  D=np.hypot((x-150)/46,(y-150)/30)+.16*f2;t=step(D,1.,.94);c=c*(1-t[...,None])+full(p,(116,92,62))*(1+.10*n(p.S('Wood066','Color',2,7)))[...,None]*t[...,None];h=h-.3*t;s=s*(1-t[...,None]);k=ga(D-1.03,.05);c=mix(c,.6*k,(120,114,102));D=np.hypot((x+70)/60,(y+66)/44)+.12*f2;c=mix(c,.4*ga(D-1,.04)+.12*step(D,1,.9),(124,104,74))
 return c,sat(r),m,h,s
def glide(p,w):
 c,r,m,h,s=plastic(p,w,(74,74,72) if p.key.startswith('glide-11') else (33,33,33),.5,relief=9.)
 if w:q=soil(p);k=sat(-p.N[...,2]+.1)*sat(.6+.4*q.film);c=mix(c,.5*k,(104,99,90));r=r+.2*k;k=np.exp(-np.maximum(p.z,0)/2.4)*sat(.5+.5*q.film);c=mix(c,.55*k,(112,100,76))
 return c,sat(r),m,h,s
def fibre(p,w):return rubberlike(p,w,(84,42,32))
def tag(p,w):
 k=22;W2,H2=70,45;im=Image.new('RGB',(W2*k,H2*k),(190,168,130));d=ImageDraw.Draw(im);I=(44,40,36);im.paste(wordmark(I,34,9,(190,168,130),.95).resize((34*k,9*k)),(18*k,4*k));d.text((35*k,17.5*k),'SEATING DIVISION',font=A_(3.4*k),fill=I,anchor='mm');d.line((5*k,21*k,65*k,21*k),fill=I,width=int(.3*k))
 d.text((6*k,25.5*k),'STYLE  1200',font=A_(3.6*k),fill=I,anchor='lm');d.text((6*k,30.6*k),'COVER  BLACK    FRAME  CHROME',font=A_(2.7*k,0),fill=I,anchor='lm');d.text((35*k,38.4*k),'DO NOT REMOVE THIS TAG',font=A_(3.*k),fill=I,anchor='mm');ImageDraw.Draw(im).text((52*k,26*k),'0644',font=font('cour.ttf',int(4.6*k)),fill=(52,60,108),anchor='mm')
 c,r,m,h,s=paperlike(p,im,w,(150,130,98),.72)
 for x0 in(12,58):st=step(np.abs(p.v-3.4),.5,.3)*step(np.abs(p.u-x0),5.2,4.9);c=mix(c,st,(120,96,76));h=h+.3*st;m=m+.7*st
 if w:f=cl(p,3,9);D=p.v-19-5*f;k=step(D,2,-2);c=mix(c,.30*k,(116,86,50));c=mix(c,.5*ga(D,1.1),(92,62,34))
 return c,sat(r),sat(m),h,s
if __name__=='__main__':run(globals())
