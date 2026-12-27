"""python -X utf8 paint.py [sheet names] [clean] [worn]. Wall sharps bin: see-through red tub with the contents as shadows, frosted hood and tray, cream coated wire holder, lock, label."""
from pathlib import Path
exec(compile((Path.cwd().parents[2]/'Office/Kit/vessel_paint.py').read_text(encoding='utf8'),'vessel_paint','exec'))
_coat=coat
def turned(im,x,y,a,k):im=im.rotate(a,expand=True,resample=Image.BICUBIC);return im,(int(x*k-im.width/2),int(y*k-im.height/2))
def syringe(k,L,r,cap,body=(196,186,174),line=(70,54,50)):
 "One used syringe seen from the side, needle cap to the right."
 im=Image.new('RGBA',(int((L*1.75+10)*k),int((r*3.4)*k)),(0,0,0,0));d=ImageDraw.Draw(im);y=im.height/2;q=lambda x0,x1,h,c,rd=0:d.rounded_rectangle([x0*k,y-h*k,x1*k,y+h*k],rd*k,fill=c)
 q(0,1.6,r*1.1,body);q(1.6,L*.42,r*.45,tuple(int(v*.88) for v in body));q(L*.42,L*.46,r*1.6,body);q(L*.46,L*1.2,r,body,.6);q(L*.62,L*.70,r*.9,(52,44,42));q(L*1.2,L*1.27,r*.4,body);q(L*1.27,L*1.70,r*.55,cap,.5)
 for i in range(9):x=(L*(.74+.05*i))*k;d.line([x,y-r*k,x,y-r*k*(.1 if i%2 else -.2)],fill=line,width=max(1,int(.25*k)))
 return im
def heap(W,H,k,seed,n_,bg,floor=None):
 "A pile of used syringes and lancets, W x H millimetres. With `floor` the pile stands on the lower edge and thins out upward."
 im=Image.new('RGB',(int(W*k),int(H*k)),bg);g=np.random.default_rng(seed);caps=[(206,96,38),(206,96,38),(178,172,164),(70,96,140),(200,160,60)]
 for i in range(n_):
  L=g.uniform(46,74);y=g.uniform(0,H) if floor is None else H-floor*g.beta(1.1,1.7);a=g.uniform(0,360) if floor is None else g.normal(0,24)+180*(g.random()<.5);t,at=turned(syringe(k,L,L*.06+g.uniform(0,1.2),caps[g.integers(5)]),g.uniform(0,W),y,a,k)
  s=Image.new('RGB',t.size,(16,6,6));al=t.getchannel('A');im.paste(s,(at[0]+int(.8*k),at[1]+int(1.2*k)),al.filter(ImageFilter.GaussianBlur(1.2*k)).point(lambda v:int(v*.6)));im.paste(t.convert('RGB'),at,al)
 return im
from PIL import ImageFilter
SIDE=heap(340,160,6,11,46,(34,10,9),64.).filter(ImageFilter.GaussianBlur(4))
def red(p,w):
 a=n(p.S('Plastic012B','Roughness',5,3));front=np.abs(p.N[...,1])>.7;u=np.where(front,p.x,p.y+90)+170;z=np.clip(p.z,0,160);inner=(p.x*p.N[...,0]+p.y*p.N[...,1]<0)&(p.z>100)
 up=step(z+7*patches(p,3,30),52,78);c=mix(full(p,(172,28,24)),up,(210,40,32));sh=np.stack([stamp(p,Image.fromarray(np.asarray(SIDE)[...,i]),340,160,np.clip(u,0,340),z) for i in range(3)],-1);lum=sh.mean(-1)/255
 k=(1-up)*(~inner);c=c*(1+.62*(np.maximum(lum,.17)-.32)*k)[...,None]+np.float32([34,46,38])*(sat(lum*1.6-.55)*k)[...,None];c=mix(c,.55*inner,(120,16,15));c=c*(1+.018*a)[...,None]
 r=.30+.03*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.004*a;s=p.slope('Plastic010',6,5.,4);line=np.exp(-(p.y/.45)**2)*(np.abs(p.N[...,0])>.7)*(~inner);h=h+.09*line;c=c*(1+.10*line)[...,None] # mould line on both narrow sides
 corner=sat(1-np.abs(np.maximum(np.abs(p.N[...,0]),np.abs(p.N[...,1])))*1.02)*3.;c=c*(1+.10*sat(corner))[...,None] # thicker wall in the corners glows
 if w:
  q=soil(p);wire=(np.abs(p.z-52)<17)*(~inner);sc_=sat(q.scr*(.35+.9*wire)*(.7+.5*sat(q.cloud)));c=mix(c,.42*sc_,(222,132,118));r=r+.16*sc_;h=h-.03*sc_
  haze=sat(.35+.4*patches(p,31,26))*(~inner);r=r+.12*haze;c=mix(c,.07*haze,(214,150,138));foot=step(p.z,9,1);c=mix(c,.30*foot*sat(.5+.4*patches(p,33,5)),(212,150,138))
  dust=step(p.z,146,153)*(~inner)*sat(.55+.4*patches(p,35,7));c=mix(c,.42*dust,(132,104,94));r=r+.25*dust
  for x,z0,L_,ww in((104,150,74,1.5),(-128,150,46,1.1)):d_=np.exp(-((p.x-x-.8*patches(p,37,9))/ww)**2)*step(p.z,z0-L_,z0-L_+4)*(p.N[...,1]<-.7);c=mix(c,.42*d_,(96,40,30));r=r+.2*d_ # dried runs from the rim
 return c,sat(r),m,h,s
