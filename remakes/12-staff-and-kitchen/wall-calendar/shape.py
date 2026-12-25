"""Paper wall calendar with a landscape above and a month pad below, hung on a nail. Millimetres, lower edge at z 0, front toward -y, wall at y 9. Outer size, picture and grid are the old model's (a flat box there); new are the board, tin strip, nail, staples and loose sheets that bow away from the wall."""
PIECE=720
ZT,ZB=187.,6.
def flatbox(name,kind,L,z,y0,y1,b,dens=1.):
 "Plate standing upright, from y0 (front) to y1 (wall)."
 plate(name,kind,L,y1-y0,Fr((0,y1,z),(1,0,0),(0,0,1)),b,dens=dens)
ROWS=((0,6,12,18,24),(0,12,24),(0,12,24),(0,12,24)) # every sheet bends at the same heights at each level, so none cuts through the next
COLS=((0,8,16,21,24),(0,12,21,24),(0,12,24),(0,12,24))
def leaf(i,x0,x1,zb,y0,amp,top,curl=0.,dens=1.):
 "Loose sheet: held at the upper edge, bowed at the lower one; the front one also bellies out and has a curled right corner."
 X,Z=np.meshgrid(np.linspace(x0,x1,25),np.linspace(zb,top,25));t=(top-Z)/(top-zb);k=np.exp(-np.hypot((x1-X)/60,(Z-zb)/55)**1.6);G=np.dstack([X,y0-amp*t**2-(3.*t*np.sin(pi*(X-x0)/(x1-x0)) if curl else 0)-curl*k*t,Z+.3*curl*k*t]);F_=np.dstack([X-x0,Z-zb])
 with part(f'leaf{i}'):
  B=G+A(0,.3,0);r=ROWS[lod] if curl else ROWS[max(lod,1)];c=COLS[lod] if curl else (0,24);w,h=x1-x0,top-zb;m=len(c);T=[t for i_ in range(len(r)-1) for j in range(m-1) for a in [i_*m+j] for t in((a,a+1,a+m+1),(a,a+m+1,a+m))] # both faces split along the same diagonals, or the back shows through the print
  for n_,H,d,f in(('f',G,dens,1),('b',B,.4,-1)):u=F_[np.ix_(r,c)].reshape(-1,2);add(H[np.ix_(r,c)].reshape(-1,3),T,u if f>0 else A(w,0)+u*A(-1,1),island(n_,w,h,'page','v',d,M0))
  I_=[(r[0],j) for j in c]+[(j,c[-1]) for j in r[1:]]+[(r[-1],j) for j in c[::-1][1:]]+[(j,c[0]) for j in r[::-1][1:]];sheet('e','edge',np.array([[H[q] for q in I_] for H in(G,B)]),tol=.001,rows=(0,1),cols=range(len(I_)),grain='u',even=True)
def card(name,kind,x,z0,z1,y0,y1,front=1.,back=.4):
 "Flat sheet with a sharp edge: front, back and rim apart, so that each has its own texture size."
 q=np.array([(-x,z0),(x,z0),(x,z1),(-x,z1)],float);at=lambda y,q:np.column_stack([q[:,0],q[:,0]*0+y,q[:,1]]);poly(name+'_f',kind,at(y0,q),q,dens=front);poly(name+'_b',kind,at(y1,q[::-1]),q[::-1]*A(-1,1),dens=back);L=np.vstack([q,q[:1]]);sheet(name+'_e',kind,np.array([at(y0,L),at(y1,L)]),tol=.001,rows=(0,1),cols=range(5),grain='u',even=True)
def model():
 with part('board'):card('b','board',176.,0.,362.5,7.4,8.8)
 with part('strip'):flatbox('s','tin',ring(352.,9.2,.5,1) if lod<1 else ring(352.,9.2,.001,1),358.4,6.7,9.,.6,1.2)
 with part('pad'):card('p','edge',170.,ZB,ZT,4.9,7.5,.5,.2)
 leaf(0,-169.6,169.8,ZB+.5,4.5,2.4,ZT-.3,dens=.5);leaf(1,-170.2,169.4,ZB-.6,4.,5.,ZT-.1,dens=.5);leaf(2,-169.8,170.1,ZB,3.5,8.4,ZT,4.)
 with part('nail',2):turn('n','tin',[(0,-.4),(1.4,-.4),(1.4,4.2),(3.,4.4),(3.,5.2),(2.5,5.6),(0,5.6)],Fr((.6,7.5,349.6),(1,0,0),(0,0,1)),12,dens=1.6)
 for i,x in enumerate((-90.,90.)):
  with part(f'staple{i}',2,share='staple'):flatbox('s','tin',ring(13.,.9,.001,1)+A(x,0),183.4,2.9,3.7,.2,1.8)
