"""Pale gray white tank paint (original 210 before light, seen about 150 to 175), dull, chalky, dirt running down from the grooves and the lids, gray soot low down, few brown chips; blue gray pipes with orange brown rust as on the old texture. The shell pattern is made the same after half a turn, because both halves share it. Signs of the old model at the old places: burst triangle on the sides, diamond 4 2 0 0 on the ends. No words. See guide/paint.md."""
from painter import *
from PIL import Image,ImageDraw,ImageFont
from math import cos,sin,radians,pi
A=lambda *q:np.array(q,float)
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
@lru_cache(None)
def tile(seed):t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];return np.pad(t/t.std(),(0,1),'wrap')
def soft(seed,u,v):return cv.remap(tile(seed),np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,mm,up=1.):
 nx,ny,nz=[np.abs(p.N[...,k]) for k in range(3)];return nx*soft(seed,p.y/mm,p.z/mm/up)+ny*soft(seed+500,p.x/mm,p.z/mm/up)+nz*soft(seed+900,p.x/mm,p.y/mm)
def folds(p,H):gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def end(p,c,r,m,h,s,dust=.3,ao=.42,grime=(46,45,40)):
 p.ao=np.maximum(p.ao,ao);q=soil(p);q.dust=dust*q.dust;q.grime=.75*q.grime;return dirt(p,q,c,sat(np.clip(r,.25,.95)),sat(m),h,s,grime=grime,dust=(128,126,116))
def rust(c,r,m,G,F,e):
 b=.50*G[0]+.55*G[1]+.50*G[2]+.25*G[3]+e;st=step(b,1.0,2.6);y=b+.5*F[0]+.55*F[1];k=step(y,2.1,2.9);c=mix(c,.42*st,(112,92,74))
 q=np.broadcast_to(np.array((100,70,49),'f'),c.shape)*(1+.10*F[1]+.08*F[0])[...,None];q=mix(q,.4*step(F[0]+.5*F[1],.4,1.8),(122,86,58));q=mix(q,.5*step(-F[0]-.6*F[1],.4,1.8),(58,44,38));k=k*(.65+.35*step(b,1.8,2.8));c=c*(1-k)[...,None]+q*k[...,None];return c,r+.08*st+.20*k,m*(1-k),k
def rusty(p,w,base=(112,108,106),e=0.,dull=0.):
 G=[grain(p,20+i,g) for i,g in enumerate((420,130,42,14))];c=full(p,base)*(1+.03*G[0]+.03*G[1]+.04*G[2]+.03*G[3])[...,None];r=.50+dull+.05*G[1]+.055*G[2]+.03*G[3];m=np.full(p.shape,.35,'f');H=.35*G[1]+.16*G[2]
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 wall=np.sqrt(np.maximum(0,1-p.N[...,2]**2));run=(.75*grain(p,25,55.,14.)+.5*grain(p,26,20.,14.))*wall;c=mix(c,.36*step(run+.4*G[1],.2,2.),(84,85,84));lo=step(-p.N[...,2],-.1,.7);c=mix(c,.30*step(G[1]+.6*G[2]+lo,.7,2.),(164,164,158))
 c,r,m,k=rust(c,r,m,G,(grain(p,28,9.),grain(p,29,4.5)),e+.35*lo+.5*sat(p.crest)+.9*sat(p.crease)-.15);return end(p,c,r,m,.5+.02*G[2],folds(p,H-.4*k),.35)
def screw(p,w):
 G=[grain(p,130+i,g) for i,g in enumerate((30,9,4))];c=full(p,(104,92,80))*(1+.08*G[0]+.06*G[1])[...,None];c=mix(c,.6*step(G[0]+.5*G[1],-.4,1.2),(86,60,46));r=.70+.05*G[0]+.04*G[1];return end(p,c,r,.2+0*r,.5+.02*G[1],folds(p,.1*G[1]),.3,.5)