def redfloor(p,w):
 c=full(p,(120,18,16));a=n(p.S('Plastic012B','Roughness',5,3));d=np.hypot(p.x,p.y);h=np.full(p.shape,.5,'f')+.08*np.exp(-((d-4)/.6)**2);c=c*(1+.03*a)[...,None];r=np.full(p.shape,.42,'f')
 if w:q=soil(p);c=mix(c,.35*sat(q.scr),(190,110,100));r=r+.15*sat(q.scr)
 return c,sat(r),np.zeros(p.shape,'f'),h,p.slope('Plastic010',6,5.,4)
def fill(p,w):
 im=heap(320,150,8,5,58,(26,8,8)).filter(ImageFilter.GaussianBlur(1));u,v=np.clip(p.x+160,0,320),np.clip(p.y+75,0,150);c=np.stack([stamp(p,Image.fromarray(np.asarray(im)[...,i]),320,150,u,v) for i in range(3)],-1).astype('f');c=c*np.float32([.92,.66,.62]) # all light down here has come through red plastic
 return c,np.full(p.shape,.55,'f'),np.zeros(p.shape,'f'),np.full(p.shape,.5,'f')+.0004*c.mean(-1),p.slope('Plastic010',6,5.,4)
def frosted(p,w,solid,base=(214,211,202),dirty=1.,yellow=0.):
 "Milky polypropylene: more solid at edges, flow lines, grey where hands and dust touch it."
 p.ao=np.maximum(p.ao,.72);a=n(p.S('Plastic012A','Roughness',5,3));flow=n(cv.GaussianBlur(np.random.default_rng(p.seed+3).standard_normal(p.shape,dtype='f'),(0,0),sigmaX=max(.6,1.6*p.s),sigmaY=max(.6,14*p.s)));c=mix(full(p,base),yellow,(206,190,150))*(1+.012*flow+.010*a)[...,None]
 r=.44+.03*a;h=np.full(p.shape,.5,'f')+.006*a;s=p.slope('Plastic010',6,7.,4);al=np.full(p.shape,solid,'f')+.03*flow+.22*sat(p.crest*1.6)
 if w:
  q=soil(p);cl=patches(p,41,14);hand=sat(p.S('Fingerprints002',k=8,i=33)*1.4-.2)*step(cl,.0,.9);g_=sat(.8*q.grime*(.6+.4*cl)+.45*q.dust)*dirty;c=mix(c,.62*g_,(122,114,100));al=al+.30*g_;r=r+.22*g_;c=mix(c,.30*hand,(176,168,152));al=al+.06*hand;r=r+.10*hand
  sc_=sat(q.scr*step(patches(p,43,18),-.3,.7));c=c*(1+.05*sc_)[...,None];al=al+.12*sc_;r=r+.12*sc_;h=h-.02*sc_;spot=step(patches(p,47,2.2),2.0,2.5);c=mix(c,.28*spot*dirty,(138,126,106));al=al+.12*spot
 return c,sat(r),np.zeros(p.shape,'f'),h,s,sat(al)
