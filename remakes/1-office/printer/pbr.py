"""Pack original numeric material fields. C is sRGB 0..255. Other inputs are linear 0..1.
Height increases outward. The first array row corresponds to the top of the texture.
"""
from pathlib import Path
import cv2 as cv,numpy as np
def write_set(root,name,c,r,m,h,ao,depth=2.5,levels=4,slope=None,far=None):
    root=Path(root);maps=root/'maps';game=root/'game'/'textures'
    maps.mkdir(exist_ok=True,parents=True);game.mkdir(exist_ok=True,parents=True)
    if not name.isidentifier():raise ValueError('Use a material identifier')
    c=np.asarray(c);h=np.asarray(h,dtype='f')
    import sys;sys.path.insert(0,str(Path(__file__).resolve().parents[2]));import tone
    rule=tone.rules(root).get(name) # house color: see Models/Office/tone.py
    if rule:
        old=tone.BACKUP/(root.parent if root.name=='Clean' else root).name/(root.parent if root.name=='Clean' else root).parent.name/('Clean' if root.name=='Clean' else 'main')/'maps';old.mkdir(parents=True,exist_ok=True)
        cv.imwrite(str(old/(name+'_BaseColor.png')),np.uint8(np.clip(c,0,255))[:,:,::-1]);cl=old.parents[1]/'Clean/maps'/(name+'_BaseColor.png')
        c=tone.grade(c,rule,cv.resize(cv.imread(str(cl))[:,:,::-1],(c.shape[1],c.shape[0])) if 'wear' in rule and root.name!='Clean' and cl.is_file() else None)
    # far(color) paints what the shapes of LOD3 no longer has. The closer levels never see it.
    if rule and far:raw=np.uint8(np.clip(far(cv.imread(str(old/(name+'_BaseColor.png')))[:,:,::-1].astype('f')),0,255))
    elif rule:raw=cv.imread(str(old/(name+'_BaseColor.png')))[:,:,::-1]
    if rule:
        for i in range(levels): # tone.py starts from these when it runs again, so they have to follow a repaint
            a=raw if i>2 else cv.imread(str(old/(name+'_BaseColor.png')))[:,:,::-1];b=old.parent/'game/textures'/f'{name}_LOD{i}_BaseColor.png';b.parent.mkdir(parents=True,exist_ok=True);cv.imwrite(str(b),cv.resize(a,(a.shape[1]>>i,a.shape[0]>>i),interpolation=cv.INTER_AREA)[:,:,::-1])
    if c.shape!=h.shape+(3,) or h.ndim!=2 or not np.ptp(h)>0:raise ValueError('Check color and height fields')
    if min(h.shape)<2**max(1,levels-1):raise ValueError('Insufficient size for mip chain')
    def unit(a):return a/np.maximum(1e-6,np.linalg.norm(a,axis=2,keepdims=True))
    def enc(n):return np.uint8(np.rint(127.5+127.5*unit(n)))
    def put(p,img):
        if p.exists() and p.parent.name not in ("maps","textures"):raise FileExistsError(p)
        if not cv.imwrite(str(p),img[:,:,::-1] if img.ndim==3 else img):raise IOError(p)
    dy,dx=np.gradient(cv.GaussianBlur(h,(0,0),.62))
    # slope carries scanned relief (x, y over z, OpenGL up), added to the relief of the height field.
    sx,sy=(slope[...,0],slope[...,1]) if slope is not None else (0,0)
    normal=enc(np.dstack([-dx*depth+sx,dy*depth+sy,np.ones_like(dx)]))
    pack=np.dstack([np.broadcast_to(a,h.shape) for a in (ao,r,m)])
    if not all(np.isfinite(a).all() for a in (h,pack,c)):raise ValueError('Non-finite input')
    orm=np.uint8(np.rint(255*np.clip(pack,0,1)))
    put(maps/(name+'_Height.png'),np.uint16(np.clip(h,0,1)*65535))
    for i,k in enumerate(('AO','Roughness','Metallic')):put(maps/(name+'_'+k+'.png'),orm[:,:,i])
    for k,img in [('BaseColor',np.uint8(np.clip(c,0,255))),('NormalGL',normal),('ORM',orm)]:
        put(maps/(name+'_'+k+'.png'),img)
        for i in range(levels):
            if i==3 and far and k=='BaseColor':img=np.uint8(np.clip(far(img.astype('f')),0,255))
            small=img if not i else cv.resize(img,(img.shape[1]>>i,img.shape[0]>>i),interpolation=cv.INTER_AREA)
            if i and k=='NormalGL':small=enc(small.astype('f')/127.5-1)
            put(game/f'{name}_LOD{i}_{k}.png',small)