MID=240.;R0=1474.;AX=1474.
def both(p,seed,mm,up=1.):
 "Grain laid round the tank, up times longer round it than along it. The two halves wear the same picture turned half round, so along the lines where they meet (y 0) it has to read the same from both ends: there x and -x are mixed evenly."
 y,z=p.y,p.z-AX;t=np.abs(np.arctan2(y,-z))*1450.;x=p.x-MID;near=np.exp(-np.minimum(np.minimum(t,np.pi*1450-t),np.abs(y))/(120.+1.2*mm))*np.pi/4;a,b=np.cos(near),np.sin(near)
 g=a*soft(seed,x/mm,t/mm/up)+b*soft(seed,-x/mm,t/mm/up);e=step(np.abs(p.N[...,0]),.55,.75)
 if e.max()>0:u,v=np.abs(y)/mm,z/mm/up;L,R=soft(seed+300,u,v),soft(seed+600,u,v);g=g*(1-e)+e*np.where(x<0,a*L+b*R,a*R+b*L)
 return g
def raster(p,I,q,u,v):
 "Picture I with q pixels per mm, read at u to the right and v up from its middle."
 J=cv.GaussianBlur(np.pad(I,8),(0,0),max(.6,q/max(p.s,.05)*.35));h,w=I.shape;return cv.remap(J.astype('f'),np.float32(u*q+w/2+7.5),np.float32(h/2-v*q+7.5),cv.INTER_LINEAR,borderValue=0)
_C={}
def burst(q=2):
 "Black rounded triangle, yellow field, black burst flying off to the upper left."
 if 'b' not in _C:
  S=700;M=[Image.new('L',(S*q,S*q),0) for _ in range(3)];d=[ImageDraw.Draw(m) for m in M];P=lambda L:[((x+S/2)*q,(S/2-y)*q) for x,y in L]
  def tri(i,w,h,y0,r):
   Q=P([(-w/2,y0),(w/2,y0),(0,y0+h)]);d[i].polygon(Q,fill=255)
   for k in range(3):d[i].line([Q[k],Q[(k+1)%3]],fill=255,width=int(2*r*q));x,y=Q[k];d[i].ellipse([x-r*q,y-r*q,x+r*q,y+r*q],fill=255)
  tri(0,510,416,-207,40);tri(1,404,330,-182,6)
  c=(30,-95)
  for an,r0,r1,w0,w1 in((176,60,185,7,17),(158,55,170,6,16),(138,55,185,6,17),(118,58,190,6,19),(97,58,175,6,17),(196,70,150,6,14),(76,62,120,6,14)):
   t=radians(an);e=A(cos(t),sin(t));n_=A(-sin(t),cos(t));d[2].polygon(P([tuple(A(*c)+e*r0-n_*w0),tuple(A(*c)+e*r1-n_*w1),tuple(A(*c)+e*(r1+9)),tuple(A(*c)+e*r1+n_*w1),tuple(A(*c)+e*r0+n_*w0)]),fill=255)
  for x,y,r in((68,-62,17),(98,-96,12),(58,-28,10),(104,-140,20),(72,-118,13),(40,-150,14),(-4,-160,11),(128,-112,8),(34,4,7)):
   k=[(x+r*(1+.28*sin(5*a_+x))*cos(a_),y+r*(1+.28*sin(5*a_+x))*sin(a_)) for a_ in np.linspace(0,2*pi,9)[:-1]];d[2].polygon(P(k),fill=255)
  _C['b']=[np.asarray(m,'f')/255 for m in M]
 return _C['b']
def digits(q=2):
 if 'd' not in _C:
  F=ImageFont.truetype('arialbd.ttf',120*q);o=[]
  for t in '420':
   I=Image.new('L',(160*q,160*q),0);b=F.getbbox(t);ImageDraw.Draw(I).text((80*q-(b[0]+b[2])/2,80*q-(b[1]+b[3])/2),t,fill=255,font=F);o.append(np.asarray(I,'f')/255)
  _C['d']=o
 return _C['d']
