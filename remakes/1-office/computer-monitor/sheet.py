"""Contact sheet of proof renders: python sheet.py out.png a.png b.png ..."""
import sys;from PIL import Image
f=[Image.open(p).convert('RGB') for p in sys.argv[2:]];n=2 if len(f)<=4 else 3;w=760
f=[i.resize((w,round(i.height*w/i.width))) for i in f];h=max(i.height for i in f);S=Image.new('RGB',(n*w,-(-len(f)//n)*h))
for k,i in enumerate(f):S.paste(i,(k%n*w,k//n*h))
S.save(sys.argv[1])