def frost(p,w):
 k=p.key;c,r,m,h,s,a=frosted(p,w,.56 if k.startswith('frame') else .46 if k.startswith('back') else .58)
 if k.startswith('frame/skirt'): # clip windows and the pinched rim line
  h=h-.05*np.exp(-((p.z-160.5)/.5)**2);c=c*(1-.06*np.exp(-((p.z-160.5)/.6)**2))[...,None]
 return c,r,m,h,s,a
def cheek(p,w):
 c,r,m,h,s,a=frosted(p,w,.34 if 'inner' not in p.key else .20,yellow=.05)
 if not p.key.endswith(('side','inner')):
  for z0 in(246,251,256):e=np.exp(-((p.z-z0)/.8)**2)*(np.abs(np.abs(p.x)-136)<6)*(p.y<0);h=h+.12*e;a=a+.16*e # three grip lines on each cheek
 return c,r,m,h,s,sat(a)
LN=np.array([0,-29.6,18.8])/35.07
def lip(p,w):
 c,r,m,h,s,a=frosted(p,w,.90,(222,219,209),.7);W,H=246.,35.1;k=14;im=Image.new('L',(int(W*k),int(H*k)),0);d=ImageDraw.Draw(im)
 def t(x,y,q,z,f='GOTHICB.TTF'):d.text(((x+W/2)*k,(H-y)*k),q,font=font(f,int(z*k/.72)),fill=255,anchor='mm')
 def arrow(x):P=[(x-4.6,19),(x,26),(x+4.6,19),(x+1.7,19),(x+1.7,10),(x-1.7,10),(x-1.7,19)];d.polygon([((u+W/2)*k,(H-v)*k) for u,v in P],fill=255)
 t(0,26,'PLACE SHARP HORIZONTALLY',5.2);t(0,9,'LIFT TO ASSURE DISPOSAL',5.2);arrow(-74);arrow(74);y=(H-17.5)*k
 q=lambda x0,x1,hh,f=None:d.rectangle([(x0+W/2)*k,y-hh*k,(x1+W/2)*k,y+hh*k],outline=255,width=int(.5*k),fill=f)
 q(-44,-42.8,2.4,255);q(-42.8,-26,1.,None);q(-26,20,1.9,None);q(20,24,.9,255);q(24,46,.3,255)
 for i in range(8):x=(-18+i*4.4+W/2)*k;d.line([x,y-1.9*k,x,y-.4*k],fill=255,width=int(.35*k))
 v=((p.y+53.4)*18.8+(p.z-238.4)*29.6)/35.07;on=((p.N@LN.astype('f'))>.8)&(np.abs(p.x)<122.5)&(v>.3)&(v<H-.3);i=np.where(on,stamp(p,im,W,H,np.clip(p.x+W/2,0,W),np.clip(v,0,H))/255.,0).astype('f')
 if w:i=i*step(patches(p,61,3.)+.5*patches(p,62,16)+1.9,.0,.4)
 return mix(c,.93*i,(30,29,30)),r,m,h,s,np.maximum(a,.95*i)
def drum(p,w):
 c,r,m,h,s,a=frosted(p,w,.55);W,H=96.,32.;k=14;im=Image.new('L',(int(W*k),int(H*k)),0);ImageDraw.Draw(im).text((W*k/2,H*k/2),'FULL',font=font('arialbd.ttf',int(23*k/.72)),fill=255,anchor='mm')
 on=(p.N[...,1]<-.45)&(p.y<-20)&(np.abs(p.x)<W/2-.2)&(np.abs(p.z-214)<H/2-.2);i=np.where(on,stamp(p,im,W,H,np.clip(p.x+W/2,0,W),np.clip(p.z-214+H/2,0,H))/255.,0).astype('f');c=mix(c,.86*i,(188,44,38));return c,r,m,h+.10*i,s,np.maximum(a,.88*i)
def flap(p,w):
 c,r,m,h,s,a=frosted(p,w,.62,(222,220,212),.8);e=step(p.z,285,279.5)+.8*np.exp(-((p.z-281)/.7)**2);c=mix(c,.6*sat(e),(236,235,228));a=sat(a+.2*sat(e));h=h-.08*np.exp(-((p.z-280.5)/.5)**2)
 for x in(-58,-28,28,58):d=np.hypot(p.x-x,p.z-341);k=np.exp(-((d-5)/.5)**2);h=h+.08*k;a=sat(a+.10*k) # round marks of the ejector pins
 return c,r,m,h,s,a
