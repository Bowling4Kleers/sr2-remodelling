"""Riveted plate door with its rough concrete frame. Millimetres, floor z 0, outside face toward -y, hinges at +x.
Built after the 1940s transformer vault door of 84 x 36 in: 1/4 in plate, angle iron riveted all round the back, two bent angle bars as bracing, strap hinges with a bolted wall leaf. Hasp after National N103-176, latch side and hinge side stiffened with 3 in channel (C3 x 4.1)."""
IN=25.4;YP=-59.5;TP=6.35;YB=YP+TP # front of the door and of the frame lie level; back of the plate
XE=667.;Z0,Z1=19.,2235.;ZH=(398.,905.,2050.);ZL=1155. # leaf 3 mm short of the opening at both sides and on top, 19 mm above the floor
P_='Parts';CO='Concrete'
FR=lambda x,z,y=YP:Fr((x,y,z),(1,0,0),(0,0,1)) # looks out of the front
BK=lambda x,z,y=YB:Fr((x,y,z),(-1,0,0),(0,0,1)) # looks out of the back
_turn=turn
def turn(*a,mat=None,**k):
 global M0;m=M0;M0=mat or m
 try:_turn(*a,**k)
 finally:M0=m
nn=lambda *v:v[min(lod,len(v)-1)]
def sweep(name,kind,sec,path,right,ends=(None,None),dens=1.,tol=1.,mat=M0,close=False,grain='v'):
 "Section carried along a path with mitred bends; an end may be cut by a plane (point, normal) so that it lies flush against its neighbour."
 path=np.asarray(path,float);n=len(path);R=np.broadcast_to(np.asarray(right,float),(n,3));rows=[];D=[]
 for i in range(n):
  a=unit(path[i]-path[i-1]) if i else unit(path[1]-path[0]);b=unit(path[i+1]-path[i]) if i<n-1 else a;t=unit(a+b);x=unit(R[i]-a*(R[i]@a));y=np.cross(a,x);q=sec[:,:1]*x+sec[:,1:2]*y;q=q-(q@t)[:,None]*a/max(.2,a@t);rows.append(path[i]+q);D.append(a if i else unit(path[1]-path[0]))
 for i,e in((0,ends[0]),(n-1,ends[1])):
  if e is not None:p,m=A(*e[0]),unit(A(*e[1]));rows[i]=rows[i]-((rows[i]-p)@m)[:,None]*D[i]/(D[i]@m)
 rows=np.array(rows);r,c=sheet(name,kind,rows,mat,tol,grain,dens,(2,4),even=True)
 if not close:
  for i,m in((0,'a'),(n-1,'b')):poly(name+'_'+m,kind,rows[i][c[:-1]],sec[c[:-1]],mat=mat,dens=dens*.8)
def angle(leg,t,r,toe):
 "Hot rolled angle: first leg along the plate, second leg standing away from it."
 f=[(t+r*(1-sin(a)),t+r*(1-cos(a))) for a in np.linspace(0,pi/2,4)]
 q=[(0,0),(leg,0),(leg,t-toe),(leg-toe*.3,t-toe*.3),(leg-toe,t)]
 e=[(t,leg-toe),(t-toe*.3,leg-toe*.3),(t-toe,leg)]
 q=q+sorted(f,key=lambda p:-p[0])+e+[(0,leg)];return np.array(q+q[:1],float)
def plate_():
 "1/4 in plate. Front and back lie on sheets of their own, so that the front gets the finest paint."
 f=FR(0,0,YB);L=np.array([(-XE,Z0),(XE,Z0),(XE,Z1),(-XE,Z1),(-XE,Z0)],float);b_=.8 if lod<1 else 0;I=inset(L,b_) if b_ else L
 with part('plate'):
  sheet('edge','face',np.array([f(I[:,0],I[:,1],0)]+([f(L[:,0],L[:,1],b_),f(L[:,0],L[:,1],TP-b_)] if b_ else [])+[f(I[:,0],I[:,1],TP)]),'Leaf',.6,'u',1.,(2,4),even=True)
  poly('low','inside',f(I[:-1,0],I[:-1,1],0),I[:-1],mat='Leaf',grain='v',dens=1.);poly('top','face',f(I[:-1,0],I[:-1,1],TP),I[:-1],mat='Front',grain='v')
