"""Sculpt the molded plugs as solids, in real millimetres. Frame of leads.py: cord end at the origin, the plug points along -y.
 dome   black NEMA 5-15 plug. Face, blades and dome: Volex US15S3 drawing. Shoulder, ribs and slotted relief: photo ward-cord1
 taper  off-white NEMA 5-15 plug. Volex MP204 drawing: 20 x 23 body, two oval ribbed grips, slotted relief with an end collar
 c13b, c13w  IEC C13 ends for the PC and the monitor: photo plug-us-c13
 vga    molded DE-15 plug: lock screws 24.99 mm apart, knurled thumb knobs beside the waist
python -X utf8 plugs.py  writes art/plugs_high.npz"""
import json,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent;FINE=1. # 0 leaves out ribs, lettering and mold lines: the game mesh is made from that plainer shape
F=lambda a:np.asarray(a,'f')
def ss(a,b,t):t=np.clip((t-a)/(b-a),0,1);return t*t*(3-2*t)
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def rect(x,z,w,h,r):
 """Rounded rectangle, half sizes w and h."""
 r=np.minimum(r,np.minimum(w,h)-.01);qx,qz=np.abs(x)-w+r,np.abs(z)-h+r;return np.hypot(np.maximum(qx,0),np.maximum(qz,0))+np.minimum(np.maximum(qx,qz),0)-r
def slab(t,a,b):return np.maximum(a-t,t-b)
def ribs(t,a,b,pitch):
 """Rounded ribs between a and b: 0 in the valleys, 1 on the crests."""
 w=np.clip(.5-.5*np.cos(2*np.pi*(t-a)/pitch),0,1)**.7;return FINE*w*((t>a)&(t<b))
def word(s,x,t,cx,ct,h,up=1):
 """Raised lettering: 1 inside the strokes, soft at the sides. x runs with the text, t is its height."""
 f=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',120);b=f.getbbox(s);im=Image.new('L',(b[2]-b[0]+40,b[3]-b[1]+40));ImageDraw.Draw(im).text((20-b[0],20-b[1]),s,255,font=f)
 a=np.asarray(im,'f')/255;k=(b[3]-b[1])/h;u=(x-cx)*k+a.shape[1]/2;v=a.shape[0]/2-up*(t-ct)*k
 from scipy.ndimage import gaussian_filter,map_coordinates
 u,v=np.broadcast_arrays(F(u),F(v));out=np.zeros(u.shape,'f');m=(u>0)&(u<a.shape[1])&(v>0)&(v<a.shape[0]);out[m]=map_coordinates(gaussian_filter(a,k*.09),[v[m],u[m]],order=1);return FINE*out
def relief(x,z,t,a,b,r0,r1,rows,core=3.75,bridge=1.5,w=1.05,close=None):
 """Molded strain relief: a tapering sleeve cut by slots, each row turned a quarter so it bends every way."""
 k=np.clip((t-a)/(b-a),0,1);R=r0+(r1-r0)*k;rr=np.hypot(x,z);d=smax(rr-R,slab(t,a,b),.9)
 for i,c in enumerate(rows):
  gap=np.maximum(np.maximum(np.abs(t-c)-w,core-rr),bridge-np.abs(x if i%2 else z));d=smax(d,-gap,.35)
 return d
def dome(x,y,z):
 t=y+42.;w=10.75-2.5*ss(13,20,t)+1.1*ss(20.5,24,t);top=10.8-2.6*ss(12,20,t)+.7*ss(21,25,t);low=-3.-3.4*ss(9,21,t)
 b=smax(rect(x,z-(top+low)/2,w,(top-low)/2,2.1),slab(t,0,26.8),1.1)
 e=np.sqrt(np.clip(1-((t-12.5)/9.5)**2,0,1));hi=np.where(t<12.5,13.1,5.2+7.9*e)
 c=smax(rect(x,z+hi/2,5.5,hi/2,4.9),slab(t,0,22),.9)
 d=smin(b,c,1.9)
 d-=.55*ribs(t,21.9,26.1,1.05)*ss(0,.6,5.7-np.abs(x))*(z<low+1.2)
 face=(z>top-1.5);d-=.32*face*word('ULTOR',x,t,0,8.2,2.9)+.26*face*word('15A 125V~',x,t,0,4.2,1.7)
 d-=.1*FINE*np.exp(-((z-3.9)/.13)**2)*(np.abs(x)>7)*(t<26)
 return smin(d,relief(x,z,t,25.5,45,6.1,5.,(30,34,38)),.8)