CREAM=(196,185,158)
def cream(p,w,chips=1.):
 c,r,m,h,s=_coat(p,w,CREAM,.5,.6)
 if w:
  g=patches(p,71,3.2)+.7*patches(p,72,24);bare_=step(g+.9*((p.y<-78)&(np.abs(p.z-55)<20)),2.15,2.4)*chips;ring=step(g+.9*((p.y<-78)&(np.abs(p.z-55)<20)),1.95,2.15)*chips*(1-bare_);c=mix(c,.95*bare_,(118,114,108));m=np.maximum(m,.85*bare_);r=r*(1-bare_)+.42*bare_;c=mix(c,.45*ring,(120,84,54));h=h-.07*bare_
 return c,sat(r),m,h,s
def wire(p,w):return cream(p,w)
def strip(p,w):return cream(p,w,.8)
def weld(p,w):
 c,r,m,h,s=cream(p,w,.6);e=patches(p,75,1.6);h=h+.04*e
 if w:k=step(e+.8*sat(1-p.ao),.9,1.5);c=mix(c,.75*k,(108,68,42));r=r+.2*k
 return c,sat(r),m,h,s
def chrome(p,w):return metal(p,w,(200,201,203),'Metal049B',8,1.2,.13,.03,.18,.25,.3)
def lockface(p,w):
 c,r,m,h,s=metal(p,w,(190,190,190),'Metal049B',8,1.6,.17,.03,.3,.2,.4);x,z=p.x-199,p.z-153;a=np.radians(10);u,v=x*np.cos(a)+z*np.sin(a),-x*np.sin(a)+z*np.cos(a);d=np.hypot(x,z)
 ring=np.exp(-((d-6.6)/.28)**2);c=c*(1-.55*ring)[...,None];h=h-.12*ring;hole=step(np.maximum(np.abs(u)/.85,np.abs(v)/3.7),1.12,.94);notch=step(np.maximum(np.abs(u-.75)/.75,np.abs(v-1.3)/.9),1.15,.9);hole=np.maximum(hole,notch);c=mix(c,hole,(9,9,10));m=m*(1-hole);r=r*(1-hole)+.8*hole;h=h-.35*hole
 if w: # scratches where the key misses the slot
  g=np.random.default_rng(3)
  for _ in range(16):t=g.uniform(-.5,.5)+a+pi/2;o=g.uniform(-2.4,2.4);e=np.exp(-((-x*np.sin(t)+z*np.cos(t)-o)/.09)**2)*step(d,5.6,3.5)*(1-hole);c=c*(1+.16*e)[...,None];r=r+.10*e
 return c,sat(r),m,h,s
def biohazard(R,k,col,bg):
 "Sign as in the regulation's figure: ring 1, gap 4, hole 6, circles 21 and 30 across, 11 and 15 off the middle. R = its half height in millimetres."
 S=int(2*R*k);u=R*k/28.;im=Image.new('L',(S,S),0);d=ImageDraw.Draw(im);cx,cy=S/2,S/2+3.*u;C=[(cos_(t),-sin_(t)) for t in np.radians([90,210,330])];o=lambda x,y,q,f,t=d:t.ellipse([x-q,y-q,x+q,y+q],fill=f)
 for a,b in C:o(cx+11*u*a,cy+11*u*b,15*u,255)
 for a,b in C:o(cx+15*u*a,cy+15*u*b,10.5*u,0)
 for a,b in C:q=np.array([-b,a]);P=[np.array([cx,cy])+u*(np.array([a,b])*L+q*W_) for L,W_ in((20,-2),(30,-2),(30,2),(20,2))];d.polygon([tuple(v) for v in P],fill=0);P=[np.array([cx,cy])+u*(np.array([a,b])*L+q*W_) for L,W_ in((0,-.5),(9,-.5),(9,.5),(0,.5))];d.polygon([tuple(v) for v in P],fill=0)
 o(cx,cy,3*u,0);g=Image.new('L',(S,S),0);e=ImageDraw.Draw(g);o(cx,cy,13.5*u,255,e);o(cx,cy,10*u,0,e);k_=Image.new('L',(S,S),0);e=ImageDraw.Draw(k_)
 for a,b in C:o(cx+15*u*a,cy+15*u*b,9.5*u,255,e)
 im=Image.fromarray(np.maximum(np.asarray(im),np.minimum(np.asarray(g),np.asarray(k_))));out=Image.new('RGB',(S,S),bg);out.paste(col,(0,0),im);return out
