"""Waiting bench of the visitor hall: two bays of leaned back, hollowed plank seat, front rail, closed base with skirting, between three solid uprights with a level arm step. Millimetres, front toward -y, floor at z 0. Outline is the old model's."""
PIECE=3200 # one strip round each upright: cut in two, the far levels cut it at another corner
XC=(-2184.,-5.,2184.);BAY=((-2154.6,-34.4),(24.4,2154.6))
def upright(i,x):
 "Solid panel 60 thick; arm step at 623, leaned post behind it."
 q=[(-271,0),(-271,374),(-288,623),(153.5,623),(195,987),(288,987),(288,0)];m=(5,2,1,1)[lod];L=rounded(q,(.5,40,17,8,7,5,.5),m) if lod<2 else rounded(q,(.01,.01,14 if lod<3 else .01,.01,.01,.01,.01),1)
 if lod>1:L=np.array([p for j,p in enumerate(L[:-1]) if not j or np.linalg.norm(p-L[j-1])>.2]);L=np.vstack([L,L[:1]])
 with part(f'upright{i}'):plate('u','post',L,60,Fr((x-30,0,0),(0,1,0),(0,0,1)),2.6,dens=.95 if i!=1 else .8)
def dip(x,y,b):
 "Hollows worn by sitters, two on each seat."
 a,c=BAY[b];t=(x-a)/(c-a);d=2.+6.*(np.exp(-((t-.27)/.13)**2)+(.8 if b else 1.)*np.exp(-((t-.74)/.14)**2));return d*np.interp(y,(-253,-215,-150,-60,40,110,163),(0,.3,.85,1,.75,.35,0))*np.clip(np.minimum(t,1-t)/.06,0,1)
def bay(b):
 a,c=BAY[b];E=A(a,c);n=(13,7,4,2)[lod];X=np.linspace(a,c,n)
 def strip(name,kind,S,X=E,f=None,**k):
  P=np.array([np.column_stack([X,np.full(len(X),float(y)),z-(dip(X,y,b) if f else 0*X)]) for y,z in S]);sheet(name,kind,P,tol=.01,rows=range(len(S)),grain='u',even=True,**k)
 with part(f'bay{b}',orient=False):
  if 1:
   SK=[(-239,2),(-239,66),(-235.4,70.6),(-231,71)] if lod<1 else [(-239,2),(-239,70),(-231,71)]
   RA=[(-231,415),(-255.6,415),(-258,417.4),(-258,460),(-254.,463.6)] if lod<1 else [(-231,415),(-258,415),(-258,464)]
   SE=[(-254.,463.6),(-260,464),(-262,466),(-262,489),(-259.6,495),(-253,498)] if lod<1 else [(-258,464),(-262,466),(-262,492),(-253,498)];Y=(-253,-215,-150,-60,40,110,163) if lod<1 else (-253,-150,20,163) if lod<2 else (-253,-60,163) if lod<3 else (-253,163)
   CA=[(204.5,922),(200.4,923.8),(198.8,928.4)]+[(212.5+13.7*cos(t),934.7+13.7*sin(t)) for t in np.linspace(pi,pi/2,6)]+[(270.3+13.7*cos(t),934.7+13.7*sin(t)) for t in np.linspace(pi/2,0,6)]+[(283.4,926),(280,922)] if lod<1 else [(204.5,922),(199,926),(201,941),(213,948.4),(272,948.4),(284,938),(280,922)] if lod<2 else [(204.5,922),(199,932),(211,948.4),(274,948.4),(284,936),(280,922)] if lod<3 else [(204.5,922),(201,947),(282,947),(280,922)]
   strip('skirt','foot',SK);strip('riser','oak',[SK[-1],RA[0]]);strip('rail','oak',RA);strip('nose','oak',SE,dens=1.15);strip('seat','oak',[(y,498.) for y in Y],X,1,dens=1.15);strip('back','oak',[(163,498),CA[0]],dens=1.15);strip('cap','cap',CA,dens=1.1);strip('rear','oak',[CA[-1],(280,2)],dens=.6);f=SK[0][0]
  g=280.;q=A((a,f),(c,f),(c,g),(a,g));poly('floor','raw',np.column_stack([q,np.full(4,2.)]),q*A(1,-1),dens=.42)
def model():
 for i,x in enumerate(XC):upright(i,x)
 bay(0);bay(1)
