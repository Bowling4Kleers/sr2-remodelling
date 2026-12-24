"""Red steel fire hose cabinet, door shut. Millimetres, front toward -y, wall at y 134, lower edge on z 0. Outer sizes, handle, lock and words sit where the old model has them; frame, gap, hinges and folded edges follow the photos."""
CZ=397.7;WI,HE=805.,795.4
def rim(w,h,R,i,n=6):return ring(w-2*i,h-2*i,max(R-i,.5),n)
def loops(rows,R):return np.array([np.stack([q[:,0],q[:,0]*0+y,CZ+q[:,1]],1) for i,y in rows for q in[rim(WI,HE,R,i)]])
def model():
 with part('box'):
  P=loops([(1.5,134),(0,132.5),(0,-129),(1.2,-131.8),(4,-133)],4.);r,c=sheet('side','red',P,grain='u',tol=.8,even=True);q=P[0][c[:-1]];poly('back','red',q,np.stack([-q[:,0],q[:,2]],1),dens=.35)
  P=loops([(4,-133),(6.5,-133),(19,-133),(20.5,-131.5),(20.5,-118),(36,-118)],4.);sheet('frame','red',P,grain='u',tol=.8,even=True,least=(4,5),dens=1.2,rows=range(6) if lod<1 else (0,2,4,5) if lod<3 else (0,2,5))
 with part('door',face=(0,-1,0)):
  P=loops([(23.2,-114),(23.2,-132),(24.2,-134.2),(26.6,-135)],26.);r,c=sheet('edge','red',P,grain='u',tol=.8,even=True,least=(2,5),dens=1.2);q=P[-1][c[:-1]];poly('face','red',q,np.stack([q[:,0],q[:,2]],1),dens=1.25)
 for i,z in enumerate((118.,640.)): # three knuckles on one pin
  a=5.6;k=[(0,0),(3.2,0),(3.2,1.6),(a-.6,1.6),(a,2.2),(a,26),(a-1.1,26.6),(a,27.2),(a,52),(a-1.1,52.6),(a,53.2),(a,76.8),(a-.6,77.4),(3.2,77.4),(3.2,79),(0,79)]
  with part(f'hinge{i}',3,share='hinge'):turn('pin','red',k,Fr((380.8,-136.4,z)),n=16,dens=1.4,tol=.8)
 t=np.linspace(0,pi/2,6);h=[(-137.6,158.),(-137.6,174.)]+[(-137.6-9*(1-cos(a)),174.+9*sin(a)) for a in t[1:]]+[(-157.-11*sin(a),192.+20*(1-cos(a))) for a in t]+[(-169.6,240.),(-170.6,275.5)]
 path=[(-298.,y,z) for y,z in h]+[(-298.,y,551.-z) for y,z in h[-2::-1]];s=ring(26,5,1.6,3)
 with part('handle'):along('strap','black',s if lod<2 else ring(26,5,0,1),path,(1,0,0),tol=(.8,.8,.3,.8)[lod],dens=1.6,least=(2 if lod<3 else 4,5))
 for i,z in enumerate((166.,385.)):rivet(f'stud{i}',Fr((-298.,-139.9,z),(1,0,0),(0,0,1)),5.4,3.4,'chrome',2)
 with part('lock'):turn('body','chrome',[(21,2),(21,-2.6),(19.4,-4.4),(13,-5.4),(11.6,-5.4),(10.6,-11.),(9.4,-12.),(0,-12.)] if lod<2 else [(21,2),(21,-3.),(11,-5.4),(10,-12),(0,-12.)],Fr((-304.,-135.,97.7),(1,0,0),(0,0,-1)),n=24,dens=1.8)
