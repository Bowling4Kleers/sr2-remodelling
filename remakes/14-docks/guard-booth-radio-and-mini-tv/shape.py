"""Clipboard from the guard booths, lying flat: brown hardboard, a block of forms with a lifted foot edge, a wide spring clip with two levers. Millimetres, z up, the clip toward -x.
Board, sheet, clip width and the heights of both levers are the old model's. New: rounded board corners, a pressed steel jaw, spring rod with ears, real sheets."""
def oblong(x0,x1,y0,y1,r,n):
 "Rectangle with round corners, first point repeated."
 L=[(cx+r*cos(t),cy+r*sin(t)) for cx,cy,a in((x1-r,y1-r,0),(x0+r,y1-r,1),(x0+r,y0+r,2),(x1-r,y0+r,3)) for t in np.linspace(a*pi/2,(a+1)*pi/2,n+1)];return np.array(L+L[:1])
def strip(C,t):
 "Closed section of a bent sheet of thickness t along the line C."
 C=np.asarray(C,float);d=np.gradient(C,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];m=np.stack([-d[:,1],d[:,0]],1)*t/2;return np.vstack([C+m,(C-m)[::-1],(C+m)[:1]])
NX,NY=(-150.,128.,150.,169.,187.),(-110.,110.)
def lift(x):return 6.5*(max(0.,x-128)/59)**2 # the foot of the top sheet stands up a little
def board():
 with part('board'):plate('b','hard',oblong(-172,203,-125,125,11,(6,3,2,1)[lod]),4,W,.8)
def forms():
 with part('block'):plate('k','block',np.array([(-150,-110.4),(186.6,-110.4),(186.6,109.6),(-150,109.6),(-150,-110.4)],float),1.6,W.at(0,0,3.9),.0)
 P=np.array([[(x,y,5.95+lift(x)) for y in NY] for x in NX]);Q=P-A(0,0,.6);rw=(range(5),[0,1,3,4],[0,1,4],[0,1,4])[lod];co=[0,1]
 F=np.array([[(y,-x) for y in NY] for x in NX])
 with part('form'):
  sheet('top','paper',P,'Form',flat=F,rows=rw,cols=co);sheet('low','under',Q,flat=F,rows=rw,cols=co,dens=.7)
  for k,(a,b) in enumerate(((P[0],Q[0]),(P[-1],Q[-1]),(P[:,0],Q[:,0]),(P[:,-1],Q[:,-1]))):sheet(f'e{k}','under',np.array([a,b]),rows=[0,1],cols=[0,1] if k<2 else rw)
def clip():
 J=[(-131.,7.3),(-133.5,6.6),(-137,6.6),(-142,8.0),(-148,10.0),(-153,10.9),(-160,11.0),(-164.5,10.0),(-167,7.6),(-167.6,4.4)];J=[J,[J[i] for i in(0,1,3,5,6,8,9)],[J[i] for i in(1,4,6,9)],[J[i] for i in(1,5,9)]][lod]
 with part('jaw'):along('j','clip',strip(J,1.2)*A(1,-1),np.array([(0,-111,0),(0,111,0)],float),(1,0,0),tol=.02,least=(2,3))
 n=(5,3,2,1)[lod]
 for k,(a,b) in enumerate((((-157.,11.2),(-203.,18.6)),((-166.,6.6),(-203.,4.4)))): # upper and lower lever
  a,b=A(a[0],0,a[1]),A(b[0],0,b[1]);L=np.linalg.norm(b-a);d=(b-a)/L;f=Fr(tuple(a),tuple(d),(0,1,0));w0,w1=((36,23),(32,23))[k];r=8.
  o=[(0,-w0),(L*.42,-w1-1)]+[(L-r+r*sin(t),-(w1-r)-r*cos(t)) for t in np.linspace(0,pi/2,n+1)]+[(L-r+r*cos(t),(w1-r)+r*sin(t)) for t in np.linspace(0,pi/2,n+1)]+[(L*.42,w1+1),(0,w0),(0,-w0)]
  with part(f'lever{k}'):plate('l','clip',np.array(o,float),1.2,f.at(0,0,-.6),.0)
 with part('roll',2):turn('r','clip',[(0,0),(1.5,0),(1.5,28),(0,28)],Fr((-202.,-14,18.5),(1,0,0),(0,0,-1)),12,tol=.6)
 with part('rod',2):turn('r','rod',[(0,0),(2.2,0),(2.2,86),(0,86)],Fr((-163.5,-43,7.2),(1,0,0),(0,0,-1)),12,tol=.6)
 for s in(-1,1):
  t=np.linspace(0,2*pi,(16,10,8,6)[lod]+1)
  with part(f'ear{s}',2,share='ear'):plate('e','clip',np.stack([4.6*np.cos(t),4.6*np.sin(t)],1),1.2,Fr((-163.8,s*38-.6,7.2),(1,0,0),(0,0,-1)),.0)
def model():
 board();forms();clip()
