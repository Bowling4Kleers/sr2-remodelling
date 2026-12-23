"""blender -b --python where.py -- word [word]  middle and size of every part whose name holds the word, millimetres"""
import sys;from pathlib import Path
src=Path('clay.py').read_text(encoding='utf8').split('for l in')[0]
exec(compile(src,'clay','exec'));start(0);chair();v=np.array(V)
for n,a,b in parts:
 if any(w in n for w in sys.argv[sys.argv.index('--')+1:]):print('PART',n,((v[a:b].min(0)+v[a:b].max(0))/2).round(1).tolist(),(v[a:b].max(0)-v[a:b].min(0)).round(1).tolist())
