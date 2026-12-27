"""Twin-wheel plastic castor after Blickle LKDB-PUA 75G (wheels 75 x 15, 55 wide over both, 83 high to the top of the hex, offset 24, pin M10).
Read by shape files: exec(compile(open('../../twin.py').read(),...)); twin(n,f) puts one under a post, f = frame on the floor below the pin, wheel to the back of f.x. Sheet with the plastic must be current."""
def twin(n,f,kind='caster',pin='zinc',far=3):
 o=f(-24,0,37.5);X=Fr(o,f.x,f.z)
 for s in(-1,1): # wheel: soft round tread, disc sunk 1 mm inside its rim
  g=X if s>0 else Fr(X.o,X.x,-X.y)
  with part(f'wheel{n}{s}',far):turn('w',kind,[(0,12.5),(31,12.5),(35.6,13.4),(37.5,16.6),(37.5,20.4),(36.2,24.4),(33.2,27.),(30.6,27.5),(29.6,26.5),(0,26.5)],g,32,tol=(1.,1.,1.,1.3)[lod])
 with part(f'body{n}',2): # nylon block between the wheels, round over the top, straight and open below
  a=np.radians(np.linspace(-19,199,19));L=np.stack([36.4*np.cos(a),36.4*np.sin(a)],-1);L=np.vstack([L,L[:1]]);plate('b',kind,L,23,X.at(0,0,-11.5),(1.2 if lod<2 else 0),tol=1.2)
 with part(f'neck{n}',far):turn('n',kind,[(9.75,52),(9.75,74.6),(8.6,76),(5.4,76)],f,20,tol=1.)
 bolt(f'stem{n}',f.at(0,0,75.6),12.,7.4,False,pin,upto=2)
