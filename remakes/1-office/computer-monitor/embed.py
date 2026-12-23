from pathlib import Path
import shutil,struct,json,sys
D=Path(__file__).resolve().parent
def read(p):
 with open(p,'rb') as f:
  tag,v,n,l,kind=struct.unpack('<4s4I',f.read(20));assert tag==b'glTF' and v==2 and n==p.stat().st_size
  doc=json.loads(f.read(l));size,tag=struct.unpack('<II',f.read(8));blob=f.read();assert size==len(blob)
 return doc,blob
def part(d,b,i):
 v=d['bufferViews'][i];a=v.get('byteOffset',0)
 return b[a:a+v['byteLength']]
def pack(root,l):
 file=f'Tower_LOD{l}.glb'
 d,b=read(D/'game'/file)
 images={im['bufferView']:im['name'] for im in d['images']}
 data=bytearray()
 for i,v in enumerate(d['bufferViews']):
  p=part(d,b,i)
  if i in images:
   path=root/'game/textures'/(images[i]+'.png')
   if not path.exists():
    path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(p)
   p=path.read_bytes()
  v.update(byteOffset=len(data),byteLength=len(p))
  data.extend(p);data.extend(b'\0'*(-len(data)%4))
 d['buffers'][0]['byteLength']=len(data)
 raw=json.dumps(d,separators=(',',':')).encode()
 raw+=b' '*(-len(raw)%4)
 dest=root/'game'/file
 with open(dest.with_suffix('.tmp'),'wb') as f:
  f.write(struct.pack('<4s4I',b'glTF',2,28+len(raw)+len(data),len(raw),0x4e4f534a))
  f.write(raw);f.write(struct.pack('<II',len(data),0x004e4942));f.write(data)
 dest.with_suffix('.tmp').replace(dest)
 shutil.copyfile(D/'game/Tower.json',root/'game/Tower.json')
def compare(root,l,fault=False):
 file=f'Tower_LOD{l}.glb'
 orig,body=read(D/'game'/file)
 new,bin=read(root/'game'/file)
 assert all(orig[k]==new[k] for k in orig if k not in ('buffers','bufferViews'))
 images={im['bufferView']:im['name'] for im in new['images']}
 count=0
 for i,v in enumerate(orig['bufferViews']):
  if i in images:
   assert (root/'game/textures'/(images[i]+'.png')).read_bytes()==part(new,bin,i),'texture'
   if part(orig,body,i)!=part(new,bin,i):count+=1
  else:
   value=part(new,bin,i)
   if fault:value=value[1:]
   assert part(orig,body,i)==value,'geometry'
 assert count>0
 print(file,'changed images',count,'geometry + UV + indices identical',flush=True)
if __name__=='__main__':
 root=D/'Clean' if 'clean' in sys.argv else D
 for l in [int(q) for q in sys.argv if q.isdigit()]:
  pack(root,l);compare(root,l)
 try:compare(root,0,True)
 except AssertionError as e:assert str(e)=='geometry'
 else:raise AssertionError('damaged mesh accepted')
 print('Rejected corrupted vertex buffer')
