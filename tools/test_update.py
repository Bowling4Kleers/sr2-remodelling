"""python tools/test_update.py"""
import datetime as dt
from update import settle,targets,count,notes
T=dt.date(2027,1,30);plans={'8-a/lamp':dict(plan='draft',models=[1,2]),'8-a/bed':dict(plan='draft',models=[3]),'1-o/chair':dict(plan='ready',models=[4],ours=1)};ids=set(range(1,10))
def I(n,t,u='amy',up='2027-01-29',b=''):return dict(number=n,title=t,body=b,user=dict(login=u),updated_at=up+'T00:00:00Z',created_at=up+'T00:00:00Z',labels=[])
def run(L,P={}):
    C,A=settle(L,plans,ids,P,T);return C,{i['number']:w for i,w,_ in A}
C,A=run([I(1,'Claim: 8-a/lamp'),I(2,'Claim: 8-a/lamp','bob')]);assert A=={1:'claimed',2:'taken'} and C['8-a/lamp']['by']=='amy'
C,A=run([I(2,'Claim: 8-a/lamp','bob'),I(1,'Claim: 8-a/lamp')]);assert C['8-a/lamp']['by']=='amy','oldest wins whatever the order'
C,A=run([I(1,'Claim: SR2-2'),I(2,'Claim: 8-a/lamp','bob')]);assert A[2]=='taken','a plan whose model is taken'
C,A=run([I(1,'Claim: 8-a/lamp'),I(2,'claim SR2-00001','bob')]);assert A[2]=='taken','a model whose plan is taken'
C,A=run([I(1,'Claim: 1-o/chair')]);assert A[1]=='taken','ours'
C,A=run([I(1,'Claim: SR2-00004')]);assert A[1]=='taken','model of ours'
C,A=run([I(1,'Claim: a nice lamp'),I(2,'Claim: SR2-99999')]);assert set(A.values())=={'unclear'}
C,A=run([I(1,'Claim','amy',b=' '.join(f'SR2-{i}' for i in range(5,10))+' 8-a/bed')]);assert A[1]=='unclear','more than five'
C,A=run([I(1,'Claim: 8-a/lamp',up='2027-01-01'),I(2,'Claim: 8-a/lamp','bob')]);assert A=={1:'stale',2:'claimed'}
C,A=run([I(1,'Claim: 8-a/bed')],{'8-a/bed':dict(status='finished')});assert A[1]=='taken','finished'
assert targets('x; $(rm) `8-a/lamp` SR2-7',plans,ids)==(['8-a/lamp','SR2-00007'],[])
rows=[[i,'n',0] for i in range(1,9)]+[[9,'far',1]];s=count(rows,{1},plans,{'8-a/lamp':dict(status='finished'),'SR2-00009':dict(status='finished')},{'8-a/bed':{}})
assert s==dict(models=8,finished=2,built=2,planned=4,claimed=1,percent=25.0),s
s=count(rows,{1},plans,{'8-a/lamp':dict(status='finished')},{},{2:7});assert s['finished']==2 and s['planned']==4,s # 2 is a copy of 7: 7 counts as finished
def note(n,t,b,u='amy',state='open',why=None):return dict(I(n,t,u,b=b),state=state,state_reason=why)
B='### Which model?\r\n\r\n8-a/lamp\r\n\r\n### What should be changed?\r\n\r\nThe switch is\nupside down <b>\r\n\r\n### Seen in\r\n\r\n_No response_'
N,A=notes([note(1,'Note: 8-a/lamp',B),note(2,'Note: SR2-3','too dark','bob'),note(3,'Note: 8-a/lamp',B,state='closed',why='completed'),note(4,'Note: 8-a/lamp','spam',state='closed',why='not_planned'),note(5,'Note: that lamp','x')],plans,ids,'bob')
assert [q['issue'] for q in N['8-a/lamp']]==[3,1] and [q['open'] for q in N['8-a/lamp']]==[False,True] and N['8-a/lamp'][1]['text']=='The switch is\nupside down <b>' and 'seen' not in N['8-a/lamp'][1]
assert N['SR2-00003'][0]['owner'] and N['SR2-00003'][0]['text']=='too dark' and 'owner' not in N['8-a/lamp'][0] and len(N)==2
assert {i['number']:w for i,w,_ in A}=={1:'note',2:'note',5:'unclear'}
import update,repeats;repeats.test();update.DOUBLE=True
C,A=run([I(1,'Claim: 8-cell-block/alarm-speaker')]);assert A[1]=='taken' and not C.get('8-cell-block/alarm-speaker'),'a repeat cannot be claimed'
update.DOUBLE=False;assert not repeats.every(),repeats.every()
assert 'same shape' in repeats.refuse('SR2-'+next(iter(repeats.load('models.json')['copies'])).zfill(5));import proof;proof.test()
print('all claim and note tests pass')
