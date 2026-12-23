"""Ward wall cabinets (SR2 MP_CounterTopA05/A11, 3640 x 664 x 900). Millimetres, z 0 at the lower edge, wall at y 310, fronts look to -y.
Three welded steel laboratory cabinets after Kewaunee casework, hung in a row; doors, stiles and pulls stand where the game has them."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'));exec(compile((Path.cwd().parents[1]/'casework.py').read_text(encoding='utf8'),'casework.py','exec'))
M0=FT;PIECE=4000.;Z0,ZT=0.,900.
J=(-605.5,603.);X0,X1=-1820.,1820.
FR=((-1728,-1234),(-1183,-689),(-522,-28),(23,517),(689,1183),(1234,1728))
def case():
 boxes=((X0,J[0]-.35,FR[0],FR[1],0.),(J[0]+.35,J[1]-.35,FR[2],FR[3],-.8),(J[1]+.35,X1,FR[4],FR[5],0.))
 for i,(a,b,p,q,yo) in enumerate(boxes):
  shell(f'stile{i}a',a,p[0]+9,310. if i==0 else FY+9,Z0,ZT,yo);shell(f'stile{i}b',b,q[1]-9,310. if i==2 else FY+9,Z0,ZT,yo);rail(f'stile{i}m',p[1]-9,q[0]+9,Z0,ZT,yo)
  for k,(l,r) in enumerate((p,q)):rail(f'rail{i}{k}t',l+9,r-9,852,ZT,yo);rail(f'rail{i}{k}b',l+9,r-9,Z0,36,yo)
  c,w,g=(a+b)/2,b-a,Fr(((a+b)/2,yo/2,0),(1,0,0),(0,-1,0)) # under side: thin lips, floor set 12 mm up
  if lod<3:
   with part(f'under{i}',2,face=(0,0,-1)):
    o=box(w-.4,620+yo*0-.4);k=box(w-34,620-36);poly('lip',WH,g(o[:-1,0],o[:-1,1],0),o[:-1],[(g(k[:-1,0],k[:-1,1],0),k[:-1])],mat=CS);loops('step',WH,[(k,0.),(k,-12.)],g,CS);flat('floor','floor',g,k[:-1],-12.)
  else:
   with part(f'under{i}',face=(0,0,-1)):flat('floor','floor',g,box(w,620)[:-1],0.)
  with part(f'roof{i}',face=(0,0,1)):flat('r','roof',Fr((c,0,ZT),(1,0,0),(0,1,0)),box(w,620)[:-1],0.,CS,.75)
def fronts():
 for i,(a,b) in enumerate(FR):
  yo=-.8 if i in(2,3) else 0.;f=door(f'door{i}',a,b,27,861,out=.8 if yo else 0,turn=-.1 if i==1 else 0,ajar=3. if i==4 else 0,drop=1.1 if i==1 else 0);bow(f'pull{i}',f.at(-(b-a)/2+16.5,242.5-444,0,1.5 if i==2 else 0),119.)
  for k,q in enumerate((102,786)):hinge(i*2+k,b,q,yo)
def papers():
 with part('property',3,face=(0,-1,0)):flat('p_top','sticker',face(FR[0][0]+62,62,FY-16.12,1.2),rr(56,28,1.5,nn(2,1))[:-1],0,FT,1.4)
 for i,(x,z,w) in {1:(.62,.47,120),3:(.42,.72,96),5:(.5,.58,110)}.items():
  a,b=FR[i]
  with part(f'tape{i}',3,face=(0,-1,0)):flat('t_top','tape',face(a+(b-a)*x,27+834*z,FY-16.12-(.8 if i==3 else 0),(1.2,-1.6,2.1)[i//2]),rr(w,25,.3,1)[:-1],0,FT,1.2)
def model():case();fronts();papers()