def plate_(p,w,seed):
 G=[grain(p,seed+i,g) for i,g in enumerate((260,80,24,8))];return G,(1-.8*step(.7*G[2]+.6*G[3]+.35*G[1],1.75,2.0) if w else 1.),full(p,(150,146,138))*(1+.05*G[2])[...,None],.52+.06*G[1]+.06*G[2]+.03*G[3]
def close(p,w,G,c,r):
 if w:c=mix(c,.16*step(G[1]+.6*G[2],.2,1.8),(128,122,108));c=mix(c,.25*step(.75*grain(p,205,40.,12.)+.3*G[1],.4,1.9),(96,90,78))
 q=(c,r,0*r,.5+.02*G[2],folds(p,.12*G[2]));return end(p,*q,.2) if w else q
def sign(p,w):
 G,fade,c,r=plate_(p,w,200);u,v=np.where(p.y<0,1,-1)*(p.x-MID),p.z-1495.;I=[raster(p,i,2,u,v) for i in burst()];on=np.maximum(I[0],np.abs(p.N[...,1])<.8)*fade
 c=mix(c,on,(38,36,33));c=mix(c,I[1]*fade,(196,166,44));c=mix(c,I[2]*I[1]*fade,(38,36,33));return close(p,w,G,c,r)
def diam(p,w):
 G,fade,c,r=plate_(p,w,220);u=np.where(p.x<MID,-p.y,p.y);v=p.z-1450.;a=(u+v)/1.41421;b=(v-u)/1.41421;H=176.;d=np.maximum(np.abs(a),np.abs(b));L=lambda x:step(x,-1.5,1.5);f=L(H-14-d)*fade
 c=mix(c,fade,(180,178,170));c=mix(c,L(4-np.abs(d-H+7))*fade,(44,42,39))
 for m_,k in(((a>0)&(b>0),(150,40,32)),((a<0)&(b>0),(46,94,156)),((a>0)&(b<0),(204,162,46)),((a<0)&(b<0),(190,188,180))):c=mix(c,f*m_,k)
 c=mix(c,f*L(3.5-np.minimum(np.abs(a),np.abs(b))),(40,38,36));D=digits();h=H/1.41421-4
 for i,x,y in((1,0,h),(0,-h,0),(2,h,0),(2,0,-h)):c=mix(c,raster(p,D[i],2,u-x,v-y)*fade,(36,34,32))
 return close(p,w,G,c,r)
def white(p,w,g,e=0.,run=None,base=(206,206,203)):
 G=[g(i,s) for i,s in((1,1300),(2,330),(3,95),(4,32))];c=full(p,base)*(1+.03*G[0]+.03*G[1]+.018*G[2]+.012*G[3])[...,None];r=.60+.06*G[1]+.06*G[2]+.045*G[3];m=np.zeros(p.shape,'f');H=2.2*G[1]+.5*G[2]+.12*G[3]
 return G,c,r,m,H
