"""Measures of the printer in real millimetres. x to the right seen from the front, y to the back, z up, desk at z 0.
Outline, seams and the place of every control and port come from the original prop (Printer_original.json and its texture)."""
from math import *
from bisect import bisect_right
ZB=1.2       # the housing stands on four rubber feet
R=4.         # rolled edge between top and sides
PROFILE=[((-90.4,ZB),0),((-99.7,9.5),5),((-99.7,64),9),((-67,94),30),((-28,100),60),((22,110),40),((58,101.5),30),((80.5,98),7),((91,ZB),0)]
PLAN=[((171,-99.7),0),((191,-67),45),((191,92),0)]
class Path:
 """Polyline with rounded corners, by arc length. side=1 puts the normal on the left of travel."""
 def __init__(self,pts,side):
  self.side=side;self.seg=[];s=0;last=pts[0][0];self.arcs=[]
  for i in range(1,len(pts)):
   p,r=pts[i]
   if i<len(pts)-1 and r:
    a=pts[i-1][0];c=pts[i+1][0];d=self._u(a,p);e=self._u(p,c);t=atan2(d[0]*e[1]-d[1]*e[0],d[0]*e[0]+d[1]*e[1]);k=r*tan(abs(t)/2);A=(p[0]-d[0]*k,p[1]-d[1]*k)
    s=self._line(last,A,s);self.seg.append((s,'A',A,d,r,t));self.arcs.append((s,s+r*abs(t),abs(t)));s+=r*abs(t);last=(p[0]+e[0]*k,p[1]+e[1]*k)
   else:s=self._line(last,p,s);last=p
  self.length=s
 def _u(self,a,b):l=hypot(b[0]-a[0],b[1]-a[1]);return ((b[0]-a[0])/l,(b[1]-a[1])/l)
 def _line(self,a,b,s):self.seg.append((s,'L',a,self._u(a,b),0,0));return s+hypot(b[0]-a[0],b[1]-a[1])
 def at(self,s):
  q=self.seg[max(0,bisect_right([g[0] for g in self.seg],s)-1)];l=s-q[0]
  if q[1]=='L':p=(q[2][0]+q[3][0]*l,q[2][1]+q[3][1]*l);t=q[3]
  else:
   g=copysign(1,q[5]);a=l/q[4]*g;d=q[3];n=(-d[1]*g,d[0]*g);p=(q[2][0]+q[4]*(d[0]*sin(abs(a))+n[0]*(1-cos(a))),q[2][1]+q[4]*(d[1]*sin(abs(a))+n[1]*(1-cos(a))));t=(d[0]*cos(a)-d[1]*sin(a),d[0]*sin(a)+d[1]*cos(a))
  return p,t,((-t[1],t[0]) if self.side>0 else (t[1],-t[0]))
 def find(self,axis,value,lo,hi):
  """Length at which a coordinate takes a value, between lo and hi where it only rises or only falls."""
  up=self.at(hi)[0][axis]>self.at(lo)[0][axis]
  for _ in range(60):
   m=(lo+hi)/2
   if (self.at(m)[0][axis]<value)==up:lo=m
   else:hi=m
  return lo
top=Path(PROFILE,1);plan=Path(PLAN,-1)
def sf(z):return top.find(1,z,0,67)              # front, by height
def sy(y):return top.find(0,y,70,top.length-80)   # top, by depth
def sr(z):return top.find(1,z,top.length-94,top.length) # back, by height
REAR=top.at(top.length-20)[2];LEAN=degrees(asin(REAR[1]))
def yr(z):return top.at(sr(z))[0][0]
def edge(s):
 """Rolled edge at profile length s: skin point (x, s), side point (u, z), centre and both normals."""
 (y,z),t,n=top.at(s);u=plan.find(1,y,0,plan.length) if y>-99.699 else 0.;(x,_),_,m=plan.at(u)
 a=(0,n[0],n[1]);b=(m[0],m[1],0);d=a[1]*b[1];C=[e-R*(p+q)/(1+d) for e,p,q in zip((x,y,z),a,b)]
 A=[c+R*p for c,p in zip(C,a)];B=[c+R*p for c,p in zip(C,b)]
 s1=s+(A[1]-y)*t[0]+(A[2]-z)*t[1];u2=plan.find(1,B[1],0,plan.length);return (A[0],s1),(u2,B[2]),C,a,b
