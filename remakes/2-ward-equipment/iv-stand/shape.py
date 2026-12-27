"""IV stand of the prison ward. Millimetres, origin on the floor under the pole. x runs along the hooks and the upper base strip, z up.
Outline measured on SR2's IVrackLB01 (463 strips, 481 hook span, collar at 1229, height 2071); parts follow the assembly sheet of the Drive economy pole 13033 and photos of it and of the Clinton IV-40, the same build."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
LEAN=Fr((0,0,0),(1,0,-.0026),(0,1,0));TOP=2061.;BLUE='blue'
def strip(name,down,tilt=0):
 "Flat bar with two steps up to the feet; the lower one steps up by one thickness more, so all feet stand level."
 L=231.5;w=54.;half=[(0,17.5 if down else 22.5)]
 half+=([(131,17.5),(134,18.),(148,32.),(151,32.5)] if down else [(135,22.5),(138,23.),(148,32.),(151,32.5)])+[(L-27,32.5)]+[(L-27+27*sin(a),32.5) for a in np.linspace(0,pi/2,7)[1:]]
 half=half[:-6] # the half-round ends are plates of their own, so their paint is not pulled together
 h=np.array(half,float);P=np.vstack([h[:0:-1]*[-1,1],h]);X,Y=(A(1,0,0),A(0,1,0)) if not down else (A(0,1,0),A(-1,0,0))
 with part(name): # one closed piece: strap plus, near by, its two half-round ends with a flat texture place of their own
  along('s','white',ring(w,5,1.1,1),P[:,:1]*X+P[:,1:]*A(0,0,1),Y,tol=.8 if lod<2 else 1.,least=(5,5),dens=1.25,caps=False)
  if 1:
   t=np.linspace(-pi/2,pi/2,13);C_=range(0,13,(1,2,3,6)[lod])
   for i,s_ in enumerate((1,-1)):
    f=Fr(X*s_*(L-27)+A(0,0,30.),X*s_,np.cross(A(0,0,1),X*s_));sheet(f'e{i}','white',np.array([f(r*np.cos(t),r*np.sin(t),z) for r,z in((25.9,0),(27,1.1),(27,3.9),(25.9,5))]),M0,.01,'u',1.25,(2,2),even=True,rows=range(4) if lod<2 else (0,3),cols=C_)
    q=np.stack([25.9*np.cos(t),25.9*np.sin(t)],1)[list(C_)]
    for m,z in(('l',0.),('t',5.)):poly(f'e{i}{m}','white',f(q[:,0],q[:,1],z),q,dens=1.25)
def foot(i,x,y):
 f=W.at(x,y,0,40*i)
 # rubber foot with a stud, 30 across and 30 high; the stud goes through the strap into the cap nut
 with part(f'glide{i}',3):turn('g','rubber',[(0,0),(14.2,0),(15,.9),(15,29.3),(14.4,30),(4,30)],f,24,tol=1.1,dens=1.1)
 bolt(f'nut{i}',f.at(0,0,35),13,6.2,True,'zinc')
 with part(f'dome{i}',1):turn('d','zinc',[(5.7,7.4)]+[(5.4*cos(a),7.9+5.*sin(a)) for a in np.linspace(0,pi/2,6)],f.at(0,0,35),24,tol=.4)
def base():
 strip('strip_lower',5.);strip('strip_upper',0)
 for i,(x,y) in enumerate(((204,0),(0,204),(-204,0),(0,-204))):foot(i,x,y)
 with part('dished',1):turn('w','zinc',[(5,13.6),(20.6,13.9),(22.4,14.4),(22.4,15.8),(20,15.1),(5,15.1)],W,28)
 with part('leg_pin',0):turn('p','dark',[(2.6,19.8),(2.6,27.4),(2.1,28.),(0,28.)],W.at(0,27.2,0,0),12)
 bolt('middle',Fr((0,0,13.8),(1,0,0),(0,-1,0)),15.875,7.1,False,'zinc')
def pole():
 "Post 35 across as the maker gives it; the other widths are taken from its width on the maker's photo: upper tube 26, hook tube 30, collar 41.5 by 60, ring 37.5 by 33."
 f=LEAN
 with part('lower'):turn('t',BLUE,[(15.8,24.2),(17.5,24.2),(17.5,1246)],f,28,grain='v',tol=.7,least=8)
 with part('sticker',1):label('s','foil',f,17.5,190,34,14,-1.9)
 # screw type lock collar: one plain ring with broken edges, the upper tube slides out of its recessed top
 with part('collar',3):turn('g','plastic',[(17.5,1227),(19.9,1227),(20.75,1227.9),(20.75,1285.8),(20.,1287),(17.4,1287),(16.6,1286),(16.6,1281),(13,1281)],f,40,tol=.7,least=8,dens=1.5)
 with part('upper'):turn('u',BLUE,[(13,1276),(13,1960)],f,24,grain='v',tol=.7,least=7,dens=1.1)
 # removable hook top: tube over the upper tube, plastic plug in its top, plastic ring round its lower end, two snap pins
 with part('head'):turn('h',BLUE,[(15,1950),(15,2064)],f,28,grain='v',tol=.7,least=8,dens=1.3)
 with part('cap',3):turn('c','plastic',[(15.,2063.6),(15.4,2064.2),(15.4,2068.4),(14.5,2070.3),(12.6,2071),(0,2071)],f,28,tol=.7,least=8,dens=1.4)
 with part('head_ring',3):turn('r','plastic',[(13,1940),(17.9,1940),(18.75,1940.9),(18.75,1972.1),(18.,1973),(15.9,1973),(15.,1972.2)],f,40,tol=.7,least=8,dens=1.4)
 for s in(-1,1):
  g=Fr(f(s*15.,0,1990),(0,s,0),(0,0,1))
  with part(f'pin_hole{s}',0,orient=False):ring_(f'k','dark',g)
  rivet(f'button{s}',g,2.9,2.2,'brass',0)
def ring_(n,kind,g):
 "Edge of the hole the snap pin stands in."
 c=circle(4.1,n=12);X,Y=c[:,0],c[:,1];z=np.sqrt(15.**2-X**2)-15.+.12;P=g(X,Y,z)[:-1];poly(n,kind,P,c[:-1])
def label(n,kind,f,r,z,w,h,turn_):
 "Foil bent round the tube, a hair above the paint."
 a=np.linspace(-w/2/r,w/2/r,9)+turn_;R=r+.12;cur['face']=f(cos(turn_),sin(turn_),0)-f.o;sheet(n,kind,np.array([f(R*np.cos(a),R*np.sin(a),q) for q in(z+h/2,z-h/2)]),M0,.35,'u',1.8)
def hooks():
 "Ram's horn hooks: out, round and back up to just under the bar, a plastic cap on each end. The bars enter the tube in small welds."
 o=LEAN(0,0,2044.);R=46.;C=188.
 for s in(-1,1):
  dz=0 if s>0 else -1.5;t=np.radians(np.linspace(90,-180,28));q=np.vstack([[(13,0),(110,dz*.5)],np.stack([C+R*np.cos(t),dz-R+R*np.sin(t)],1),[(C-R,-R+5+dz),(C-R-.5*(s<0),-R+10+dz)]]);P=np.stack([o[0]+s*q[:,0],0*q[:,0],o[2]+q[:,1]],1)
  with part(f'hook{s}'):along('r',BLUE,ring(9.4,9.4,4.65,3),P,(0,1,0),caps=lod>2,tol=.5 if lod<1 else .9 if lod<2 else .7,least=(9 if lod<2 else 6,(10,8,5,4)[lod]),dens=1.4)
  with part(f'tip{s}',2):turn('t','vinyl',[(4.7,0),(7.7,0),(8.,.7),(7.9,8.),(7.5,8.5),(7.4,20.6),(6.6,25.),(4.4,28.6),(2.,29.9),(0,30)],Fr(P[-2]+A(0,0,-3),(1,0,0),(0,1,0)),20,tol=.8,least=5,dens=1.5)
  with part(f'hook_weld{s}',0):turn('w',BLUE,[(4.65,5.),(5.2,3.2),(6.6,1.),(7.6,-1.2),(7.8,-3.4)],Fr(o+A(s*14.9,0,0),(0,s,0),(0,0,1)),20,tol=1.)
def model():
 base();pole();hooks()
