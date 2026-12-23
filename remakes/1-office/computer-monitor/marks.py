"""Moulded control symbols, laid out from photo crt-m780-09. Strokes in real millimetres on the front face."""
import json
from math import cos,sin,pi
from pathlib import Path
arc=lambda x,z,r,a,b,n:[(x+r*cos(a+(b-a)*i/n),z+r*sin(a+(b-a)*i/n)) for i in range(n+1)]
F={'M':[[(0,0),(0,1),(.5,.35),(1,1),(1,0)]],'E':[[(1,1),(0,1),(0,0),(1,0)],[(0,.5),(.85,.5)]],'N':[[(0,0),(0,1),(1,0),(1,1)]],'U':[[(0,1),(0,.2),(.25,0),(.75,0),(1,.2),(1,1)]],'X':[[(0,0),(1,1)],[(0,1),(1,0)]],'I':[[(.5,0),(.5,1)]],'T':[[(0,1),(1,1)],[(.5,1),(.5,0)]]}
def word(t,x,z,h=2.,w=1.35,g=.62):
 n=len(t)*w+(len(t)-1)*g;return [[(x-n/2+i*(w+g)+a*w,z-h/2+b*h) for a,b in l] for i,k in enumerate(t) for l in F[k]]
Z=-171.1;sx,cx,ex=-4.4,5.6,20.8
M=[dict(name='menu exit',width=.36,lines=word('MENU',-21.8,-169.9)+word('EXIT',-21.4,-172.7)),
 dict(name='brightness',width=.34,lines=[arc(sx,Z,1.2,0,2*pi,12)]+[[(sx+a*cos(k*pi/4),Z+a*sin(k*pi/4)) for a in (1.85,2.7)] for k in range(8)]),
 dict(name='contrast',width=.34,lines=[arc(cx,Z,1.75,0,2*pi,14)]+[[(cx+u,Z-(1.75**2-u*u)**.5),(cx+u,Z+(1.75**2-u*u)**.5)] for u in (.15,.5,.85,1.2,1.5)]),
 dict(name='enter',width=.32,lines=[[(ex-2,Z-1.1),(ex-1.6,Z-1.5),(ex+1.6,Z-1.5),(ex+2,Z-1.1),(ex+2,Z+1.1),(ex+1.6,Z+1.5),(ex-1.6,Z+1.5),(ex-2,Z+1.1),(ex-2,Z-1.1)],[(ex+1,Z+.8),(ex+1,Z-.2),(ex-1,Z-.2)],[(ex-.3,Z+.45),(ex-1.05,Z-.2),(ex-.3,Z-.85)]]),
 dict(name='minus',width=.42,lift=2.2,lines=[[(-6.6,-163),(-3.8,-163)]]),dict(name='plus',width=.42,lift=2.2,lines=[[(3.8,-163),(6.6,-163)],[(5.2,-164.4),(5.2,-161.6)]]),
 dict(name='power',width=.36,lift=3.,lines=[arc(100,-161.3,1.75,pi/2+.62,pi/2+2*pi-.62,12),[(100,-160.9),(100,-158.9)]])]
D=Path(__file__).resolve().parent;(D/'art').mkdir(exist_ok=True);(D/'art/marks.json').write_text(json.dumps(M))
