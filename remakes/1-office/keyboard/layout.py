"""Key layout of the Dell QuietKey SK-1000REW, in real millimetres on the sloping deck: x to the right, t toward the back."""
from math import atan2,cos,sin
W,H=470.,171.               # the original SR2 keyboard box, metres x 1000
FRONT,REAR=14.,34.          # its front and back heights
TH=atan2(REAR-FRONT,H);CO,SI=cos(TH),sin(TH)
U=19.05
X0=-216.2;NAV=X0+15*U+6.6;NUM=NAV+3*U+6.6
T0=-51.5;ROW=[T0+4*U+1.45*U,T0+4*U,T0+3*U,T0+2*U,T0+U,T0] # function, number, Q, A, Z, space rows
KEYS=[]
def key(x,row,words,w=1.,h=1.,tone='light',up=0.,**k):KEYS.append(dict(id=len(KEYS),x=x+w*U/2,t=ROW[row]+up,w=w,h=h,row=row,words=words,tone=tone,**k))
def run(x,row,seq):
 for s in seq:
  words,w,tone=(list(s)+[1.,'light'][len(s)-1:])[:3];key(x,row,words,w,1.,tone);x+=w*U
D='dark'
run(X0,0,[('Esc',1,D)]);run(X0+2*U,0,[(f'F{i}',) for i in(1,2,3,4)]);run(X0+6.5*U,0,[(f'F{i}',1,D) for i in(5,6,7,8)]);run(X0+11*U,0,[(f'F{i}',) for i in(9,10,11,12)])
run(NAV,0,[('Print\nScreen\n_SysRq',1,D),('Scroll\nLock',1,D),('Pause\n_Break',1,D)])
run(X0,1,[(a+'\n'+b,) for a,b in zip('~!@#$%^&*()\u2013+','`1234567890-=')]+[('Backspace\n<-',2,D)])
run(X0,2,[('Tab\n|<->|',1.5,D)]+[(c,) for c in 'QWERTYUIOP']+[('{\n[',),('}\n]',),('|\n\\',1.5)])
run(X0,3,[('Caps Lock',1.75,D)]+[(c,) for c in 'ASDFGHJKL']+[(':\n;',),('"\n\'',),('Enter\n<-|',2.25,D)])
run(X0,4,[('Shift\n^',2.25,D)]+[(c,) for c in 'ZXCVBNM']+[('<\n,',),('>\n.',),('?\n/',),('Shift\n^',2.75,D)])
run(X0,5,[('Ctrl',1.25,D),('win',1.25,D),('Alt',1.25,D),('',6.25),('Alt',1.25,D),('win',1.25,D),('menu',1.25,D),('Ctrl',1.25,D)])
run(NAV,1,[('Insert',1,D),('Home',1,D),('Page\nUp',1,D)]);run(NAV,2,[('Delete',1,D),('End',1,D),('Page\nDown',1,D)])
run(NAV+U,4,[('up',1,D)]);run(NAV,5,[('left',1,D),('down',1,D),('right',1,D)])
run(NUM,1,[('Num\nLock',1,D),('/',1,D),('*',1,D),('-',1,D)])
run(NUM,2,[('7\nHome',),('8\nup',),('9\nPgUp',)]);run(NUM,3,[('4\nleft',),('5',),('6\nright',)]);run(NUM,4,[('1\nEnd',),('2\ndown',),('3\nPgDn',)]);run(NUM,5,[('0\nIns',2.),('.\nDel',)])
key(NUM+3*U,3,'+',1,2,D,up=U/2);key(NUM+3*U,5,'Enter',1,2,D,up=U/2)
M=.55
def well(x0,x1,r0,r1):return (x0-M,x1+M,ROW[r1]-U/2-M,ROW[r0]+U/2+M)
WELLS=[well(X0,X0+U,0,0),well(X0+2*U,X0+6*U,0,0),well(X0+6.5*U,X0+10.5*U,0,0),well(X0+11*U,X0+15*U,0,0),well(NAV,NAV+3*U,0,0),well(X0,X0+15*U,1,5),well(NAV,NAV+3*U,1,2),well(NUM,NUM+4*U,1,5)]
ARROWS=[(NAV-M,ROW[5]-U/2-M),(NAV+3*U+M,ROW[5]-U/2-M),(NAV+3*U+M,ROW[5]+U/2+M),(NAV+2*U+M,ROW[5]+U/2+M),(NAV+2*U+M,ROW[4]+U/2+M),(NAV+U-M,ROW[4]+U/2+M),(NAV+U-M,ROW[5]+U/2+M),(NAV-M,ROW[5]+U/2+M)]
LAMP=(NUM-M,NUM+4*U+M,ROW[0]-8.6,ROW[0]+8.6);LEDS=[NUM+U*.5,NUM+U*2,NUM+U*3.5];LEDT=ROW[0]+4.6
BADGE=(X0+1,75.) # left end of the maker's name
LABEL=(0.,-14.,66.,63.);BAR=(1.,-55.6,57.,17.);PASSED=(-60.,-44.,7.0);DOT=(-42.5,-40.,3.2);TAG=(-188.,14.,32.,11.) # underside prints: centre and size in world x, y
