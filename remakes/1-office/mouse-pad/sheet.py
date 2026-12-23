"""Contact sheet, rows packed tight: python sheet.py out.png a.png ..."""
import sys;from PIL import Image,ImageDraw
f=[Image.open(p).convert('RGB') for p in sys.argv[2:]];H=560;W=1900;rows=[[]]
f=[i.resize((round(i.width*H/i.height),H)) for i in f]
for i in f:
 if rows[-1] and sum(a.width for a in rows[-1])+i.width>W:rows.append([])
 rows[-1].append(i)
S=Image.new('RGB',(W,H*len(rows)));y=0
for r in rows:
 x=0
 for i in r:S.paste(i,(x,y));x+=i.width
 y+=H
S.save(sys.argv[1])
