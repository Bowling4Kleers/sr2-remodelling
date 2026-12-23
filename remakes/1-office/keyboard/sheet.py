"""Contact sheet of proof renders: python sheet.py out.png a.png b.png ..."""
import sys;from PIL import Image
f=[Image.open(p).convert('RGB') for p in sys.argv[2:]];n=2 if len(f)<=6 else 3;w=1000 if n==2 else 760
f=[i.resize((w,round(i.height*w/i.width))) for i in f];R=[f[k:k+n] for k in range(0,len(f),n)];S=Image.new('RGB',(n*w,sum(max(i.height for i in r) for r in R)));y=0
for r in R:
 for k,i in enumerate(r):S.paste(i,(k*w,y))
 y+=max(i.height for i in r)
S.save(sys.argv[1])
