"""Dark brown bottle glass (old picture about 54,32,22) turning dull green up the neck as on the old model, opaque and smooth, with a printed paper label where the old one has it: near black brown ground, yellow title band, orange rays, dark red hill, small yellow line, pale patch at the left. DEAD DEER is a beer of the game. No numbers: the bottle repeats. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t/=t.std();return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP)
def folds(p,H):gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
Q=16;LW,LH=196.,99.;Z0=19.;MID=-95. # label: width round the body, height, lower edge, direction it faces
@lru_cache(1)
def art():
 "The printed label, Q pixels per mm. x from the middle, z from the foot of the bottle."
 w,h=int(LW*Q),int(LH*Q);I=Image.new('RGB',(w,h),(34,19,9));d=ImageDraw.Draw(I);X=lambda x:(x+LW/2)*Q;Y=lambda z:(LH-(z-Z0))*Q
 cx,cz=4.,50.
 for i in range(26): # rays of the evening sky, brown and orange in turn
  t0,t1=[np.radians(2+176*(i+k)/26) for k in(0,1)];c=(128,68,14) if i%2 else (74,38,12);d.polygon([(X(cx),Y(cz))]+[(X(cx+150*np.cos(t)),Y(cz+150*np.sin(t))) for t in(t0,t1)],fill=c)
 d.rectangle([0,0,X(-62),h],fill=(34,19,9));d.rectangle([X(66),0,w,h],fill=(34,19,9));d.rectangle([0,Y(48),w,h],fill=(34,19,9))
 d.polygon([(X(a),Y(b)) for a,b in((-62,48),(-40,58),(-30,56),(-14,72),(-6,79),(4,84),(13,78),(24,70),(36,60),(47,63),(66,48))],fill=(84,10,12))
 d.polygon([(X(a),Y(b)) for a,b in((4,84),(13,78),(24,70),(36,60),(47,63),(66,48),(30,48),(16,62),(12,72))],fill=(58,6,12))
 bone=(226,206,160);line=lambda P,t:(d.line([(X(cx+a),Y(b)) for a,b in P],fill=bone,width=int(t*Q),joint='curve'),[d.ellipse([X(cx+a)-t*Q/2,Y(b)-t*Q/2,X(cx+a)+t*Q/2,Y(b)+t*Q/2],fill=bone) for a,b in P])
 for s in(-1,1): # antlers and skull of a stag
  line([(s*3,72.5),(s*7,75),(s*12,78.5),(s*15.5,83),(s*16,89)],1.9);line([(s*7,75),(s*7.5,80),(s*6.5,84.5)],1.4);line([(s*12,78.5),(s*11.8,83.5),(s*10.6,87.5)],1.4);line([(s*15.5,83),(s*19.5,85),(s*21.5,88)],1.3)
 d.polygon([(X(cx+a),Y(b)) for a,b in((-4.6,73.5),(4.6,73.5),(6.6,68.5),(4.6,64.5),(3.,57.5),(2.4,53),(0,51.6),(-2.4,53),(-3.,57.5),(-4.6,64.5),(-6.6,68.5))],fill=bone)
 for s in(-1,1):d.ellipse([X(cx+s*3.4-1.5),Y(69.4),X(cx+s*3.4+1.5),Y(65.8)],fill=(46,12,10));d.polygon([(X(cx+s*.4),Y(58)),(X(cx+s*1.6),Y(54.6)),(X(cx+s*.4),Y(54))],fill=(46,12,10))
 d.rectangle([X(-62),Y(48.6),X(66),Y(48)],fill=(176,126,28))
 def text(s,x,z,high,fnt,col,wide=None,edge=0,bend=0.):
  f=font(fnt,int(high*Q*1.5));b=f.getbbox(s,stroke_width=edge);m=Image.new('RGBA',(b[2]-b[0]+4,b[3]-b[1]+4),(0,0,0,0));ImageDraw.Draw(m).text((2-b[0],2-b[1]),s,font=f,fill=col,stroke_width=edge,stroke_fill=(24,12,6));H=int(high*Q);m=m.resize((int((wide or high*m.width/m.height)*Q),H),Image.LANCZOS)
  if bend:
   a=np.asarray(m);e=int(bend*Q);o=np.zeros((H+e,a.shape[1],4),'u1')
   for k in range(a.shape[1]):j=int(e*(2*k/a.shape[1]-1)**2);o[j:j+H,k]=a[:,k]
   m=Image.fromarray(o)
  I.paste(m,(int(X(x)-m.width/2),int(Y(z+high/2))),m)
 P=[(x,111.5-4*(x-cx)**2/60**2) for x in np.linspace(cx-60,cx+60,60)];d.polygon([(X(a),Y(b+4)) for a,b in P]+[(X(a),Y(b-18.5)) for a,b in P[::-1]],fill=(40,20,8));text('DEAD DEER',cx,104.6,17.5,'georgiab.ttf',(228,172,16),112,int(.9*Q),4.)
 text('LAGER BEER',cx,38.6,7.4,'georgiab.ttf',(222,170,34),74);text('BREWED AND BOTTLED IN STILWATER',cx,29.,3.,'georgiab.ttf',(206,164,70),88)
 x0=-81.;d.rectangle([X(x0-8.5),Y(60),X(x0+8.5),Y(34)],fill=(190,178,156)) # pale patch
 for i,s in enumerate(('RETURN','FOR','DEPOSIT')):text(s,x0,54-7*i,3.4 if i!=1 else 2.8,'georgiab.ttf',(52,22,14),13.4 if i!=1 else 6.)
 x1=84.
 for i,s in enumerate(('SERVE','COLD')):text(s,x1,56-8*i,4.2,'georgiab.ttf',(198,148,44),13.6)
 for e,c in((1.2,(176,126,28)),(2.6,(110,72,22))):d.rectangle([e*Q,e*Q,w-e*Q,h-e*Q],outline=c,width=int(.55*Q))
 return cv.GaussianBlur(np.asarray(I).astype('f'),(0,0),Q/14.)
def glass(p,w):
 r_=np.hypot(p.x,p.y);t=np.arctan2(p.y,p.x);inn=step(-(p.N[...,0]*p.x+p.N[...,1]*p.y)/np.maximum(r_,1.),.2,.6)*(p.z>200);inn=np.maximum(inn,((p.z<235)&(p.z>210)&(r_<10.2)).astype('f'));x=43.*((t-np.radians(MID)+np.pi)%(2*np.pi)-np.pi);wall=step(r_,41.5,42.6)*(np.abs(p.N[...,2])<.5)
 bot=(p.N[...,2]<-.75)&(p.z<8);C=2*np.pi*43;K=sat((x-95)/40.)
 def fld(s,g,h):
  z=p.z/h;q=soft(s,(x+300)/g,z)*(1-K)+soft(s,(x+300-C)/g,z)*K;return np.where(bot,soft(s,p.x/g+9,p.y/g+9),q)/np.sqrt(np.where(bot,1.,K*K+(1-K)**2)) # closes at the back, flat below
 a=x+300;f1,f2,f3,f4=fld(1,38,60),fld(2,12,16),fld(3,4.5,5),fld(4,1.7,1.7)
 k=step(p.z+4*f1,150,200);b=np.array((50,28,17),'f')*(1-k)[...,None]+np.array((47,51,33),'f')*k[...,None];b=mix(b,.6*step(p.z,252,262),(42,56,37));c=b*(1+.05*f1+.03*f2)[...,None];c=mix(c,.35*step(60-p.z,0,60),(30,16,10));c=mix(c,.85*inn,(12,10,7));r=.15+.018*f1+.02*f2+.012*f3;H=.05*f1+.012*f2
 seam=ga(np.abs(np.abs((np.degrees(t)-85+180)%360-180)-90)*.0175*r_,.35)*(p.z>8)*(p.z<253)*(1-inn);H=H+.10*seam # mould seam on both sides
 rib=step(r_,31.5,32.5)*step(38.5-r_,0,1)*(p.z<4);H=H+.35*rib*np.sin(t*64);m=0*r
 # paper label
 if (wall>0).any():
  L=art();u,v=(x+LW/2),(LH-(p.z-Z0));wob=.35*f3+.25*f2;e=np.minimum(np.minimum(u,LW-u),np.minimum(v,LH-v))+wob*.5;tear=np.hypot(u-LW+2,v-LH+3)-13-1.8*f2-.9*f3-.5*f4;e=np.minimum(e,tear);on=step(e,0,.22)*wall;wr=ga(soft(8,a/30,p.z/9),.12)*step(9-e,0,8)
  ink=cv.remap(L,np.float32(u*Q-.5),np.float32(v*Q-.5),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE);ink=ink*(1+.03*f3+.03*f4)[...,None];rl=.62+.05*f2+.04*f3+.03*f4;Hl=.22+.02*f4+.02*f3+.10*wr
  if w:
   ink=mix(ink,.10*step(f1+.4*f2,.2,1.8),(120,92,58));rub=step(f2*.6+.7*f3+.5*f4+1.5*step(2.2-e,0,2.2)+.35*step(x,45,90),2.3,3.);rub=rub*step(np.minimum(e,60)*-1+9,0,6);ink=mix(ink,.6*rub,(158,140,112));fib=step(1.-e,0,.8);ink=mix(ink,.55*fib,(166,148,120));ink=mix(ink,.22*wr,(150,128,96));run_=step(soft(9,a/7,p.z/90),1.,2.2);ink=mix(ink,.14*run_,(28,18,12));rl=rl+.06*rub
  c=c*(1-on)[...,None]+ink*on[...,None];r=r*(1-on)+rl*on;H=H*(1-on)+Hl*on
 else:on=0*r
 if not w:return c,r,m,.5+.05*H,folds(p,H)
 p.ao=np.maximum(p.ao,.45);g=(1-on)*(1-inn);wear=ga(r_-42.9,.5)*step(p.z,122,127)*step(138-p.z,0,5)*step(.35*f2+.5*f3+.7*f4,-.6,2.2);c=mix(c,.22*wear*g,(120,108,92));r=r+.25*wear*g # rubbed ring at the shoulder
 dr=step(fld(11,30,44)+.25*f2,.4,2.4)*g;c=mix(c,.07*dr,(112,98,76));r=r+.14*dr;low=step(16+4*f2-p.z,0,14)*g;c=mix(c,.30*low*step(f3+.5*f4,-.8,1.2),(96,80,58));r=r+.25*low
 q=soil(p);q.dust=.10*q.dust;q.grime=.35*q.grime;r=r+.05*q.hand*g+.05*(q.cloud*.3)*g;return dirt(p,q,c,sat(np.clip(r,.08,.95)),m,.5+.05*H,folds(p,H),grime=(30,22,15),dust=(120,110,92))
if __name__=='__main__':run(globals())