def rim():
 "2 x 2 x 1/4 in angle, mitred at the corners, one ring."
 p=[(0,YB,Z0),(-XE,YB,Z0),(-XE,YB,Z1),(XE,YB,Z1),(XE,YB,Z0),(0,YB,Z0)];r=[(0,0,1),(0,0,1),(1,0,0),(0,0,-1),(-1,0,0),(0,0,1)]
 with part('rim'):sweep('a','angle',angle(50.8,6.35,6.4,3.2),p,r,close=True)
ZA,ZB=Z0+.67*(Z1-Z0),Z0+.33*(Z1-Z0) # where the arms meet and where they part again, read off the photo of the back
def braces():
 "1-1/2 x 1-1/2 x 3/16 in angle, bent twice: two bars that stand back to back in the middle and run into the corners."
 s=angle(38.1,4.76,4.8,2.4);i=50.8+.4
 for k,m in(('l',-1),('r',1)):
  w=lambda x,z:(m*x,YB,z);p=[w(XE-i-30,Z1-i+20),w(.4,ZA),w(.4,ZB),w(XE-i-30,Z0+i-20)] # line of the standing leg
  if m>0:pass
  R=(m,0,0);p=p if m<0 else p
  # standing leg toward the middle, flat leg outward; the bar on the right runs upward so that its legs stand to the back too
  q=p[::-1] if m>0 else p
  with part(f'brace_{k}'):sweep('a','angle',s,q,R,(((0,0,Z0+i),(0,0,1)),((0,0,Z1-i),(0,0,1))) if m>0 else (((0,0,Z1-i),(0,0,1)),((0,0,Z0+i),(0,0,1))))
def dome(name,fr,r,h,kind='rivet',mat=M0,full=False,up=2):
 stamp_(name,fr,r,kind)
 if lod>1:
  with part(name,up,face=fr.z):q=circle(r*.95,n=6)[:-1];poly('f',kind,fr(q[:,0],q[:,1],.2),q,mat=mat)
  return
 with part(name,up):turn('r',kind,([(r,-.3),(r*.86,h*.58),(r*.45,h*.95),(0,h)] if full else [(r,-.3),(r*.86,h*.52),(r*.75,h*.80),(r*.55,h*.96),(r*.30,h),(0,h*.96)]) if lod<1 else [(r,-.3),(r*.62,h*.9),(0,h)],fr,nn(12,8),tol=1.6 if full else .5,cap=True,mat=mat,dens=1.4)
RB=(17.0,7.0) # 3/8 in rivet: head .684 across and .291 high in the table, its top hammered a little flat
def edge_rivets():
 "Pitch 6 in as on the vault door."
 a=[(s*(XE-25.4),z) for s in(-1,1) for z in np.linspace(Z0+50,Z1-50,15) if not(s>0 and min(abs(z-h) for h in ZH)<32) and not(s<0 and abs(z-ZL)<32)]
 return a+[(x,z) for z in(Z0+25.4,Z1-25.4) for x in np.linspace(-XE+110,XE-110,9)]
def brace_rivets():
 o=[];d=19.
 for m in(-1,1):
  for (x0,z0),(x1,z1) in(((XE-81,Z1-31),(.4,ZA)),((.4,ZA),(.4,ZB)),((.4,ZB),(XE-81,Z0+31))):
   v=unit(A(x1-x0,z1-z0));nrm=A(-v[1],v[0]) if -v[1]>0 else A(v[1],-v[0])
   for t in np.linspace(.12,.88,5):q=A(x0,z0)+t*A(x1-x0,z1-z0)+nrm*d;o.append((m*q[0],q[1]))
 return o
