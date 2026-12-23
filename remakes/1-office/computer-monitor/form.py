"""Shape of a 1999 Dell M780 17 inch monitor in real millimetres, measured from the library photos crt-m780-07..19 and crt-r5..r11.
Head coordinates: x right, y back from the seam between bezel and back shell, z up from mid height.
The model and the texture painter both read this file, so printed wear lands on the modelled seams."""
from math import sqrt,hypot,asin,sin
S=1.46            # the prop is this much larger than life, like the tower beside it
XH=202.5          # half width at the seam
P=5.7;GW=1.35     # vent pitch and half width of one groove. 18 holed columns each side, 6 plain ones between, as counted
A,B,ZC=162.5,121.,3.5 # half screen opening and its centre height
GROOVES=[(k-20.5)*P for k in range(42)]
def Xb(y):return 139.5-17*(y-116)/221
def Ysep(z):return 116-43*max(0,min(1,(75-z)/218))**1.9
def _h(t):return (1-sqrt(max(0,1-(.9*t)**2)))/.5641
def side(y,z):
 if y<=0:return XH-3.5*(y/58)**2
 q=Ysep(z)
 return XH-(XH-Xb(q))*_h(y/q) if y<q else Xb(y)
def arc(y,z,n=20):
 """Length along the side from the seam, so side textures do not stretch round the bend."""
 if y<=0:return y
 L=0;p=(side(0,z),0)
 for i in range(1,n+1):q=(side(y*i/n,z),y*i/n);L+=hypot(q[0]-p[0],q[1]-p[1]);p=q
 return L
def Zr(y):return 40+136*sqrt(1-min(y/180,.9999)**2)
def roof(x,y):return Zr(y+55.3*(x/139.5)**2*min(1,max(0,y)/116))-14*(x/XH)**2
def boxtop(x,y):return 96-.1267*(y-116)-21*(x/Xb(y))**2
def rear(x,z):return 300+37*(z+115)/162+4*(1-(x/122.5)**2)
def _solve(f,a,b):
 for _ in range(44):
  c=(a+b)/2
  if (f(a)<0)==(f(c)<0):a=c
  else:b=c
 return (a+b)/2
def joint(x):
 """Where the shoulder lands on the box behind it."""
 return 116. if abs(x)>=139.5 else _solve(lambda y:roof(x,y)-boxtop(x,y),112,179)
def begin(x):
 """The cap ends and the grooves start on this bowed line, one arc from corner to corner (photo crt-m780-12)."""
 return min(112*sqrt(max(0,1-(x/206)**2)),.8*edge(x) if abs(x)>139.5 else 112)
def edge(x):
 """Outer shoulder edge: y where the side reaches x."""
 h=(XH-abs(x))/(XH-139.5);return sqrt(max(0,1-(1-.5641*h)**2))/.9*116
def edge_at(z):return _solve(lambda x:roof(x,edge(x))-z,139.5,XH)
def toprear(x):
 y=330.
 for _ in range(30):
  e=abs(x) if abs(x)<=119 else 119+(min(abs(x),139.5)-119)/20.5*(Xb(y)-119) # the edge strip narrows with the box, so its rear corner sits further in
  y=rear(e,boxtop(x,y))
 return y
def column(x):
 """(y,z,length) of the top surface at x: five rows to the groove line, five to the joint, then the rear edge."""
 ax=abs(x)
 # rows sit at even turns of the arc, so its side view stays round where it falls steeply
 b,j=(begin(x),edge(x) if ax>139.5 else joint(x));o=55.3*(x/139.5)**2
 turn=lambda y:asin(min(1,(y+o*min(1,y/116))/180));back=lambda t:(lambda u:u/(1+o/116) if u<116+o else u-o)(180*sin(t))
 tb,tj=turn(b),turn(j);ys=[back(tb*i/4) for i in range(5)]+[back(tb+(tj-tb)*i/5) for i in range(1,6)]
 pts=[(y,roof(x,y)) for y in ys]
 if ax<=139.6:y=toprear(x);pts[9]=(ys[9],boxtop(x,ys[9]));pts.append((y,boxtop(x,y)))
 out=[];L=0
 for i,p in enumerate(pts):
  if i:L+=hypot(p[0]-pts[i-1][0],p[1]-pts[i-1][1])
  out.append((*p,L))
 return out
LEDGE=2.3           # length of the ledge on the texture, from the cap's edge to its foot
def drop(x):
 """How far the ribbed part lies below the smooth cap. Full behind the ribs, running out toward the corners."""
 t=max(0,min(1,(192-abs(x))/70));return 1.9*t*t*(3-2*t)
def sunk(x,i,c):
 """(y,z) of a row behind the ledge."""
 y=c[4][0]+.5 if i=='L' else c[i][0];n=0 if i=='L' else (c[i][2]-c[4][2])/max(1e-6,c[9][2]-c[4][2]);z=roof(x,y)
 a=(roof(x,y-.4)-roof(x,y+.4))/.8;L=hypot(1,a);d=drop(x)*(1-n);return (y-d*a/L,z-d/L)
def front(x,z):return -(58-(9 if z>0 else 18)*(z/162)**2-10*(x/200)**2)
def glass(x,z):return -(40-10.4*(x/A)**2-5.8*((z-ZC)/B)**2)
def rowsY(x):
 """Vent rows on the box top at column x, as y centres."""
 j=joint(x);return [326-k*P for k in range(60) if 326-k*P>j+4.2]
HOLE=1.7           # half length of one vent opening
RT=(9.4,125.)      # groove range on the rear, measured up its slope from the bottom edge
ROWST=[14+k*P for k in range(20)]
LABEL=(-49,49,48.,124.)
SLOPE=hypot(1,37/162)
def rearpos(x,t):z=-115+t/SLOPE;return (x,rear(x,z),z)
SLOT=(5.,66.,92.,107.)   # finger slot in the side: y range, z range
TIP=(51.,8.)            # where its fingertip end starts, and how long it is
GN=.55                   # half width of the narrow grooves under the rating label
CAST=((-88.,203.),(-55.,203.));STICK=(-20.,203.);MOULD=((38.,203.),(80.,203.),(102.,203.),(120.,203.)) # places on the bezel atlas: moulded number boxes, batch sticker of the base
def zbot(y):return -162+19*(max(0,y)/73)**2.6
def boxbot(y):return -143+28*(y-73)/227
def tub(y):return -166+15*(y-6)/249
def tubx(y):return 112-12*(y-6)/249
# atlas coordinates, 0..1
def uvF(x,z):return (.5+x/440,.5+z/440)
def uvR(x,t):return (.5-x/440,.5+(t-90+ZC)/440)
def uvS(s,z):return ((s+70)/880,(z+185)/440)
def uvT(x,L):return ((660+x)/880,(L+64)/440)
BUTTONS=dict(menu=(-22,-163,4.1),enter=(21,-163,4.1),power=(100,-161,6.8),led=(87,-161,1.2))