# seams and openings, x and height
SEAM=121.;GAP=.4;DOOR=(30.,63.2);SLOT=(16.6,67.4);BACK=87.
PANEL=(124.5,166.5,12.2,59.);POWER=(145.,29.);OVAL=[(134.,50.6),(156.5,50.6)];LEDS=[(139.2,43.4),(147.,56.4)];LAMP=[(-160.,18.5),(-132.,18.5)]
WELLS=[(a,b) for a in(-135,135) for b in(28,51)]
SWITCH=(163.,33.,17.,28.);LABEL=(-18.,134.,19.,65.);PORT=(-81.5,22.,76.,23.);INLET=(-156.5,30.5);CAUTION=(-120.,-44.,51.,75.);BADGE=(0.,-47.,46.,14.)
# rear details of photo ref43: windows open at the foot for the port plate and the frame strip, a finger hole, the block round the power inlet
NOTCH=[(22.,46.,13.2),(PORT[0],PORT[2],PORT[1]+11.5)]   # centre x, width, top
HOLE=(-31.,14.5,12.,31.);SEAT=(56.,30.,7.);PORTSINK=3.2;INSINK=4.;LIFT=1.4
SHAFT=(61.6,96.9,2.4,2.75,3.4,20.)   # paper shaft behind the sheets, photo ref43: depth, height, its radius, bore of the guides, radius and length of their sleeves. 0.35 mm is free all round
ARROW=[[(56.4,119.),(51.6,116.3),(55.8,114.4)]]+[[(61.4-.5*i,114.6-2.1*i),(50.4+2.*i,108.2-1.2*i)] for i in range(5)]   # arrow moulded on the navy cheek: an open head and five short lines, depth and height
VENTS=[[(x,65.),(x+2.4,65.),(x+4.,81.),(x+1.6,81.)] for x in(139.,144.8,150.6,156.4)]   # four short upright slots, parts drawing item 100
def bend(P,r,n):
 """Round the corners of an outline. r is one radius or one for each corner."""
 out=[]
 for i,b in enumerate(P):
  k=r[i] if type(r) in(list,tuple) else r
  if not k or not n:out.append(tuple(b));continue
  a,c=P[i-1],P[(i+1)%len(P)];A,B=[tuple(b[j]+(e[j]-b[j])*k/hypot(e[0]-b[0],e[1]-b[1]) for j in(0,1)) for e in(a,c)]
  out+=[tuple(A[j]*(1-t)**2+b[j]*2*t*(1-t)+B[j]*t*t for j in(0,1)) for t in[i_/n for i_ in range(n+1)]]
 return out
def doortop():return sf(59)+4.4
TURN=(35.2,1.5)   # hinge line of the tray: height and depth below the skin. Short pins at the two lower corners, parts drawing item 103
def latches(s1):
 """Two small catch notches in the top edge of the tray, photo ref40, from right to left."""
 return [[(x+4.5,s1),(x+4.,s1-2.3),(x-4.,s1-2.3),(x-4.5,s1)] for x in(79.,-79.)]
def door(g=0.,n=12,c=4):
 """Lower outline of the tray door from its left top corner round to the right one, pushed out by g: sides lean in, lower edge bowed (photo ref40, drawing item 103)."""
 S=SEAM-GAP+g;b=S-4.;s=sf(DOOR[0])+GAP-g;m=5.;low=[(-b+m+(2*b-2*m)*i/n,s-3.2*(1-(2*i/n-1)**2)) for i in range(n+1)]
 out=lambda P,Q,R:[tuple(P[j]*(1-t)**2+Q[j]*2*t*(1-t)+R[j]*t*t for j in(0,1)) for t in[i/c for i in range(1,c+1)]] if c else [Q]
 L=[(-S,doortop())]+[(-b-.35,s+m)];return L+out(L[-1],(-b,s),low[0])+low[1:]+out(low[-1],(b,s),(b+.35,s+m))+[(S,doortop())]
