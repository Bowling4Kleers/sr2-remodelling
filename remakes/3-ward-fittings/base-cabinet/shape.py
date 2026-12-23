"""Ward base cabinets (SR2 MP_CounterBottomA08/A16, 3788 x 659 x 892). Millimetres, floor at z 0, wall at y 310, fronts look to -y.
Three welded steel laboratory cabinets after Kewaunee casework, on levelling feet, under one laminate counter; every front, stile and pull stands where the game has it."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'));exec(compile((Path.cwd().parents[1]/'casework.py').read_text(encoding='utf8'),'casework.py','exec'))
M0=FT;PIECE=4000.;Z0,ZT=9.,853.
J=(-599.,602.);X0,X1=-1855.,1855.
FR=((-1720,-1226),(-1175,-681),(-517,-23),(28,522),(682,1176),(1228,1722))
def case():
 boxes=((X0,J[0]-.35,FR[0],FR[1],0.),(J[0]+.35,J[1]-.35,FR[2],FR[3],-.9),(J[1]+.35,X1,FR[4],FR[5],0.))
 for i,(a,b,p,q,yo) in enumerate(boxes):
  shell(f'stile{i}a',a,p[0]+9,310. if i==0 else FY+9,Z0,ZT,yo);shell(f'stile{i}b',b,q[1]-9,310. if i==2 else FY+9,Z0,ZT,yo);rail(f'stile{i}m',p[1]-9,q[0]+9,Z0,ZT,yo)
  for k,(l,r) in enumerate((p,q)):
   rail(f'rail{i}{k}t',l+9,r-9,808,ZT,yo);rail(f'rail{i}{k}b',l+9,r-9,Z0,45,yo,1)
   if i!=1:rail(f'rail{i}{k}m',l+9,r-9,558,608,yo)
 with part('floor',face=(0,0,-1)):L=np.array([(X0+3,-306),(X1-3,-306),(X1-3,309),(X0+3,309)],float);poly('f','under',np.array([(x,y,Z0+(4 if lod<2 else 0)) for x,y in L]),L,mat=CS,dens=1.1)
 for i,x in enumerate((X0+44,J[0]-44,J[0]+44,J[1]-44,J[1]+44,X1-44)):
  with part(f'foot{i}',2):turn('f','rubber',[(16,Z0+4),(16,0)],Fr((x,FY+42,0),(1,0,0),(0,1,0)),16,tol=1.)
def fronts():
 h=0
 for i,(a,b) in enumerate(FR):
  tall=i in(2,3);z=817 if tall else 567;yo=-.9 if tall else 0.
  f=door(f'door{i}',a,b,36,z,out=.9 if tall else 0,turn=-.18 if i==0 else 0,drop=1.4 if i==0 else 0);bow(f'pull{i}',f.at(-(b-a)/2+17,(596 if tall else 346)-(36+z)/2))
  for q in((78,426,775) if tall else (80,523)):hinge(h,b,q,yo);h+=1
  if tall:
   if i==2:lock('lock',f.at(-(b-a)/2+30,266),9.5,3.4)
   continue
  o=9. if i==4 else 0.;f=door(f'drawer{i}',a,b,599,817,out=o,turn=.12 if i==1 else 0);bow(f'dpull{i}',f.at(0,43.5,turn=90),111.)
  if o and lod<3: # this one was not pushed home: a dark slot and the side of its box
   with part('slot',2,face=(0,-1,0)):flat('s','dark',face((a+b)/2,708,FY-.6),box(478,198)[:-1],dens=2.)
   with part('drawer_box',2):loops('b','plain',[(rr(462,184,2,nn(2,1)),0.),(rr(462,184,2,nn(2,1)),9.6)],face((a+b)/2,708,FY-.4),CS,corners=False)
def counter():
 x0,x1,y0,y1=-1895.,1893.,-349.,310.;r=5.;n=nn(4,2,1,0)
 def edge(d,cut=False):
  e=max(r-d,.6);c=lambda cx,cy,a:[(cx+e*np.cos(t),cy+e*np.sin(t)) for t in np.linspace(a,a+pi/2,n+1)] if n else [(cx+e*np.sign(np.cos(a+pi/4)),cy-e)]
  return np.array([(x0+d,y1)]+c(x0+r,y0+r,pi)+([(q,y0+d) for q in(-947,0,947)] if cut else [])+c(x1-r,y0+r,-pi/2)+[(x1-d,y1)])
 def band(name,kind,rows,up=3,dens=1.):
  P=np.array([[(x,y,z) for x,y in edge(d,True)] for d,z in rows])[::-1];q=[0,n+1,n+2,n+3,n+4,n+5,2*n+6] # own strip for each side and each length of the front
  with part(name,up):
   for k,(a,b) in enumerate(zip(q,q[1:])):sheet(f'b{k}',kind,P[:,a:b+1],CS,.2 if lod<1 else 1.,least=(2,2),dens=dens)
 band('edge','edge',[(1.,892),(.3,891.7),(0,891),(0,870.5)])
 band('build','build',[(0,870.5),(2.2,870.5),(2.2,853.)])
 with part('below',face=(0,0,-1)):o,q=edge(2.2),edge(38.5)[[0,(n+1)//2+1,-(n+1)//2-2,-1]] if n else edge(38.5);L=np.vstack([o,q[::-1]]);poly('b','under',np.column_stack([L,np.full(len(L),853.)]),L,mat=CS,dens=2.4)
 E_=edge(1. if lod<3 else 0.);m=len(E_)//2
 for s,L in((0,np.vstack([E_[:m],[(-.2,y0+1),(-.2,y1)]])),(1,np.vstack([[(.2,y1),(.2,y0+1)],E_[m:]]))):
  with part(f'top{s}',face=(0,0,1)):poly('t','laminate',np.column_stack([L,np.full(len(L),892.)]),L,mat=CS)
 with part('bead',2,face=(0,-.7,.7)):p=((303.5,892.05),(306.4,893.3),(308.7,896.),(310.,899.2));[sheet(f'b{i}','sealant',np.array([[(x,y,z) for x in(x0+1+i*947,x0+1+min((i+1)*947,3786))] for y,z in p]),CS,.5,least=(2,2),dens=1.3) for i in range(4)]
def papers():
 with part('property',3,face=(-1,0,0)):g=Fr((X0-.12,-250,760),(0,-1,0),(0,0,1)).at(turn=-1.5);flat('p_top','sticker',g,rr(56,28,1.5,nn(2,1))[:-1],0,FT,1.4)
 for i,(x,y,t) in {0:(-150,-52,1.5),4:(-120,-60,-2.),5:(-140,-50,.8)}.items():
  a,b=FR[i]
  with part(f'tape{i}',3,face=(0,-1,0)):flat('t_top','tape',face((a+b)/2+x,708+y+(-1.4 if 0 else 0),FY-16.12-(9 if i==4 else 0),t),rr(74,19,.3,1)[:-1],0,FT,1.3)
def model():case();fronts();counter();papers()