def taper(x,y,z):
 t=y+42.;n=F([.8686,-.4955]) # slanted side: runs from (10,-.6) and touches the round nose over the earth pin
 k=n[0]*10+n[1]*-.6;s=np.abs(x)*n[0]+z*n[1]-k
 q=smax(np.abs(x)-10.,np.hypot(x,z+7.4)-17.9,1.);q=smax(q,s,1.2);q=smax(q,-12.5-z,5.)
 inset=4.6*ss(18.5,27,t);b=smax(q+inset,slab(t,0,27.5),1.2)
 # oval ribbed grips sunk in both slanted sides, 13.6 x 5.2 mm
 v=np.abs(x)*-n[1]+z*n[0]+(-n[1]*-7.1+n[0]*5.6)*1.;v=(np.abs(x)-7.1)*-n[1]*1.+(z+5.6)*n[0];oval=np.hypot(np.maximum(np.abs(t-11.)-4.2,0),v)-2.6
 m=ss(.25,-.25,oval)*(np.abs(s)<3);b+=.95*m*(1-.8*ribs(t,4.6,17.4,1.42))*(1 if FINE else .7)
 face=(z>6.5);b-=.32*face*word('ULTOR',x,t,0,13.5,3.1)+.26*face*word('15A 125V~',x,t,0,8.8,1.8)
 b-=.1*FINE*np.exp(-((z-3.)/.13)**2)*(np.abs(x)>7)*(t<24)
 d=smin(b,relief(x,z,t,25,45,6.3,4.6,(29.6,33.2),core=3.9),.9)
 return smin(d,np.hypot(np.maximum(np.hypot(x,z)-6.4,0),t-38.2)-1.05,.5)
def house(x,z,w,h,cx,cz):
 """IEC outline: square on one side, two cut corners on the other (-z)."""
 n=np.hypot(cx,cz);return np.maximum(np.maximum(np.abs(x)-w,np.abs(z)-h),((np.abs(x)-w)*cz+(-z-h)*cx)/n+cx*cz/n)
def c13(L,body,deep,rows):
 def f(x,y,z):
  t=y+L;g=ss(5.5,body-1,t);w=13.4-5.3*g;h=9.8-2.5*g
  b=smax(house(x,z,w,h,5.3-2.8*g,5.2-2.7*g),slab(t,0,body+1),1.1)
  b=smin(b,smax(rect(x,z,9.7,7.9,2.6),slab(t,body-.9,body+2.5),1.3),1.3) # shoulder bar the fingers pull on
  nose=smax(house(x,z,11.6,8.1,4.6,4.5),slab(t,-deep,1.5),.5)
  for cx,cz in((-7,2.),(7,2.),(0,-2.)):nose=np.maximum(nose,-np.maximum(np.maximum(np.abs(x-cx)-1.5,np.abs(z-cz)-3.3),t+deep-9))
  lines=ribs(t,8.6,body-3.2,1.46)*ss(-.3,.4,.62*w-np.abs(x));b-=.5*lines*(np.abs(z)>h-2.2)
  b-=.3*(z>h-1.6)*word('ULTOR',x,t,0,4.4,2.6)+.26*(z<-h+1.6)*word('10A 125V~',-x,t,0,4.4,1.8)
  b-=.1*FINE*np.exp(-(z/.13)**2)*(np.abs(x)>6)*(t<body)
  return np.minimum(smin(b,relief(x,z,t,body+1,L+3,6.2,5.,rows),.8),nose)
 return f
def vga(x,y,z):
 t=y+46.5;g=ss(19,31.5,t);b=smax(rect(x,z,9.1-3.4*g,7.6-2.1*g,2.6),slab(t,5,32.5),1.2)
 b-=.45*ribs(t,12.,24.6,1.8)*ss(-.3,.4,5.6-.1*(t-12)-np.abs(x))*(np.abs(z)>4.2)
 b=smin(b,smax(rect(x,z,16.,7.6,2.4),slab(t,0,8.2),1.),.9);b-=.28*(z>6.2)*word('ULTOR',x,t,0,4.2,2.4)
 b=smin(b,relief(x,z,t,31,49,5.7,4.7,(35,38.8,42.6)),.8)
 X=np.abs(x)-12.495;r=np.hypot(X,z);a=np.arctan2(z,X);knob=smax(r-3.05+(.28*(.5+.5*np.cos(22*a))**2 if FINE else .1),slab(t,10.2,22.6),.8);knob=np.maximum(knob,-np.maximum(np.abs(z)-.5,21.7-t))
 return np.minimum(b,np.minimum(knob,np.maximum(r-1.5,slab(t,7,11))))
