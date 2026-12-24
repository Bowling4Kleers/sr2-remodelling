"""Old bar iron, brown rust all over with gray-brown skin where the rust is thin and dark damp patches: tones of the old model's texture. Fine pitted rust as in the photos (g18-tg-bolt, g18-tg-stonehinge), no broad lumps. Laid out by real position, so it runs on from face to face. See guide/paint.md."""
from painter import *
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,a,b=None):
 "Size a across and b along the bar: uprights and posts run in z, level bars in x."
 b=b or a;k=p.key.split('/')[0];o=np.zeros(p.shape,'f');lie=k.startswith(('level','lockbar','floorbar','archbar'));sx,sy,sz=(b,a,a) if lie else (a,a,b)
 for ax,(u,v) in enumerate(((p.y/sy,p.z/sz),(p.x/sx,p.z/sz),(p.x/sx,p.y/sy))):o+=np.abs(p.N[...,ax])*soft(seed+1000*ax,u,v)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def rust(p,w,G,F,f,e):
 "e: how thick the rust is. Thin: gray-brown skin. Thick: warm pitted rust with darker scale."
 c=full(p,(73,66,56))*(1+.06*G[2]+.05*G[3]+.03*F)[...,None];r=.74+.03*G[2]+.02*G[3];H=.012*F+.016*f
 a=e-.05+.75*G[1]+.55*G[2]+.45*G[3]+.25*G[4]+.12*F;k=step(a,-.75,.5);warm=full(p,(72,55,40))*(1+.11*G[3]+.11*G[4]+.09*F)[...,None];c=c*(1-k)[...,None]+warm*k[...,None];r=r*(1-k)+.86*k # rust with crisp edges
 pit=step(F+.25*G[4]+.3*f,.6,1.7)*(.35+.65*k);c=c*(1-.26*pit)[...,None];H=H+k*(.066*F+.066*f+.012*G[4])-.11*pit
 o=k*step(.8*G[3]+.6*G[4]+.5*F-.3*G[1],.95,2.3);c=mix(c,.42*o,(104,69,43));r=r+.04*o # fresh orange
 d=step(-.7*G[1]+.7*G[0]+.45*G[3]+.25*F,.75,1.9);c=mix(c,.55*d,(48,45,35));r=r-.04*d # damp dark patches
 return c,r,H,k
def iron(p,w):
 k_=p.key.split('/')[0];G=[grain(p,i,a,b) for i,a,b in((3,260,700),(5,60,190),(7,24,62),(9,9,17),(11,3.8,5.))];F=grain(p,91,1.9);f=grain(p,93,1.1)
 e=-.1+.5*sat(.8-p.ao)+.35*np.exp(-p.z/260.)+.75*sat(p.N[...,2]) # wet lies on top: upper faces rust most
 if k_ in('postlow','posthigh'):cut=np.minimum(np.abs(p.z-889),np.abs(p.z-1088))+1e3*(p.x<1100);e=e+.5*np.exp(-cut/60.)
 if k_=='lockbar':cut=np.maximum(1148.-p.x,0);e=e+.5*np.exp(-cut/60.)
 c,r,H,k=rust(p,w,G,F,f,e);m=.06*(1-k);h=.5+.04*k+.015*F
 if not w:return c,sat(r),m,h,folds(p,H)
 q=soil(p);k=p.crest*step(G[1]+.5*G[2],-.2,1.2);c=mix(c,.34*k,(118,106,90));r=r-.05*k # edges rubbed smooth
 if k_ in('postlow','posthigh','lockbar'):k=np.exp(-cut/9.);c=mix(c,.45*k,(52,42,33));H=H+.10*k*G[4] # burnt and torn ends
 k=sat(p.N[...,2])*step(G[2]+.5*G[3]+1.2,-.6,1.6);c=mix(c,.30*k,(88,75,59));r=r+.06*k # coal and rust dust on ledges
 q.dust=.3*q.dust;q.grime=.7*q.grime;return dirt(p,q,c,sat(np.clip(r,.64,.96)),sat(m),h,folds(p,H),grime=(40,34,26),dust=(108,96,80))
def pin(p,w):
 "Rivets share one picture: everything by p.u and p.v."
 G=[np.zeros(p.shape,'f')]+[soft(50+i,(p.u+90)/g,(p.v+90)/g) for i,g in enumerate((26,14,7,3.6))];F=soft(61,(p.u+90)/1.9,(p.v+90)/1.9);f=soft(62,(p.u+90)/1.1,(p.v+90)/1.1);G[1]=.4*G[1]
 c,r,H,k=rust(p,w,G,F,f,.25);z=.5+.04*k+.015*F
 if w:p.ao=np.maximum(p.ao,.5);k_=sat(p.crest);c=mix(c,.25*k_,(116,102,84));c=c*(.72+.28*step(p.ao,.45,.85))[...,None]
 return c,sat(r),0*k,z,folds(p,H)
if __name__=='__main__':run(globals())
