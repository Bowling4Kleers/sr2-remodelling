"""Place chart rectangles in a square atlas at the largest scale that fits."""
def pack(rects,size,gap=5):
 """rects: {name:(w,h)} in mm. Returns pixels per mm and {name:(x,y)} lower left corners in pixels."""
 names=sorted(rects,key=lambda k:(-rects[k][1],-rects[k][0]))
 def attempt(s):
  sky=[(0,0,size)];out={}
  for k in names:
   w=int(rects[k][0]*s)+2*gap+1;h=int(rects[k][1]*s)+2*gap+1;best=None
   for i in range(len(sky)):
    x=sky[i][0]
    if x+w>size:break
    y=0;j=i
    while j<len(sky) and sky[j][0]<x+w:y=max(y,sky[j][1]);j+=1
    if y+h<=size and (best is None or (y+h,x)<best[:2]):best=(y+h,x,y)
   if best is None:return None
   top,x,y=best;out[k]=(x+gap,y+gap);new=[]
   for a,b,c in sky:
    if c<=x or a>=x+w:new.append((a,b,c));continue
    if a<x:new.append((a,b,x))
    if c>x+w:new.append((x+w,b,c))
   new.append((x,top,x+w));new.sort();sky=new
  return out
 lo,hi=.5,40.
 for _ in range(14):
  mid=(lo+hi)/2;r=attempt(mid)
  if r:lo=mid;keep=r
  else:hi=mid
 return lo,keep