cos_,sin_=np.cos,np.sin
def label_():
 W,H=126.,80.;k=22;wh=(228,224,212);bk=(26,25,26);og=(214,92,28);im=Image.new('RGB',(int(W*k),int(H*k)),wh);d=ImageDraw.Draw(im)
 def t(x,z,q,s,f='arial.ttf',c=bk,a='mm'):d.text((x*k,(H-z)*k),q,font=font(f,int(s*k/.72)),fill=c,anchor=a)
 def box(x0,z0,x1,z1,**q):d.rectangle([x0*k,(H-z1)*k,x1*k,(H-z0)*k],**q)
 for s,x0,x1 in((-1,5,42),(1,121,84)):box(min(x0,x1)+(4 if s<0 else 0),74.3,max(x0,x1)-(4 if s>0 else 0),75.7,fill=bk);d.polygon([(x0*k,(H-75)*k),((x0-s*7)*k,(H-77.4)*k),((x0-s*7)*k,(H-72.6)*k)],fill=bk)
 t(63,75,'RECOMMENDED FILL LINE',2.,'arialbd.ttf');d.rounded_rectangle([2.4*k,(H-70.5)*k,123.6*k,(H-2.6)*k],2.2*k,outline=bk,width=int(.6*k));box(64,2.9,123.3,70.2,fill=og);box(63.6,2.9,64.1,70.2,fill=bk)
 a=wordmark(bk,49,10,wh,1.).resize((49*k,10*k),Image.LANCZOS);im.paste(a,(8*k,int((H-69.4)*k)));t(33,55.6,'SHARPS CONTAINER',3.7,'arialbd.ttf');t(33,50.4,'5 QUART',4.2,'ariblk.ttf')
 box(5,40.4,61.4,47.2,outline=bk,width=int(.3*k));t(33.2,45.3,'CAUTION: Do not reach into this container.',1.8);t(33.2,42.3,'Do not force sharps. Do not overfill.',1.8);t(33,37.2,'INFECTIOUS WASTE',2.7,'arialbd.ttf');t(33,33.4,'SINGLE USE ONLY',2.7,'arialbd.ttf')
 g=np.random.default_rng(8);x=8.
 while x<57:
  b=g.choice([.35,.35,.7,1.05]);box(x,15.6,x+b,22.4,fill=bk);x+=b+g.choice([.35,.35,.7,1.05])
 t(32.6,13.8,'*5Q-1407*',1.8);t(6,9.4,'Reorder No. 5Q-1407',1.9,'arialbd.ttf',a='lm');t(6,5.8,'Case of 20    LOT 1407206',1.7,a='lm')
 im.paste(biohazard(22,k,bk,og),(int(71.6*k),int((H-61.4)*k)));t(93.7,64.6,'DANGER',4.4,'ariblk.ttf');t(93.7,15.4,'BIOHAZARD',4.8,'ariblk.ttf');t(93.7,9.4,'Keep out of reach of children',2.,'arialbd.ttf');t(93.7,6.,'Replace when full',1.9);return im,W,H
def label(p,w):
 im,W,H=label_()
 if w: # date in felt pen, as the wards write it
  k=22;t=Image.new('L',(44*k,10*k),0);ImageDraw.Draw(t).text((22*k,5*k),'START 3/02',font=font('segoeprb.ttf',int(4.2*k/.72)),fill=235,anchor='mm');t=t.rotate(2,resample=Image.BICUBIC);im.paste((34,38,92),(6*k,int((H-32)*k)),t)
 u,v=np.clip(p.x+14+W/2,0,W),np.clip((p.z-80)/.99763+H/2,0,H);c,r,m,h,s=sheetlabel(p,w,im,W,H,u,v,(150,120,104),((104,1.8,34.),(12,1.4,22.)),((W,0,4.),),seed=81)
 if w:
  e=np.minimum(np.minimum(u,W-u),np.minimum(v,H-v));c=mix(c,.5*np.exp(-e/.7)*sat(.5+.4*patches(p,83,5)),(116,92,80));sc_=sat(soil(p).scr*step(patches(p,85,14),.1,.9));c=mix(c,.45*sc_,(226,190,164));r=r+.1*sc_
 return c,sat(r),m,h,s
if __name__=='__main__':run(globals())