def rivets():
 for i,(x,z) in enumerate(edge_rivets()):dome(f'rivet_e{i}',BK(x,z,YB+6.35),RB[0]/2,RB[1])
 for i,(x,z) in enumerate(brace_rivets()):dome(f'rivet_b{i}',BK(x,z,YB+4.76),RB[0]/2,RB[1])
def eye(R,T,u,n):
 "Strip of thickness T rolled round a pin: outline seen along the pin. u is where the strip ends, v 0 its back."
 a0=np.arctan2(T-R,np.sqrt(R*R-(R-T)**2));t=np.linspace(a0,1.5*pi,n);return [(u,0),(u,T)]+[(R*cos(k),R+R*sin(k)) for k in t]
def loop(q):q=np.array(q,float);return np.vstack([q,q[:1]])
def hexa(name,fr,af,h,washer=0.,wr=11.05,mat=P_,kind='bolt',up=2,both=False):
 stamp_(name,fr,af/2,kind);t=np.linspace(0,2*pi,7);R=af/2/cos(pi/6)
 if washer and lod<2:
  with part(name+'_w',1,share='washer'): # helical spring washer: cut once, its two ends stand a little apart
   a=np.linspace(.10,2*pi-.10,(17,9)[lod]);z=washer+.9*(1-a/pi*.5)*(lod<1);u,v=np.cos(a),np.sin(a);ri=6.6
   sheet('o',kind,np.array([fr(wr*u,wr*v,-.3+0*a),fr(wr*u,wr*v,z)]),mat=mat,tol=1.2,grain='u');sheet('t',kind,np.array([fr(wr*u,wr*v,z),fr(ri*u,ri*v,z)]),mat=mat,tol=1.2,grain='u')
   for k in(0,-1):q=np.array([fr(ri*u[k],ri*v[k],-.3),fr(wr*u[k],wr*v[k],-.3),fr(wr*u[k],wr*v[k],z[k]),fr(ri*u[k],ri*v[k],z[k])]);e=np.array([(0,0),(wr-ri,0),(wr-ri,z[k]),(0,z[k])]);poly(f'c{k}',kind,q if k else q[::-1],e if k else e[::-1],mat=mat)
 with part(name+'_hex',up):
  c=lambda r,z,t=t:fr(r*np.cos(t),r*np.sin(t),z);w0=washer
  if lod<1: # a cone turned over the corners: the flats end in arcs, on a nut at both ends
   t=np.linspace(0,2*pi,25);r=af/2/np.cos((t+pi/6)%(pi/3)-pi/6);r=af/2/np.cos((t%(pi/3))-pi/6);q=af/2*.985;d=(r-q)*.577
   sheet('s',kind,np.array(([c(q,w0+0*t,t),c(r,w0+d,t)] if both else [c(r,w0-.2+0*t,t)])+[c(r,w0+h-d,t),c(q,w0+h+0*t,t)]),mat=mat,tol=.01,grain='u');k=q
  else:sheet('s',kind,np.array([c(R,w0-.2),c(R,w0+h)]),mat=mat,tol=.01,grain='u');k=R
  poly('t',kind,c(k,w0+h+0*t,t)[:-1],k*np.stack([np.cos(t),np.sin(t)],1)[:-1],mat=mat,dens=1.3)
def thread(a,b):
 "1/2-13 thread as rings: crest 6.35, root 5.15, pitch 1.954 mm. From the second level on a plain rod."
 if lod:return [(6.3,a),(6.3,b)]
 n=int((b-a)/1.954);return [q for i in range(n) for q in((5.2,a+i*1.954),(6.3,a+(i+.38)*1.954),(6.3,a+(i+.62)*1.954))]+[(5.2,a+n*1.954)]