SHAPES={'dome':(dome,(-11.8,-42.8,-14),(11.8,4,12)),'taper':(taper,(-11,-42.8,-13.3),(11,4,11.5)),
 'c13b':(c13(57.6,27.5,11.2,(33,37,41,45,49)),(-14.4,-69.5,-10.8),(14.4,4,10.8)),'c13w':(c13(46.6,24.,13.,(29.4,33.4,37.4)),(-14.4,-60.3,-10.8),(14.4,4,10.8)),
 'vga':(vga,(-17,-47.4,-8.6),(17,3.6,8.6))}
def nets(fn,lo,hi,s=.16):
 """Surface of a solid: one point in every cell the surface crosses, then pulled onto it."""
 g=[np.arange(a,b+s,s,'f') for a,b in zip(lo,hi)];A=np.concatenate([fn(*np.meshgrid(g[0][i:i+24],g[1],g[2],indexing='ij')).astype('f') for i in range(0,len(g[0]),24)]);I=A<0
 n=np.array(A.shape)-1;cnt=np.zeros(n,'u1')
 for c in np.ndindex(2,2,2):cnt+=I[c[0]:n[0]+c[0],c[1]:n[1]+c[1],c[2]:n[2]+c[2]]
 cell=np.argwhere((cnt>0)&(cnt<8));idx=np.full(n,-1,'i4');idx[tuple(cell.T)]=np.arange(len(cell));P=np.zeros((len(cell),3),'f');W=np.zeros((len(cell),1),'f')
 for ax in range(3):
  for c in np.ndindex(2,2):
   o=np.insert(np.array(c),ax,0);e=np.zeros(3,int);e[ax]=1;a=A[tuple((cell+o).T)];b=A[tuple((cell+o+e).T)];k=(a<0)!=(b<0);q=cell[k]+o+e*(a[k]/(a[k]-b[k]))[:,None];P[k]+=q;W[k]+=1
 V=P/W*s+F(lo);Q=[]
 for ax in range(3):
  e=np.zeros(3,int);e[ax]=1;u,w=[np.eye(3,dtype=int)[i] for i in((ax+1)%3,(ax+2)%3)];sl=lambda d:tuple(slice(d[i],A.shape[i]-e[i]+d[i]) for i in range(3))
  a,b=I[sl(np.zeros(3,int))],I[sl(e)];p=np.argwhere(a!=b);p=p[(p[:,(ax+1)%3]>0)&(p[:,(ax+2)%3]>0)&(p<n).all(1)];q=np.stack([idx[tuple((p-o).T)] for o in(u*0,u,u+w,w)],1);flip=~a[tuple(p.T)];q[flip]=q[flip][:,::-1];Q.append(q)
 Q=np.concatenate(Q);Q=Q[(Q>=0).all(1)]
 def grad(V):return np.stack([fn(*[(V+np.eye(3,dtype='f')[i]*d*.04)[:,None,None,j] for j in range(3)])[:,0,0] for i in range(3) for d in(1,-1)],1)@F([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]])/.08
 for _ in range(2):G=grad(V);d=fn(*[V[:,None,None,j] for j in range(3)])[:,0,0];V=V-np.clip(d/np.maximum((G*G).sum(1),.2),-.1,.1)[:,None]*G
 return F(V),Q
if __name__=='__main__':
 out={};(D/'art').mkdir(exist_ok=True)
 names=sys.argv[1:] or list(SHAPES)
 if len(names)>1: # one process per plug
  import subprocess
  run=[subprocess.Popen([sys.executable,'-X','utf8',__file__,n]) for n in names];assert not any(p.wait() for p in run)
  for n in names:z=np.load(D/f'art/{n}.npz');out.update({k:z[k] for k in z.files});z.close();(D/f'art/{n}.npz').unlink()
  np.savez(D/'art/plugs_high.npz',**out);sys.exit()
 n=names[0];fn,lo,hi=SHAPES[n]
 for tag,FINE,step in(('',1.,.16),('_plain',0.,.24)):
  V,Q=nets(fn,lo,hi,step);out[n+tag+'_v'],out[n+tag+'_q']=V,Q;print(n+tag,len(V),flush=True)
 np.savez(D/f'art/{n}.npz',**out)
