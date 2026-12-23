"""Rusty cast iron of a street cover: letters, holes and scratches are drawn in the picture's own directions (right = +y, up = -x). See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def flat(seed,u,v,mm):
 "Soft random patches of about mm size on flat places u,v."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u/mm*2+130)%255),np.float32((v/mm*2+130)%255),cv.INTER_LINEAR)
def scan(p,k,i):
 q=p.S('Rust004','Color',k,i);return n(q.mean(2)) if q.ndim==3 else n(q)
bow=lambda cx,cy,rx,ry,a,b:[(cx+rx*np.cos(np.radians(t)),cy+ry*np.sin(np.radians(t))) for t in np.linspace(a,b,25)]
seg=lambda a,b:[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for t in np.linspace(0,1,9)]
def way(*L):return [q for a,b in zip(L,L[1:]) for q in seg(a,b)]
# strokes in a cell 0.6 wide and 1 high, middle at 0.3
ABC=dict(S=[bow(.3,.745,.25,.255,25,270)+bow(.3,.25,.28,.25,90,-150)],T=[way((0,1),(.6,1)),way((.3,1),(.3,0))],I=[way((.3,0),(.3,1))],L=[way((.05,1),(.05,0),(.55,0))],
 W=[way((-.12,1),(.09,0),(.3,.85),(.51,0),(.72,1))],A=[way((-.04,0),(.3,1),(.64,0)),way((.08,.34),(.52,.34))],E=[way((.56,1),(.04,1),(.04,0),(.58,0)),way((.04,.52),(.5,.52))],
 R=[way((.04,0),(.04,1),(.3,1))+bow(.3,.735,.27,.265,90,-90)+way((.3,.47),(.04,.47)),way((.32,.47),(.6,0))])
ABC.update({'1':[way((.1,.76),(.34,1),(.34,0))],'9':[bow(.3,.69,.25,.31,0,360),way((.55,.69),(.55,.42))+bow(.3,.36,.25,.36,0,-145)],'4':[way((.42,0),(.42,1),(-.02,.3),(.62,.3))],'0':[bow(.3,.5,.25,.5,0,360)]})
Q=3;W0=980 # pixels per mm, picture width in mm
def cast():
 "Cover picture of the raised letters."
 im=Image.new('L',(W0*Q,W0*Q),0);d=ImageDraw.Draw(im);w=11.
 def put(ch,ang,r0,size,down):
  for s in ABC[ch]:
   L=[]
   for x,y in s:
    u=(x-.3)*76.;v=(y-.5)*(size-w)
    if down:a=np.radians(ang)+u/r0;R=r0-v;L.append((W0/2+R*np.sin(a),W0/2+R*np.cos(a)))
    else:a=np.radians(ang)+u/r0;R=r0+v;L.append((W0/2+R*np.sin(a),W0/2-R*np.cos(a)))
   L=[(a*Q,b*Q) for a,b in L];d.line(L,fill=255,width=int(w*Q),joint='curve');k=w*Q/2
   for x,y in(L[0],L[-1]):d.ellipse((x-k,y-k,x+k,y+k),fill=255)
 for c,a in zip('STILWATER',(-70.6,-52.5,-38.5,-24.5,-5,16.5,35.5,54,72)):put(c,a,317,70,False)
 for c,a in zip('1940',(-19.5,-6.3,7.3,21)):put(c,a,317,66,True)
 return np.asarray(im).astype('f')/255
def iron(p,w):
 X,Y=p.y,-p.x;R=np.hypot(X,Y);top=p.N[...,2]>.2;G0=flat(3,X,Y,230);G1=flat(5,X,Y,80);G2=flat(6,X,Y,30);G3=flat(7,X,Y,12);G4=flat(8,X,Y,5);R0=scan(p,2.,3);R1=scan(p,4.,4)
 im=cast();u,v=np.float32((X+W0/2)*Q),np.float32((W0/2-Y)*Q);k=max(.6,Q/max(p.s,1e-3)*.35);wd=cv.remap(cv.GaussianBlur(im,(0,0),k),u,v,cv.INTER_LINEAR)*top;rel=cv.remap(cv.GaussianBlur(im,(0,0),1.6*Q),u,v,cv.INTER_LINEAR)*top;halo=cv.remap(cv.GaussianBlur(im,(0,0),5*Q),u,v,cv.INTER_LINEAR)*top
 if 'dot' in p.key:wd=rel=halo=np.zeros(p.shape,'f')
 field=(R<250)*1.;hi=field*step(p.z,8.6,10.2);lo=field*step(-p.z,-8.4,-5.6);gap=step(-np.abs(R-376),-4.6,-2.2)*top
 hole=np.zeros(p.shape,'f')
 for s in(-1,1):hole=np.maximum(hole,step(-np.hypot((X-s*225)/1.55,Y),-10.,-9.)*top)
 c=full(p,(76,67,61))*(1+.14*R0+.07*R1)[...,None];r=.74+.05*R0;m=np.full(p.shape,.15,'f');h=.45+.05*R0+.03*R1+.02*G4;s=p.slope('Rust004',2.4,22.,3)
 h=h+.5*rel-.35*hole+.05*ga(R-474,2.5)-.05*ga(R-468,2.5)
 c=mix(c,.62*hi,(126,116,102));c=mix(c,.35*wd,(92,82,74))
 if not w:return c*(1-.85*np.maximum(hole,.5*gap))[...,None],r,m,h,s
 p.ao=np.maximum(p.ao,.45);q=soil(p)
 c=mix(c,.50*step(.6*G0+.6*G1+.3*G2,.1,1.7),(102,70,50));c=mix(c,.58*step(-.6*G0+.6*G2+.4*R0,-.1,1.6),(84,89,95));c=mix(c,.45*step(-.6*G1+.5*G3,.3,1.8),(48,38,33));c=mix(c,.40*step(G3+.6*G2+.5*R1,1.3,2.6),(138,96,62)) # brown rust, blue grey bare spots, dark skin
 # blocks: rubbed grey on top, rust left in patches, a dark oily place off the middle
 k=hi*step(.6*G2+.5*G3+.4*R0+1.3,.2,1.5);c=mix(c,.58*k,(150,142,128));r=r-.33*k;m=m+.40*k;s=s*(1-.35*k)[...,None];k=hi*step(.8*flat(9,X,Y,70)+.4*G3,.5,1.7);c=mix(c,.6*k,(132,88,58));m=m-.2*k;k=field*ga(np.hypot(X+105,Y-20)+12*G2,58);c=mix(c,.55*k,(44,34,30))
 k=lo*step(.4*G2+.5*G3+.6,-.4,1.2);c=mix(c,.62*k,(58,42,32));k=lo*step(G1+.6*G3,.5,1.6);c=mix(c,.55*k,(112,100,84));r=r+.12*k
 # tyres rub the letters, the rims and a band over the ring
 rub=np.maximum.reduce([.6*ga(R-367,6)*top,.6*ga(R-262,5)*top,.45*ga(R-481,5)*top,.45*ga(Y+60+.12*X,120)*(R>384)*top]);k=rub*step(G2+.5*G3+.4*R0+.7,-.3,1.4);c=mix(c,.42*k,(122,113,104));r=r-.36*k;m=m+.40*k
 k=sat(halo*1.6)*(1-wd);c=mix(c,.34*k,(112,96,78));c=mix(c,.86*wd,(40,36,35));r=r-.20*wd;m=m+.25*wd;k=ga(rel-.5,.22)*top;c=mix(c,.45*k,(34,28,25)) # dirt gathers round the letters
 k=gap*step(.5*G2+.4*G3+1.,-.2,1.);c=mix(c,.75*k,(104,88,68));r=r+.12*k;c=mix(c,gap*.6*step(-G1,.3,1.4),(40,32,27))
 for x0,y0,x1,y1,wt in((-465,122,-350,178,1.),(-448,85,-420,98,.8),(-420,-228,-335,-236,.8),(285,-250,365,-253,.9),(185,-395,250,-300,.7)): # the scratches of the old picture
  dx,dy=x1-x0,y1-y0;l=np.hypot(dx,dy);t=((X-x0)*dx+(Y-y0)*dy)/l;d=((X-x0)*dy-(Y-y0)*dx)/l;k=wt*ga(d+1.5*np.sin(t/19),1.3)*step(np.minimum(t,l-t),0,14)*top;c=mix(c,.75*k,(168,160,148));r=r-.15*k;m=m+.4*k;h=h-.06*k
 c=mix(c,.95*hole,(12,10,9));r=r+.1*hole;m=m*(1-hole);k=ga(np.minimum(np.hypot((X-225)/1.55,Y),np.hypot((X+225)/1.55,Y))-11.5,1.8)*top;c=mix(c,.4*k,(126,116,106));m=m+.2*k
 k=p.crest*step(G2+.5*G3,-.5,1.3);c=mix(c,.38*k,(140,130,118));m=m+.25*k;k=step(R,462,487)*step(G1+.5*G2+.5,-.2,1.4);c=mix(c,.4*k,(98,90,80)) # road dust on the outer edge
 return dirt(p,q,c,sat(r),sat(m),h,s,grime=(42,33,28),dust=(108,98,86))
if __name__=='__main__':run(globals())