def anchor(n,fr):
 "Wedge anchor: stud out of the concrete, flat washer, hex nut, a few turns of thread in front of it."
 with part(f'wall_washer{n}',2,share='wall_washer'):
  plate('w','bolt',circle(13.5,n=nn(16,10,8))[:],2.4,fr,.3 if lod<2 else 0,mat=P_)
 hexa(f'wall_nut{n}',Fr(fr(0,0,2.4),fr.x,fr.y),19.05,11.1,0,both=True)
 with part(f'wall_stud{n}',2,share='wall_stud'):turn('s','bolt',thread(13.2,20.6)+[(5.0,21.1),(0,21.1)] if lod<2 else [(6.3,13.2),(6.3,21),(0,21)],fr,12,mat=P_,least=(2,2))
BO,BT=16.,6.35 # barrel 1-1/4 in outside, strap 2 x 1/4 in
def hinges():
 for i,z in enumerate(ZH):
  X0=668.5;n=nn(16,10,6,5)
  globals()['PIECE']=1300. # the strap's edge stays one strip: cut in pieces it lost its square end on the far levels
  with part(f'strap{i}',share='strap'):plate('s','iron',loop(eye(BO,BT,457.,n)),50.4,Fr((X0,YP,z-25.2),(-1,0,0),(0,-1,0)),.5,tol=(.6,.6,.12,.4)[lod],mat=P_,grain='u')
  globals()['PIECE']=430
  with part(f'wall_leaf{i}',share='wall_leaf'):
   L=np.array([(27,-76.2),(93,-76.2),(93,76.2),(27,76.2),(27,-76.2)],float)+A(0,0);plate('b','iron',L,BT,FR(X0,z),.8,mat=P_,grain='v')
   for k,s in(('u',76.2),('d',-25.6)):plate('k'+k,'iron',loop(eye(BO,BT,27.,n)),50.6,Fr((X0,YP,z+s),(1,0,0),(0,-1,0)),1.2,tol=.6,mat=P_,grain='u')
  for k,s in(('u',1),('d',-1)):
   with part(f'pin{i}{k}',2,share='pin'):turn('p','iron',[(9.4,-.3),(8.8,.9),(0,1.1)],Fr((X0,YP-BO,z+s*76.2),(1,0,0),(0,s,0)),12,mat=P_,least=(3,2))
  for k,s in enumerate((-50,0,50)):anchor(f'{i}{k}',FR(X0+49,z+s,YP-BT))
  for k,d in enumerate((32.,180. if i==2 else 208.,384.)):
   dome(f'strap_rivet{i}{k}',FR(XE-d,z,YP-BT),RB[0]/2,RB[1],mat=P_,kind='irivet',full=True);dome(f'strap_tail{i}{k}',BK(XE-d,z,YB+(6.35 if k<1 else 4.76 if (i,k)==(2,1) else 0)),RB[0]/2,RB[1])
CH=((-519.,1185.),(528.,1185.)) # both lengths of channel, 350 mm long
def channels():
 w,b,tw=38.1,35.8,4.32;r=nn(4,2,1)
 fl=[(b_,z_) for b_,z_ in ()]
 q=[(-w,0),(-w,b-1.2),(-w+1.2,b),(w-1.2,b),(w,b-1.2),(w,0),(w-3.2,0),(w-4.9,1.8)] if lod<1 else [(-w,0),(-w,b),(w,b),(w,0),(w-4.9,0)]
 f=[(w-8.6-6.5*(1-cos(a)),b-tw-6.5*(1-sin(a))) for a in np.linspace(0,pi/2,r+1)] if lod<2 else [(w-7,b-tw)]
 q+=f+[(-x,y) for x,y in f[::-1]]+([(-w+4.9,1.8),(-w+3.2,0)] if lod<1 else [(-w+4.9,0)])
 for i,(x,z) in enumerate(CH):
  with part(f'channel{i}',share='channel'):sweep('c','channel',loop(q),[(x,YP,z-175),(x,YP,z+175)],(-1,0,0),mat=P_,dens=1.2)
  for k,s in enumerate((-118,118)):
   hexa(f'ch_bolt{i}{k}',FR(x,z+s,YP-b),19.05,8.7,0);hexa(f'ch_nut{i}{k}',BK(x,z+s),19.05,11.1,0,both=True)
   with part(f'ch_end{i}{k}',2):turn('e','bolt',thread(-1.6,4.4)+[(5.0,4.8),(0,4.8)] if lod<2 else [(6.3,-1),(6.3,4.6),(0,4.6)],BK(x,z+s,YB+10.9),12,mat=P_,least=(2,2))
