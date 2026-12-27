"""Paint for Ward/castor.py. Set AXLE = [(x, y, degrees), ...], SIZE = 50 or 75 and TIRE = color of the tread, then exec this file inside paint.py."""
def wheel(p):
 "Which castor, distance from its axle in measures of the 50 mm wheel, place across the wheel."
 F_,A_=(29.,37.5) if SIZE==75 else (23.,25.);i=int(np.argmin([np.hypot(p.x.mean()-a,p.y.mean()-b) for a,b,_ in AXLE]));X,Y,t=AXLE[i];t=np.radians(t);u=(p.x-X)*np.cos(t)+(p.y-Y)*np.sin(t)+F_;k=A_/25;return np.hypot(u,p.z-A_)/k,(-(p.x-X)*np.sin(t)+(p.y-Y)*np.cos(t))/k,np.arctan2(p.z-A_,u)
def tread(p,w):
 "Gray rubber tire: dull where it rolls, small flat cuts, dust pressed in."
 a=n(p.S('Rubber004','Roughness',7,3));c=full(p,TIRE)*(1+.02*a)[...,None];r=.66+.04*a;m=np.zeros(p.shape,'f');h=.5+.01*a;s=p.slope('Rubber004',8,9.,4)
 if not w:return c,r,m,h.astype('f'),s
 q=soil(p);R,v,an=wheel(p);T=step(R,23.6,24.8);c=c*(1+.05*q.cloud)[...,None];k=T*sat(.55+.4*q.film+.2*q.cloud);c=mix(c,.42*k,(122,115,103));r=r+.1*k;s=s*(1-.35*T)[...,None]
 g=step(spots(p,6,1.5,.03),0,.4)*T;c=mix(c,.7*g,(60,57,53));h=h-.10*g;k=(1-T)*sat(.35+.6*q.film);c=mix(c,.38*k,(118,110,96));r=r+.08*k;k=ga(R-19.6,.9)*sat(.5+q.film);c=mix(c,.55*k,(58,53,46));return c,sat(r),m,h.astype('f'),s
def hub(p,w):
 "Pale gray wheel body, hair and oily dirt round the axle."
 a=n(p.S('Plastic013B','Roughness',5,3));c=full(p,(150,154,157))*(1+.02*a)[...,None];r=.5+.03*a;m=np.zeros(p.shape,'f');h=.5+.006*a;s=p.slope('Plastic010',6,8.5,4)
 if not w:return c,r,m,h.astype('f'),s
 q=soil(p);R,v,an=wheel(p);k=sat(1.2*step(R,12,7.4)+.7*ga(R-16.6,1.6))*sat(.5+.6*q.film+.3*q.cloud);c=mix(c,.7*k,(72,65,56));r=r+.18*k;b=np.sin(R*7+1.7*np.sin(an*3))*step(R,11.5,8.5);c=c*(1-.14*sat(b))[...,None];h=h+.03*b;k=sat(.3+.4*q.film);c=mix(c,.35*k,(120,112,98));k=sat(p.crest*(.4+.5*q.cloud));c=mix(c,.4*k,(184,186,184));return c,sat(r),m,h.astype('f'),s
def bright(p,w):
 "Bright zinc of the caster forks: still shiny, dull film, a little rust only round the axle and along the cut edges."
 c,r,m,h,s=metal(p,w,(206,208,208),'Metal049B',5.,2.,.22,.025,.10,.12,.3)
 if w:
  q=soil(p);R,v,an=wheel(p);k=sat(.25+.5*q.film+.3*q.cloud);c=mix(c,.22*k,(122,116,104));r=r+.10*k;k=sat(.9*ga(R-9.5,2.6)*(p.z<(56 if SIZE==75 else 40))+.5*p.crease)*sat(.2+.6*q.film+.3*q.cloud);c=mix(c,.6*k,(112,74,46));m=m*(1-.6*k);r=r+.2*k
 return c,sat(r),sat(m),h,s
