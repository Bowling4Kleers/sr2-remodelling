"""Ward: wide-mouth cone flask, 2 litre class, brown wash in the foot, tape round the neck. Millimetres, origin in the middle of the foot, print toward -y.
Outer size from the game mesh; form, print and liquid from the photographed Kimax 26650 and Pyrex 5100 flasks."""
exec(compile((K/"steel_file.py").read_text(encoding="utf8"),"steel_file.py","exec"))
exec(compile((K/"vessel.py").read_text(encoding="utf8"),"vessel.py","exec"))
PROF=[(24,2.7,0),(66.5,0,3),(75.4,3.4,1),(80,13.6,3),(79.4,19.2,1),(35.7,135.6,2),(29.5,158,3),(32.4,197,0),(35.5,203.5,3),(33.6,206,2),(31,203.2,1),(28.2,186,0),(27.2,158,3),(27.9,151.8,0),(76.8,20,2),(77.6,14.2,1),(76.2,9.6,0),(73,6.4,1),(68,5,3),(26,6.8,0)]
def model():
 g=Vessel(PROF)
 with part('glass'):g.skin('wall','glass',1.3,cones=((19.2,158,79.4,29.5),))
 g.liquid('liquid','brown',27)
 g.wrap('tape','tape',-41,46,163,182,off=.25,dens=2.2)
 if lod<3: # the end that came loose, folded back on itself
  a=np.radians(46-90);r=29.95;t=np.array([-sin(a),cos(a),0]);o=np.array([cos(a),sin(a),0]);p=[r*o+k*t+h*o for k,h in((0,0),(2.2,.9),(3.6,2.6),(3.,4.4),(1.3,5.2))]
  L=np.array([((q-r*o)@t,(q-r*o)@o) for q in p]);d=np.gradient(L,axis=0);e=np.c_[-d[:,1],d[:,0]]/np.hypot(*d.T)[:,None]*.3;q=np.vstack([L,(L+e)[::-1],L[:1]])
  with part('tape_end',2):along('e','tape',q,[r*o+A(0,0,181.6),r*o+A(0,0,163.2)],t,least=(2,11),tol=.01,dens=2.2)