HX=-565.6 # free end of the hasp's fixed leaf
def hasp():
 S=lambda s,z=0,v=0:Fr((HX-s,YP-v,ZL+z),(-1,0,0),(0,0,-1));h=23.9;T=3.81;R=8.1;AX=103.;c=lambda s0,g:[(s0+g*a,b) for a,b in((0,-18),(2.5,-18.2),(3.4,-21),(5.6,-23.2),(8.4,-23.9))] if lod<1 else [(s0+g*a,b) for a,b in((0,-18),(6,-23.9))]
 E=c(0,1);F=loop([(95,-h),(95,h)]+[(a,-b) for a,b in E[::-1]]+E);sq=np.array([(44.6+x*5.2,y*5.2) for x,y in((-1,-1),(-1,1),(1,1),(1,-1),(-1,-1))])
 with part('hasp_leaf'):
  plate('l','hasp',F,T,S(0),.5,holes=(sq,),mat=P_,dens=1.6)
  plate('k','hasp',loop(eye(R,T,AX-95+.2,nn(13,10,5,4))),24.,Fr((HX-AX,YP,ZL+12.),(1,0,0),(0,-1,0)),.4,tol=.5,mat=P_,dens=1.6) # the wide middle eye grows out of this leaf
 E=c(182.6,-1);N=[(112.6,h),(112.6,12.4),(114.6,12.4),(114.6,-12.4),(112.6,-12.4),(112.6,-h)] if lod<2 else [(112.6,h),(112.6,-h)]
 k=nn(8,4,0);sl=[(147.2+s*(17.55+6.35*cos(a)),s*6.35*sin(a)) for s in(1,-1) for a in np.linspace(-pi/2,pi/2,max(k,2)+1)]
 with part('hasp_strap'):
  plate('l','hasp',loop(N[::-1]+[]+E+[(a,-b) for a,b in E[::-1]]) if 0 else loop(N+E[::-1]+[(a,-b) for a,b in E]),T,S(0,0,T),.5,holes=(loop(sl)[::-1],),mat=P_,dens=1.6)
  t=np.linspace(np.arctan2(T+.6-R,np.sqrt(R*R-(R-T-.6)**2)),1.5*pi,nn(13,10,5,4));Q=loop([(9.7,T),(9.7,2*T)]+[(R*cos(a),R+R*sin(a)) for a in t]+[(3.4,.3)])
  for z in(12.4,-h):plate('k'+str(int(z)),'hasp',Q,11.5,Fr((HX-AX,YP,ZL+z),(-1,0,0),(0,-1,0)),.4,tol=.5,mat=P_,dens=1.6) # and the strap has the two outer ones
 for k,s in(('u',1),('d',-1)):
  with part(f'hasp_pin{k}',2):turn('p','hasp',[(5.8,-.3),(5.7,.4),(3.6,1.6),(0,2.1)],Fr((HX-AX,YP-R,ZL+s*h),(1,0,0),(0,s,0)),12,mat=P_,least=(3,2))
 for k,(s,z) in enumerate(((11.2,14.5),(80.5,14.5),(14.2,-14.5),(83.6,-14.5))):
  dome(f'hasp_rivet{k}',FR(HX-s,ZL+z,YP-T),5.8,4.8,mat=P_,kind='irivet',full=True);dome(f'hasp_tail{k}',BK(HX-s,ZL+z,YB+(6.35 if s>50 else 0)),5.8,4.4)
