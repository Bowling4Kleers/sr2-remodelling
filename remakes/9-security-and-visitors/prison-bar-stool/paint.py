"""Old brown wooden chair: flat sawn grain, varnish worn through on seat, slats and front stretcher, dark cracks and dirt in the joints. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field at the given coordinates, one unit is one patch."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+130)%255),np.float32((v*2+130)%255),cv.INTER_LINEAR)
def grain(p,seed,mm):
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+130)%255),np.float32((b/mm*2+130)%255),cv.INTER_LINEAR)
 return o
def place(p):
 "Along the grain, two directions across it, and where the end grain shows."
 k=p.key.split('/')[0];ax=0 if k.startswith(('board','strx','aprx')) else 1 if k.startswith(('stry','apry','slat')) else 2
 u,a,b={0:(p.x,p.y,p.z),1:(p.y,p.z,p.x),2:(p.z,p.y,p.x)}[ax];return k,u,a,b,step(np.abs(p.N[...,ax]),.75,.93),zlib_(k)
def zlib_(k):
 import zlib;return zlib.crc32(k.encode())%9000+40
def wood(p,w):
 k,u,a,b,end,sd=place(p);g=np.random.default_rng(sd);a0,b0=float(a.mean()),float(b.mean());off=g.uniform(-60,60),g.uniform(45,130)*g.choice((-1,1));flatf=k.startswith('board')
 A_=a-a0-off[0]*(1.6 if flatf else 1)+12*soft(sd,u/330,u*0+3)+2.5*soft(sd+1,u/110,a/40);B_=b-b0-off[1]*(.45 if flatf else 1)+12*soft(sd+2,u/360,u*0+7)+2.5*soft(sd+3,u/100,b/40)
 q=np.hypot(A_,B_)/4.6+.10*soft(sd+4,u/55,(a+b)/7);knot=np.zeros(p.shape,'f');halo=knot.copy();lo,hi=float(u.min()),float(u.max())
 for i in range(3 if flatf else 1):
  if not flatf and g.random()<.45:continue
  ku=lo+(hi-lo)*g.uniform(.08,.92);ka=a0+g.uniform(-.38,.38)*float(np.ptp(a));r=g.uniform(5,10) if flatf else g.uniform(3,5.5);d=np.hypot((u-ku)/1.35,a-ka)*(1+.1*soft(sd+20+i,u/13,a/13));m=np.exp(-(d/(2.2*r))**2);q=q*(1-m)+m*(d/3.+i);knot=np.maximum(knot,step(d,r*1.05,r*.85));halo=np.maximum(halo,ga(d-r,2.6))
 f=q%1;late=f**2.4*(1-step(f,.92,1.));fib=n(p.S('Wood051','Color',2.6,3,True));s_=np.where(np.abs(p.N[...,2 if flatf else 0])>.6,a,b);fine=soft(sd+5,u/46,s_/1.0)*(1-end);t=.92+.16*g.random()
 c=full(p,(126,93,71))*(t+(.09*fib*(1-end)+.055*fine))[...,None];c=mix(c,.52*late,(88,54,35));c=mix(c,.75*knot,(58,35,24));c=mix(c,.5*halo,(48,29,20));c=mix(c,.25*step(soft(sd+6,u/200,s_/30),-.4,1.6),(122,78,54))
 r=.44+.03*fib-.03*late;m=np.zeros(p.shape,'f');h=.6+.045*late+.02*fib+.02*fine+.02*knot;s=p.slope('Wood051',2.6,16.,3,True)*(1-.8*end)[...,None];c=mix(c,.45*end,(84,54,36));r=r+.2*end
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);G=soil(p);G0,G1,G2,G3=[grain(p,j,mm) for j,mm in((3,240),(5,80),(6,26),(7,9))];L=soft(sd+12,u/150,s_/4.)*(1-end);up=step(p.N[...,2],.6,.95)
 c=mix(c,.35*step(.7*G0+.5*G1+.3*L,-.2,1.6),(92,60,42))
 # varnish gone where people sit, lean and put their feet
 worn=np.full(p.shape,-.55,'f')
 if flatf:
  seat=up*np.exp(-(((p.x+30)/175)**2+(np.abs(p.y)/190)**2)**1.5);worn=worn+1.35*seat+.9*ga(p.x+232,26)+.75*ga(p.x-217,14)
 if k.startswith('slat'):worn=worn+.7*step(p.z-(725 if k[-1]=='0' else 955),8,26)+.5*ga(p.y,110)
 if k=='stryf':worn=worn+1.2*step(p.z,184,197)*(1-.5*ga(np.abs(p.y)-200,40))
 if k.startswith(('leg','post')):worn=worn+.75*step(75-p.z,0,60)+.6*step(p.z,955,995)
 e=worn+.45*G1+.35*G2+.30*G3+.45*L+1.15*p.crest;bare=step(e,.30,.95);c=mix(c,.72*bare,(163,132,107));c=mix(c,.4*bare*step(late,.25,.8),(120,82,58));r=r+.30*bare;h=h-.03*bare*(1-late)
 grey=bare*step(G0+.6*G2,.1,1.6);c=mix(c,.4*grey,(142,126,110))
 # splits along the grain
 cr=step(np.abs(soft(sd+14,u/300,s_/(11 if flatf else 7))),.045,.0)*step(soft(sd+15,u/150,s_/18)+.9*np.exp(-np.minimum(u-lo,hi-u)/55),.85,1.5)*(1-end);c=mix(c,.85*cr,(34,22,16));h=h-.2*cr
 # dents and dark stains
 D=step(.6*G2+.8*G3,1.75,2.2);h=h-.09*D;c=mix(c,.16*D,(62,42,31));S_=step(.8*G1+.6*G2+.3*L,1.35,1.9);c=mix(c,.42*S_,(58,38,28));r=r+.1*S_
 if flatf:
  for x,y,R in((-120,-95,41),(40,130,38)):d=np.hypot(p.x-x,p.y-y)-R;kk=up*ga(d,2.6)*step(G2+.6*G3+.9,-.5,1.);c=mix(c,.42*kk,(66,44,32));r=r+.08*kk # rings of cups
  kk=up*step(np.minimum(np.hypot(p.x-160,0)*0+p.x,232),120,215)*step(G1+.5*G2+.4,-.6,1.4);c=mix(c,.38*kk,(70,48,36))
  gap=np.min([np.abs(p.y-y) for y in(-79.3,86.7)],0);kk=np.exp(-gap/2.2)*up;c=mix(c,.7*kk,(34,24,18));r=r+.15*kk
 scr=step(G.scr,.42,.9);c=mix(c,.4*scr,(176,140,110));h=h-.03*scr;r=r+.08*scr
 # pegs: two through every apron joint, one at each end of the upper slat
 if k.startswith('leg') or k=='post0' or k=='post1':
  zc=(414.,438.) if k.startswith('leg') else (955.,);xc=-198. if k.startswith('legf') else 182. if k.startswith('leg') else 192.;peg=np.zeros(p.shape,'f')
  for z in zc:
   for A2,ax in((p.y-np.sign(a0)*215,0),(p.x-xc,1)):peg=np.maximum(peg,step(-(np.maximum(np.abs(A2),np.abs(p.z-z))),-4.4,-3.6)*step(np.abs(p.N[...,ax]),.8,.95))
  c=mix(c,.5*peg,(82,52,35));h=h+.05*peg;ed=sat(cv.GaussianBlur(peg,(0,0),max(1.,1.*p.s))*1.8)*(1-peg);c=mix(c,.6*ed,(40,26,18));h=h-.05*ed
 k2=step(48-p.z+14*G2+6*G3,0,44)*k.startswith('leg');c=mix(c,.55*k2,(56,42,33));r=r+.12*k2
 if end.any() and k.startswith('post'):c=mix(c,.4*end*step(np.abs(soft(sd+30,np.arctan2(p.y-np.sign(a0)*215,p.x-193)*1.6,u*0)),.25,0.),(36,24,18))
 return dirt(p,G,c,sat(np.clip(r,.28,.95)),m,h,s,grime=(44,32,25),dust=(146,130,114))
if __name__=='__main__':run(globals())