def shell(p,w):
 g=lambda s,mm,up=1.:both(p,s,mm,up);G,c,r,m,H=white(p,w,g)
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 wall=np.sqrt(np.maximum(0,1-p.N[...,2]**2));x=p.x-MID;k=np.clip(np.round(x/955.2),-4,4);d=np.abs(x-955.2*k);low=np.clip((1150-p.z)/1150,0,1);bar=np.abs(x)<4500
 run=.75*g(5,95.,13.)+.55*g(6,30.,15.);c=mix(c,(.10+.30*low)*wall*step(run+.45*G[1],.1,2.),(116,114,107));c=mix(c,.24*wall*step(-run+.4*G[1],.8,2.2),(206,205,199))
 gr=np.exp(-np.maximum(d-6,0)/34.)*bar;c=mix(c,.30*gr*step(G[2]+.6*G[3],-1.6,1.2),(84,79,69));c=mix(c,.12*np.exp(-np.maximum(d-60,0)/60.)*bar*step(run,-.5,1.5),(104,99,88)) # dirt sits in the grooves
 up=1-wall;c=mix(c,.15*step(p.N[...,2],.55,.95)*step(G[1]+.5*G[2],-.3,1.4),(112,108,98)) # settled soot on top
 for q in(-2388.,): # drips from the two manholes and vents, the same on both halves
  for s,b in((q,420.),(-3336.,120.)):c=mix(c,.26*ga(np.abs(x)-abs(s),b)*step(run+.4,0,1.7)*np.exp(-np.maximum(2948-p.z,0)/800.),(92,84,72))
 c=mix(c,.5*low*low*step(G[1]+.6*G[2]+1.2*low,.2,2.2),(80,75,66))
 z=(g(8,16.),g(9,7.));e=-.85+.6*np.exp(-np.maximum(d-10,0)/30.)*bar+.45*low;c,r,m,k_=rust(c,r,m,G,z,e);r=r+.05*step(np.abs(run),.4,1.8)-.05*step(G[2],.5,1.8)
 e_=np.exp(-(np.maximum(p.z,0)/70.)**2);p.ao=np.maximum(p.ao,.45)*(1-e_)+.6*e_;p.crease=p.crease*(1-e_);f=sat(.45+.22*G[2]+.15*G[3]);q=soil(p);q.grime=.75*sat(.7*p.crease+1.15*sat(.86-p.ao)*(.5+.7*f)+.1*f+.22*step(p.z,240,60)*(.4+f));q.dust=.22*sat(p.N[...,2])*(.12+.4*f) # the kit's own dirt does not repeat after half a turn
 return dirt(p,q,c,sat(np.clip(r,.25,.95)),sat(m),.5+.02*G[2],folds(p,H-.5*k_),grime=(56,54,48),dust=(136,134,126))
def lid(p,w):
 g=lambda s,mm,up=1.:grain(p,s,mm,up);G,c,r,m,H=white(p,w,g)
 if not w:return c,r,m,.5+.02*G[2],folds(p,H)
 q=np.minimum(np.hypot(p.x+2148,p.y),np.hypot(p.x-2628,p.y));wall=np.sqrt(np.maximum(0,1-p.N[...,2]**2));run=.75*g(5,60.,10.)+.55*g(6,22.,10.);c=mix(c,.22*wall*step(run+.4*G[1],0,1.8),(110,106,97));c=mix(c,.18*(1-wall)*step(G[1]+.6*G[2],-.2,1.5),(112,107,96))
 j=ga(p.z-3070,2.6)*(q>395);c=mix(c,.85*j,(40,37,33));foot=np.exp(-np.maximum(p.z-2950,0)/22.);bo=ga(q-373,26)*(p.z>3100);H=H-2.5*j
 c,r,m,k=rust(c,r,m,G,(g(8,11.),g(9,5.)),-1.0+1.1*foot+.55*ga(p.z-3066,14)*(q>395)+.9*bo+.5*sat(p.crest));return end(p,c,r,m,.5+.02*G[2],folds(p,H-.4*k),.3)
bolt=screw
_r=rusty
def rusty(p,w):
 "Pipes; a dark joint line runs round the middle of each flange pair, a weld bead at the foot of the vents."
 f=np.where(p.x<0,5139,5612);d=np.abs(np.abs(p.x)-(f-31));ax=np.hypot(p.y-14.5,p.z-407);j=step(3.2-d,-.8,.8)*(np.abs(ax-197)<3);c,r,m,h,s=_r(p,w,e=.85);c=mix(c,.85*j,(26,24,22));gr=(p.N[...,2]>.7)|(np.abs(p.N[...,0])>.7);return c,r+.1*j,m*(1-j),h-.05*j,s
if __name__=='__main__':run(globals())