def staple():
 "One sheet folded over: two plates on the wall and a double loop that comes through the slot."
 x0=HX-147.2;w=20.5;H=40.;n=nn(9,4,1)
 A_=[(-w,1),(w,1),(w,24)]+[(10.7+(w-10.7)*cos(a),24+(H-24)*sin(a)) for a in np.linspace(0,pi/2,n+1)][1:]+[(-10.7-(w-10.7)*sin(a),24+(H-24)*cos(a)) for a in np.linspace(0,pi/2,n+1)]
 I=[(-10.8,4.5),(10.8,4.5),(10.8,20.7)]+[(10.8*cos(a),20.7+10.8*sin(a)) for a in np.linspace(0,pi,2*n+1)][1:]
 with part('staple'):
  for k,z in(('u',4.9),('d',-1.9)):
   plate('l'+k,'hasp',loop(A_),3.,Fr((x0,YP,ZL+z),(1,0,0),(0,-1,0)),.5,holes=(loop(I),),mat=P_,dens=1.6)
   s=1 if z>0 else -1;plate('b'+k,'hasp',loop((lambda o:o if s>0 else [(-a,-b) for a,b in o])([(-21,4.),(21,4.),(21,5.9),(26.2,5.9),(28.3,8.),(28.3,23.4),(-28.3,23.4),(-28.3,8.),(-26.2,5.9),(-21,5.9)] if lod<2 else [(-28.3,4.),(28.3,4.),(28.3,23.4),(-28.3,23.4)])),3.,FR(x0,ZL),.4,mat=P_)
  t=np.linspace(0,pi,nn(7,4,3));q=[(4.9*cos(a),(H-5.2)+5.4*sin(a)) for a in t];sweep('f','hasp',loop(q+[(-4.9,H-7.5),(4.9,H-7.5)]),[(x0-10.7,YP,ZL),(x0+10.7,YP,ZL)],(0,0,1),mat=P_,dens=1.6)
def drop_bolt():
 "1/2 x 2-1/2 in bolt with a flat washer dropped through the loop instead of a padlock."
 x0=HX-147.2;y0=YP-22.6;f=Fr((x0,y0,ZL+7.3),(1,0,0),(0,1,0));hexa('drop_head',f,19.05,8.7,0,kind='pinbolt')
 with part('drop_washer',2):plate('w','pinbolt',circle(13.5,n=nn(16,10,8))[:],2.4,Fr((x0,y0,ZL+4.9),(1,0,0),(0,1,0)),.3 if lod<2 else 0,mat=P_) # it carries the bolt: the opening is wider than the head
 with part('drop_shank',2):turn('s','pinbolt',[(6.35,-1),(6.35,31.7)]+thread(31.8,62.6)+[(5.0,63.5),(0,63.5)],Fr((x0,y0,ZL+7.3),(1,0,0),(0,-1,0)),12,mat=P_,least=(3,2),grain='v')
def notice():
 with part('notice'):plate('n','notice',ring(380,445,8,nn(4,2,1)) if lod<3 else ring(380,445,0),1.6,FR(15,1528.5),.3,mat=P_,dens=1.5)
 for i,(x,z) in enumerate(((-161,1737),(191,1737),(191,1320),(-161,1320))):dome(f'notice_rivet{i}',FR(x,z,YP-1.6),4.75,1.6,mat=P_,kind='irivet',full=True)
# concrete frame: one poured body, broken edges cut out of it by cast_frame.py (brk.py says where)
exec(compile((K/'castpiece.py').read_text(encoding='utf8'),'castpiece.py','exec'))
RB_=27. # cover of the bar, face to its middle
def concrete():
 castpart('concrete','concrete','concrete',mat=CO)
 with part('rebar',2):along('r','rebar',circle(6.35,n=nn(12,10,8)),[(808-RB_,YP+RB_,660+z) for z in(-205,205)],(1,0,0),mat=CO,tol=.4,least=(2,5),dens=1.6)
def model():plate_();rim();braces();rivets();hinges();channels();hasp();staple();drop_bolt();notice();concrete()
