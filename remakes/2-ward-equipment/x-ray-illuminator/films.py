"The four films of the game's X-ray wall, 432 x 350 mm at 4 px/mm. Bone comes from free radiographs; metal, breaks and missing shafts are added as thickness the rays pass through."
import numpy as np,cv2 as cv
W,H=1728,1400;R=np.random.default_rng(7)
Y,X=np.mgrid[0:H,0:W].astype('f')
sat=lambda a:np.clip(a,0,1);G=lambda a,s:cv.GaussianBlur(a.astype('f'),(0,0),s)
step=lambda x,a,b:(lambda t:t*t*(3-2*t))(sat((x-a)/(b-a)))
def noise(s,seed):n=G(np.random.default_rng(seed).standard_normal((H,W)).astype('f'),s);return n/n.std()
_wx,_wy=9*noise(70,901)+3.5*noise(22,902),9*noise(70,903)+3.5*noise(22,904)
def tube(P,r,inner=None,wob=0.):
 "Length of ray through a round bar along the points P with radii r; inner (one or per point) leaves the marrow hollow; wob lets the outline wander like real bone."
 P=np.asarray(P,'f');r=np.broadcast_to(np.asarray(r,'f'),len(P));I=np.broadcast_to(np.asarray(0 if inner is None else inner,'f'),len(P));best=np.full((H,W),1e9,'f');rad=np.zeros((H,W),'f');inn=np.zeros((H,W),'f');xx,yy=X+wob*_wx,Y+wob*_wy
 for a,b,ra,rb,ia,ib in zip(P,P[1:],r,r[1:],I,I[1:]):
  d=b-a;t=np.clip(((xx-a[0])*d[0]+(yy-a[1])*d[1])/(d@d),0,1);e=np.hypot(xx-a[0]-t*d[0],yy-a[1]-t*d[1]);q=ra+(rb-ra)*t;k=e-q<best-rad;best=np.where(k,e,best);rad=np.where(k,q,rad);inn=np.where(k,ia+(ib-ia)*t,inn)
 c=2*np.sqrt(np.maximum(rad**2-best**2,0))
 if inner is not None:c=c-2*np.sqrt(np.maximum((rad*inn*(1+wob*.035*noise(18,905)))**2-(best+wob*2.5*noise(9,906))**2,0))*.80
 return np.maximum(c,0)
def grow(x,at,v):return np.interp(np.linspace(0,1,x),at,v)
def lines(g,L,k,ox,oy,wide=5):
 m=np.zeros_like(g)
 for x0,y0,x1,y1 in L:cv.line(m,(int(x0/k-ox),int(y0/k-oy)),(int(x1/k-ox),int(y1/k-oy)),255,wide)
 return m