def notch(k,n=3):
 """One foot window as x and height on the skin, from its right foot over the top to its left foot."""
 x,w,z=NOTCH[k];L=top.length;P=[(x+w/2,L),(x+w/2,sr(z)),(x-w/2,sr(z)),(x-w/2,L)];return bend(P,[0,2.,2.,0],n)
def hole(n=6):x,w,a,b=HOLE;return bend([(x-w/2,sr(b)),(x+w/2,sr(b)),(x+w/2,sr(a)),(x-w/2,sr(a))],[1.5,1.5,w*.49,w*.49],n)
def seat(b=0.):
 x,z=INLET;w,h,c=SEAT;w,h=w/2-b,h/2-b;return [(x+i,sr(z-j)) for i,j in((-w,h-c),(-w+c,h),(w-c,h),(w,h-c),(w,-h+c),(w-c,-h),(-w+c,-h),(-w,-h+c))][::-1]
def ear(n=6):
 """Inlet flange, photo qcpsu2: full height behind the frame, drawn in to two rounded ears."""
 a=[(20.6+4.7*cos(t),4.7*sin(t)) for t in[radians(-58+116*i/n) for i in range(n+1)]];r=[(14.6,-10.9)]+a+[(14.6,10.9)];return r+[(-x,-z) for x,z in r]
LEANP=degrees(atan2(105-37,241-59));py=lambda z:37+(z-59)*(105-37)/(241-59)
# texture sheet: millimetres from the top left of a square of WIDE mm
WIDE=594.;TALL=372.
def case_skin(x,s):return (x+195)/WIDE,1-(TALL-s)/WIDE
def case_side(u,z,right):return (393+u)/WIDE,1-((112 if right else 226)-z)/WIDE
def case_base(x,y):return (x+195)/WIDE,1-(378+92-y)/WIDE
def case_plate(a,b):return (492+a)/WIDE,1-(433-b)/WIDE   # paper support: a from the centre, b up from its foot
GUIDE=[(396,431),(456,431)];MISC=(520,437,70,60);BLUE=78   # the navy guide has the same patches BLUE mm lower
def case_guide(a,b,k,blue=0):return (GUIDE[k][0]+a)/WIDE,1-(GUIDE[k][1]+80-b+blue*BLUE)/WIDE
PX=2048;DETAIL={'panel':(20,20,20.,PANEL[0],PANEL[3]),'left':(880,20,20.,-PANEL[1],PANEL[3]),'rocker':(1760,20,20.,-5.6,11.2),'label':(20,980,13.,LABEL[0],LABEL[3]),'badge':(20,1600,20.,-23.,7.),'caution':(968,1600,14.,CAUTION[0],CAUTION[3]),'red':(1760,520,20.,0,2),'green':(1760,600,20.,0,2),'key':(1764,700,16.,-8.6,8.6)}
def detail(k,a,b):x,y,m,a0,b1=DETAIL[k];return (x+(a-a0)*m)/PX,1-(y+(b1-b)*m)/PX
if __name__=='__main__':
 print('length',round(top.length,1),'side',round(plan.length,1),'lean',round(LEAN,2),'paper',round(LEANP,2))
 for n,s in dict(z30=sf(30),z60=sf(59),y14=sy(14),y51=sy(51),z87=sr(87),z65=sr(65),z19=sr(19)).items():print(n,round(s,1),[round(c,1) for c in top.at(s)[0]])
 for s in (0,20,60,80,120,200,250,265,300,top.length):print([tuple(round(c,2) for c in q) for q in edge(s)[:3]])
