"""Hands in a finished model: its build scripts, its pictures and its status, checked, and with --send as a pull request.
 python tools/hand_in.py PROP_FOLDER [GROUP/NAME] [--by LOGIN] [--send] [--note TEXT] [--fixes] [options of tools/pictures.py]
PROP_FOLDER is the folder in realistic-model-remaster/props. GROUP/NAME is only needed if the plan did not come from tools/start.py.
--fixes hands it in as not finished yet; --note then says what is open. Without --send everything is prepared for you to look at.
realistic-model-remaster runs this by itself after `finish` when its rules.json names it: "hand_in": "../sr2-remodelling/tools/hand_in.py"."""
import json,os,re,shutil,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import proof,repeats
R=Path(__file__).resolve().parent.parent;REPO='genesisdone/sr2-remodelling'
PRIVATE=re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+[^\\/'\"\n]+|/(?:home|Users)/[^/'\"\s]+")
def scripts(src,to):
    """Copies what rebuilds a model: every .py, model.json, fit.json, plan.json. Folder paths of this computer are taken out."""
    src,to=Path(src),Path(to);to.mkdir(parents=True,exist_ok=True);L=[p for p in sorted(src.glob('*.py')) if p.is_file()]+[src/n for n in('model.json','fit.json','plan.json') if (src/n).is_file()]
    for p in L:(to/p.name).write_text(PRIVATE.sub('HOME',p.read_text(encoding='utf8')),encoding='utf8',newline='\n')
    for p in to.glob('*.py'):
        if p.name not in {q.name for q in L}:p.unlink() # a script the model no longer uses
    return [p.name for p in L]
def run(*a,**k):return subprocess.run([str(x) for x in a],cwd=R,text=True,encoding='utf8',errors='replace',**k)
def blender():
    for b in(os.environ.get('BLENDER'),shutil.which('blender'),*sorted(Path('C:/Program Files/Blender Foundation').glob('*/blender.exe'),reverse=True),'/Applications/Blender.app/Contents/MacOS/Blender'):
        if b and Path(b).is_file():return b
    sys.exit('Blender not found. Set BLENDER to its path')
def main(a):
    o={}
    for n in('--by','--note','--views','--turn','--original','--first'):
        if n in a:i=a.index(n);o[n]=a[i+1];del a[i:i+2]
    flags={x for x in a if x.startswith('--')};a=[x for x in a if x not in flags]
    if not a or flags-{'--send','--fixes','--wall'}:sys.exit(__doc__)
    src=Path(a[0]).resolve();plan=json.loads((src/'plan.json').read_text(encoding='utf8')) if (src/'plan.json').is_file() else {};k=a[1] if len(a)>1 else plan.get('remake')
    if not k:sys.exit('Say which model this is: GROUP/NAME or SR2-00123')
    by=o.get('--by') or run('gh','api','user','-q','.login',capture_output=True).stdout.strip()
    if not by:sys.exit('Give your GitHub name with --by')
    w=repeats.refuse(k,built=repeats.load('state.json'))
    if w:sys.exit('Not handed in: '+w)
    d=R/'remakes'/k;new=not d.exists();before=json.loads((d/'status.json').read_text(encoding='utf8')).get('pictures',[]) if (d/'status.json').is_file() else [];C=json.loads((src/'model.json').read_text(encoding='utf8'));print('scripts:',*scripts(src,d))
    b=[] if '--fixes' in flags else proof.make(src,d,src.parent.parent if (src.parent.parent/'checks/match_check.py').is_file() else None)
    if b:sys.exit('Not finished: every part must be compared with a photo of the real one first.\n  - '+'\n  - '.join(b))
    q=[x for n in('--views','--turn') if n in o for x in(n,o[n])]+[x for n in('--original','--first') if n in o for x in(n,Path(o[n]).resolve())]
    if run(blender(),'-b','--factory-startup','--python','tools/pictures.py','--',d,src/'game',*q,*(['--wall'] if '--wall' in flags else []),capture_output=True).returncode or not (d/'status.json').is_file():sys.exit('The pictures failed. Run tools/pictures.py by hand to see why')
    s=json.loads((d/'status.json').read_text(encoding='utf8'));s['pictures']+=[x for x in before if x.startswith(('original_','first_')) and x not in s['pictures'] and (d/x).is_file()];s.update(what=k,by=by,status='fixes' if '--fixes' in flags else 'finished',note=o.get('--note',s.get('note','')));s['class']=C.get('class','');s.update({n:C[n] for n in('budget_why',) if n in C})
    (d/'status.json').write_text(json.dumps(s,indent=1,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')
    if run(sys.executable,'-X','utf8','tools/check_remake.py',d).returncode:sys.exit(f'Not sent. Repair what is listed. The folder is {d.relative_to(R).as_posix()}')
    print(len(s['pictures']),'pictures in',d.relative_to(R).as_posix(),'- look at every one of them')
    if '--send' not in flags:return print('Ready. Send it with --send, or open a pull request yourself')
    claims=json.loads((R/'data/claims.json').read_text(encoding='utf8'));n=claims.get(k,{}).get('issue');branch='model-'+k.replace('/','-');was=run('git','branch','--show-current',capture_output=True).stdout.strip()
    if run('git','switch','-C',branch).returncode:sys.exit('git could not start a branch')
    run('git','add','--',d,check=True);run('git','commit','-m',('Add ' if new else 'Update ')+k,'--',d,check=True)
    try:
        body=f'{k}: finished, all checks pass, pictures looked at.'+(f'\n\nCloses #{n}' if n else '');r=run('gh','pr','create','--repo',REPO,'--title',('Add ' if new else 'Update ')+k,'--body',body,'--head',f'{by}:{branch}') if not run('git','push','-u','--force-with-lease',mine(by),branch).returncode else None
        if r is None or r.returncode:sys.exit('Not sent: git push or gh pr create failed, see above. The commit is on branch '+branch)
    finally:run('git','switch',was or 'main')
def mine(by):
    """The remote of the person's own copy (fork) of this repository; made on the first run."""
    L=run('git','remote','-v',capture_output=True).stdout
    for x in L.splitlines():
        if re.search(rf'[:/]{re.escape(by)}/sr2-remodelling(\.git)?\s',x,re.I):return x.split()[0]
    run('gh','repo','fork',REPO,'--remote','--remote-name','mine',check=True);return 'mine'
def test():
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        a,b=Path(t)/'a',Path(t)/'b';a.mkdir();b.mkdir();(a/'shape.py').write_text("P='C:/Users/some one/x/y.png'\nQ='/home/me/z'\n");(a/'model.json').write_text('{"f":"C:\\\\Users\\\\me\\\\b.png"}');(a/'review.json').write_text('{}');(b/'gone.py').write_text('')
        assert scripts(a,b)==['shape.py','model.json'] and {p.name for p in b.iterdir()}=={'shape.py','model.json'};x=(b/'shape.py').read_text();assert x=="P='HOME/x/y.png'\nQ='HOME/z'\n",x;assert json.loads((b/'model.json').read_text())['f']=='HOME\\b.png'
    print('self test ok')
if __name__=='__main__':test() if sys.argv[1:]==['--test'] else main(sys.argv[1:])