def curve(P,n=16):
 P=np.asarray(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
 for i in range(1,len(P)):
  a,b,c,d=Q[i-1:i+3]
  for t in np.linspace(0,1,n,endpoint=False):o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
 return np.array(o+[P[-1]])
def screw(a,b,r=8.,head=15.):
 "Bone screw: head, threaded shaft, point."
 a,b=np.asarray(a,'f'),np.asarray(b,'f');d=(b-a)/np.linalg.norm(b-a);L=np.linalg.norm(b-a);t=(X-a[0])*d[0]+(Y-a[1])*d[1];e=np.abs(-(X-a[0])*d[1]+(Y-a[1])*d[0]);q=r*(.80+.20*np.sign(np.sin(t*2*np.pi/7.+e*.25)))*np.clip((L-t)/22,.15,1)
 s=np.where((t>0)&(t<L),2*np.sqrt(np.maximum(q*q-e*e,0)),0);return s+2*np.sqrt(np.maximum(1-((t+3)/9)**2-(e/head)**2,0))*head
def metal(img,t,k=.10):m=G(1-np.exp(-k*t),.8);return img*(1-m)+m*(.93+.03*noise(2,99))
def unline(g,big=9,th=16,keep=26):
 "Takes the thin printed label lines out of a scanned plate."
 b=cv.morphologyEx(g,cv.MORPH_BLACKHAT,np.ones((big,big),'uint8'));m=(b>th).astype('uint8');n,l,s,_=cv.connectedComponentsWithStats(m,connectivity=8);o=np.zeros_like(m)
 for i in range(1,n):
  w,h,a=s[i,2],s[i,3],s[i,4]
  if max(w,h)>keep and a<max(w,h)*4.4:o[l==i]=1
 return o
def place(src,M):return cv.warpAffine(src,np.asarray(M,'f'),(W,H),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_CONSTANT,borderValue=0)
def fit(a,b,c,d):
 "Move, turn and scale so point a goes to c and b to d."
 a,b,c,d=[complex(*q) for q in(a,b,c,d)];s=(d-c)/(b-a);t=c-s*a;return [[s.real,-s.imag,t.real],[s.imag,s.real,t.imag]]
def bony(img,seed,amount=.05):
 "Fine lattice of real bone where the plate was too small to hold it."
 n=.6*noise(2.2,seed)+.4*noise(5,seed+1);return img*(1+amount*n)
def film(img,seed,haze=.035):
 img=np.maximum(img,0);img=haze+img*(1-haze);img=img*(1+.05*noise(60,seed))+.012*noise(.9,seed+3)+.006*noise(2.2,seed+4)
 return sat(img)
# ---- 1 pelvis with a forgotten instrument
def pelvis():
 g=cv.imread('films/pelvis_cunningham.jpg',0)[49:466,149:683];h,w=g.shape
 L=((102,47,246,47),(300,63,472,64),(241,66,180,125),(180,125,244,150),(100,125,181,125),(368,98,472,98),(303,126,472,127),(100,223,165,203),(100,236,128,231),(102,304,212,202),(164,302,168,322),(197,322,222,238),(220,322,225,283),(266,322,272,272),(289,322,289,260));m=np.maximum(lines(g,L,.691,149,49),unline(g)*255);m=cv.dilate(m,np.ones((3,3),'uint8'));g=cv.inpaint(g,m,5,cv.INPAINT_TELEA);z=G(cv.dilate(m,np.ones((9,9),'uint8'))/255,3)*1.;q=(cv.GaussianBlur(g.astype('f'),(0,0),7)+R.normal(0,3,g.shape));g=np.uint8(np.clip(g*(1-z)+q*z,0,255))
 yy,xx=np.mgrid[0:h,0:w].astype('f');a=1-g.astype('f')/255;inside=np.hypot((xx-w/2)/(w*.505),(yy-h*.52)/(h*.665));edge=step(yy,0,3)*step(h-yy,3,70)*step(xx,2,50)*step(w-xx,2,50)
 low=G(a,42);a=(a-low*.72);lo,hi=np.percentile(a[inside<.9],(7,99.5));a=sat((a-lo)/(hi-lo))**1.25*(1-step(inside,.72,.94))*edge
 s=2.72;ox,oy=W/2-w*s/2-10,-40.;p=cv.bilateralFilter(place(a.astype('f'),[[s,0,ox],[0,s,oy]]),7,.08,5)
 b=np.zeros((H,W),'f');t=np.zeros((H,W),'f')
 for sx in(-1,1): # the plate ends at the hip: neck, trochanters and shaft go on below, wing of the ilium above
  c=lambda x,y:(W/2-8+sx*x,y)
  q=curve([c(588,648),c(600,760),c(604,940),c(592,1160),c(570,1440)]);u=.0050*tube(q,grow(len(q),(0,.14,.34,.7,1),(78,72,55,51,56)),grow(len(q),(0,.18,.4,1),(.94,.86,.58,.52)),.4)
  q=curve([c(400,556),c(480,592),c(560,640),c(596,700)]);v=.0040*tube(q,grow(len(q),(0,.4,1),(84,60,76)),.93,.5);z=.0036*tube([c(590,600),c(640,640),c(640,690)],[46,56,40],.9,1.);l=.0036*tube([c(545,760),c(560,800)],[34,26],.8,1.)
  u=np.log1p(np.exp(9*u)+np.exp(9*v)+np.exp(9*z)+np.exp(9*l)-4)/9;b=np.maximum(b,u)
  q=curve([c(330,60),c(470,30),c(590,60),c(640,170),c(560,330),c(470,470)]);t=np.maximum(t,.0030*tube(q,grow(len(q),(0,.4,1),(90,70,90)),.95,1.))
 b=1-np.exp(-1.5*b);t=1-np.exp(-1.2*t);e=1-step(np.hypot((X-W/2+10)/(w*s*.505),(Y-oy-h*s*.52)/(h*s*.665)),.50,.92)
 flesh=.10*np.exp(-((np.abs(X-W/2)-600)/250)**2)*step(Y,520,950)+.07*np.exp(-((X-W/2)/640)**4)*(1-step(Y,900,1300))
 img=p*.90+bony(G(b,1.6),11,.14)*(1-.93*e)*.74+G(t,6)*(1-e)*.55*(1+.12*noise(5,15))+flesh;img=bony(img,31,.04)
 # surgical instrument left in the basin: thin point, joint, ring at the lower end
 k=lambda x,y:np.array((x/700*W,y/690*H));A,J,B=k(388,262),k(346,382),k(327,462);t=tube([A,A+.6*(J-A),J],[3,7,10])+tube([J+(J-A)*-.07,J+(J-A)*.08],[15,15])+tube([J,B],[8.5,7]);d=np.hypot(X-B[0]+5,Y-B[1]-32);t=t+2*np.sqrt(np.maximum(64-(d-31)**2,0))
 return metal(img,t)
# ---- 2 broken wrist with a pin
def wrist():
 g=cv.imread('films/wrist_cunningham.jpg',0)[70:564,68:424]
 L=((60,111,168,111),(60,201,158,230),(60,232,148,253),(60,278,220,280),(60,312,172,307),(60,351,160,322),(60,379,192,365),(60,436,119,437),(60,515,99,516),(293,91,412,90),(298,262,412,260),(308,307,412,308),(290,331,412,336),(316,354,412,357),(275,379,412,409),(230,363,412,449),(387,473,412,473),(355,519,412,536),(343,533,412,535));m=np.maximum(lines(g,L,.9623,68,70),unline(g,9,14,20)*255);m=cv.dilate(m,np.ones((3,3),'uint8'));g=cv.inpaint(g,m,5,cv.INPAINT_TELEA);z=G(cv.dilate(m,np.ones((9,9),'uint8'))/255,3)*1.;q=(cv.GaussianBlur(g.astype('f'),(0,0),7)+R.normal(0,3,g.shape));g=np.uint8(np.clip(g*(1-z)+q*z,0,255));h,w=g.shape
 a=1-g.astype('f')/255;yy,xx=np.mgrid[0:h,0:w].astype('f');bg=np.percentile(a,14);hi=np.percentile(a,99.6);a=sat((a-bg)/(hi-bg))**1.3;f=step(xx,0,40)*step(w-xx,0,40)*step(h-yy,0,40);a=(a*f).astype('f')
 A,B=(180,20),(180,300);c,d=(1500,40),(800,640);u=np.array([d[0]-c[0],d[1]-c[1]],'f');u/=np.linalg.norm(u);n=np.array([-u[1],u[0]])
 far=cv.bilateralFilter(place(a,fit(A,B,c,d)),7,.08,5);o=u*62+n*58;turn=.13;c2=np.array(c)+o;z=complex(d[0]-c[0],d[1]-c[1])*np.exp(1j*turn);mid=np.array(c)+u*640;c2=mid+o-np.array([z.real,z.imag])/abs(z)*640;d2=c2+np.array([z.real,z.imag])
 near=cv.bilateralFilter(place(a,fit(A,B,tuple(c2),tuple(d2))),7,.08,5);s=(X-c[0])*u[0]+(Y-c[1])*u[1];v=(X-c[0])*n[0]+(Y-c[1])*n[1];jag=20*noise(26,5)+7*noise(8,6)+30*np.sin(v/58)
 k1=1-step(s+jag,585,592);k2=step(s+jag*.9,648,656);bones=np.maximum(far*k1,near*k2)
 for i in range(11):
  q=np.array(c)+u*R.uniform(600,662)+n*R.uniform(-190,190);an=R.uniform(0,np.pi);l=R.uniform(10,30);e=np.array([np.cos(an),np.sin(an)])*l;bones=np.maximum(bones,sat(.018*tube([q-e,q+e*.7],[R.uniform(5,11),2.],.5,.6)))
 flesh=.27*G(step(np.maximum(far,near),.10,.25),40);img=np.maximum(bones*.92,0)+flesh*(1-.6*bones);img=bony(img,41,.045)
 P=lambda x,y:np.array((x/700*W,y/690*H));t=tube([P(368,172),P(352,220),P(222,486)],[10,10.5,10.5])+tube([P(222,486),P(214,500)],[10,2]);return metal(img,t,.07)
# ---- 3 plated bone, second bone with two screws, joint head below
def plated():
 V=lambda x,y:np.array((x/383*W,(y-384)/383*H))
 shaft=curve([V(98,612),V(150,610),V(215,596),V(285,570),V(350,532),V(410,500)]);n=len(shaft);b=.0050*tube(shaft,grow(n,(0,.10,.28,.7,1),(150,138,92,84,112)),grow(n,(0,.2,.42,.8,1),(.95,.92,.66,.60,.80)),.6)
 up=curve([V(-30,410),V(20,470),V(70,540),V(104,590)]);m=len(up);u2=.0050*tube(up,grow(m,(0,.5,.8,1),(118,112,140,150)),grow(m,(0,.45,.8,1),(.62,.66,.90,.95)),.6)
 head=.0026*tube([V(178,776),V(206,770)],[225,215],.955,.4);neck=.0026*tube([V(140,800),V(50,760)],[170,150],.93,.4)
 l=(X-V(228,0)[0])+.42*(Y-V(0,590)[1])+15*noise(13,71)+7*noise(5,72);b=b*(1-.62*np.exp(-(l/8)**2)*step(Y,V(0,540)[1],V(0,560)[1]))
 cal=np.exp(-((X-V(232,0)[0])/85)**2-((Y-V(0,612)[1])/60)**2)*.34*(1+.35*noise(12,73));b=1-np.exp(-1.45*(b+u2*.85+head+neck+cal));b=G(b,2.);b=b*(1+.07*noise(120,76))*(1+.10*noise(3,77)*(b>.05))*(1+.05*noise(9,78))
 flesh=.15*G(((Y-V(0,560)[1])+.36*(X-V(200,0)[0])>0).astype('f'),46)*(1+.22*noise(110,74))+.12*np.exp(-((X-V(50,0)[0])/260)**2-((Y-V(0,700)[1])/240)**2);img=b*.86+flesh*(1-.5*b)
 q=curve([V(104,588),V(150,586),V(215,573),V(285,548),V(345,517)]);img=metal(img,tube(q,[9.5]*len(q)),.09);q2=np.array(q)+[0,-62];img=metal(img,tube(q2,[3.6]*len(q2)),.14)
 for (x0,y0,x1,y1) in((121,548,120,606),(149,528,149,614),(176,558,167,606),(210,536,196,612),(243,550,238,598),(259,552,251,592),(281,539,271,594),(310,534,313,582),(342,515,340,556)):img=metal(img,screw(V(x0,y0),V(x1,y1),8.6,16),.10)
 for (x0,y0,x1,y1) in((58,480,6,518),(94,524,22,562)):img=metal(img,screw(V(x0,y0),V(x1,y1),9.5,18),.10)
 return img
# ---- 4 bent joint, two lower bones with a pin
def leg():
 g=cv.imread('films/leg_pxhere.jpg',0).astype('f')/255;g=cv.GaussianBlur(g,(1,9),0,sigmaY=1.6);img=place(g,fit((290,470),(640,690),(430,690),(1190,1230)));img=cv.bilateralFilter(cv.GaussianBlur(img,(0,0),1.5),9,.05,5)
 low=G(img,95);img=np.maximum(img-.80*low*step(low,.12,.5),0);img=sat((img-.02)/np.percentile(img,99.3))**1.15
 P=lambda x,y:np.array(((x-387)/379*W,(y-387)/379*H));img=bony(img,81,.045);img=img*(1-step(X,1640,1665)*step(Y,540,570)*(1-step(Y,740,770))*.93);q=[np.array(z,'f') for z in((930,1010),(1236,1306),(1250,1319))];img=metal(img,tube(q[:2],[9,9])+tube(q[1:],[9,1]),.08)
 for (x0,y0,x1,y1) in((1010,1090,1118,1010),(1130,1200,1246,1116)):img=metal(img,screw((x1,y1),(x0,y0),6.5,12),.09)
 return img
def marker(img,txt,x,y,s=2.4,flip=False):
 "Lead letters on the cassette."
 m=np.zeros((H,W),'uint8');cv.putText(m,txt,(x,y),cv.FONT_HERSHEY_DUPLEX,s,255,int(s*5),cv.LINE_AA);m=G(m,1.1)/255;return img*(1-m)+.95*m
def strip(img,no,x,y):
 "Plain name strip printed by the department; numbers only."
 w,h=300,92;yy=slice(y,y+h);img=img.copy();img[yy,x:x+w]=.80+.02*noise(3,5)[yy,x:x+w];t=np.zeros((h,w),'uint8')
 for i,s in enumerate(('STILWATER CORR.','INFIRMARY '+no,'09 14 05  70 KV')):cv.putText(t,s,(12,26+i*26),cv.FONT_HERSHEY_SIMPLEX,.72,255,2,cv.LINE_AA)
 t=G(t,.7)/255;img[yy,x:x+w]=img[yy,x:x+w]*(1-.9*t)+.05*t;return img
def frame(img):
 "Clear unexposed rim as every film has, with round corners."
 d=np.minimum(np.minimum(X-0,W-1-X),np.minimum(Y,H-1-Y));q=np.hypot(np.maximum(70-X,0)+np.maximum(X-W+71,0),np.maximum(70-Y,0)+np.maximum(Y-H+71,0));e=np.where((np.minimum(X,W-1-X)<70)&(np.minimum(Y,H-1-Y)<70),70-q,d);k=1-step(e,14,19);return img*(1-k)+.86*k
if __name__=='__main__':
 o=[]
 for i,(f,no,mk,sp) in enumerate(((pelvis,'0412','R',(1380,1270)),(wrist,'0377','L',(1380,60)),(plated,'0291','R',(1380,60)),(leg,'0417','L',(60,1270)))):
  a=film(f(),200+i*10);a=marker(a,mk,*{0:(70,1330),1:(80,150),2:(90,150) if 0 else (1010,140),3:(1590,150)}[i]);a=strip(a,no,*sp);a=sat(frame(a));np.save(f'films/film{i}.npy',a.astype('f4'));o.append(a);print(i,a.mean().round(3),np.percentile(a,(5,50,95)).round(2))
 z=np.vstack([np.hstack(o[:2]),np.hstack(o[2:])]);cv.imwrite('proof/films.png',cv.resize(np.uint8(z*255),None,fx=.45,fy=.45,interpolation=cv.INTER_AREA))
