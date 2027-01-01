"""Run python council.py . 15 minute slots. Python 3.10+."""
import csv,random,statistics as st
from collections import Counter,deque
from types import SimpleNamespace as O


def run(seed,slots=2,delay=3,cap=999,serial=False,dev=19,per=4,other=0,mode=0,cost=0,reserve=False,tiers=False,policy="block",mix=.6,cover=False):
 P=[O(i=i,prep=[],customer=[],vote=None,build=[],feedback=0,ex=0,held=[],later=Counter(),m=Counter(),built=0,started=0,go=0,other=0,lastD=None,lastP=None) for i in range(5)]
 def eligible(a):
    # Basic transfer covers prototype/experiment prep and evidence collation.
    # Wider transfer includes most research, leaving Intent and final interpretation to PO.
    return (a.phase==2 and a.left<=(12 if mode<3 else 16)) or (a.phase==0 and a.left>(4 if mode<3 else 2)) or (a.phase==1 and mode>=3)
 def approve(p):
    for j in range(2):p.build.append(O(left=dev,until=0,id=(p.go,j)))
 for p in P:approve(p)
 queue=deque();release=deque();out={}
 waits=[[],[],[]]
 for t in range(1680):
    day,h=divmod(t,28);w=day%5;mo=day%20
    dv=not(mo==19 or (mo==18 and h>=16) or (mo==9 and h<4) or (w==4 and h>=26))
    po=dv and not ((w==0 and h==0) or (w==1 and h<4))
    if not h:used=0
    if tiers and (po or (cover and h in (6,20))) and queue and not any(z.vote for z in P):
        # Flex: long reviews start in morning, async ballots can use remaining budget all day.
        remaining=slots*4-used
        if policy=='block' or policy=='priority':
            fit=[item for item in queue if h>=4 and item[1].duration<=4+4*slots-h]
            if policy=='priority':fit.sort(key=lambda x:x[1].duration!=1)
        else:
            fit=[item for item in queue if item[1].duration<=remaining and
                 (item[1].duration==1 or (po and 4<=h and h+item[1].duration<=4+4*slots))]
            if policy=='flex':fit.sort(key=lambda x:x[1].duration!=1)
        if fit:
            p,a=fit[0];queue.remove((p,a));p.vote=a;a.left=a.duration
            used+=a.duration
            assert used<=slots*4
            p.m['reviews']+=1;p.m['wait']+=t-a.at
    if not tiers and h in range(4,4+4*slots,4) and po and queue:
        p,a=queue.popleft();p.vote=a;a.left=4;p.m['reviews']+=1;p.m['wait']+=t-a.at
    if h<12 and release:
        p=release[0];p.m['platform']+=1
        if p.m['platform']%2==0:
            release.popleft();p.m['released']+=1;p.later[t+280]+=2;p.later[t+140]+=2
    new=[]
    for p in P:
        m=p.m;free=po;D=Phelp=None;dhelp=False;p.feedback+=p.later[t]
        if t%140==0:p.other=other*4;p.budget=32
        for a in p.customer[:]:
            if a.at<=t:
                p.customer.remove(a);a.left=8;a.phase=0;p.prep.append(a)
        if not po:m['fixed']+=1
        if p.vote:
            assert free or (cover and p.vote.duration==1)
            a=p.vote;a.left-=1
            if tiers and a.duration==1:
                m['async_done']+=1;m['late']+=int(t+1-a.at>28)
            else:free=False;m['council']+=1
            m['voter_time']+=1
            if not a.left:
                p.vote=None
                waits[{1:0,4:1,6:2}[a.duration] if tiers else 1].append((t+1-a.at)/28)
                if a.r.random()<.25:
                    a.left=4;a.phase=1;p.prep.append(a)
                else:new.append(p)
        if free and p.ex:
            m['exception']+=1;p.ex-=1;free=False
            if not p.ex:release.extend(p.held);p.held=[]
        if not dv:m['devfixed']+=1
        else:
            b=None;ready=False
            reserved=reserve and p.budget>0 and (p.feedback or any(eligible(z) for z in p.prep))
            for x in p.build:
                if reserved:break
                if serial and x.id!=p.build[0].id:break
                if x.until>t:continue
                ready=True
                if x.left in (dev-2,dev//2,2) and not free:continue
                b=x;break
            if b is None:
                if reserved or (mode and not reserve and (p.feedback or any(eligible(z) for z in p.prep))):
                    dhelp=True
                elif p.other:p.other-=1;m['maintenance']+=1
                elif not p.build:m['empty']+=1
                elif ready:m['sync']+=1
                else:m['agent']+=1
            else:
                m['build']+=1
                if b.left in (dev-2,dev//2,2):free=False;m['co']+=1
                if b.left:
                    b.left-=1
                    if b.left==dev-4:b.until=t+17
                else:
                    p.build.remove(b);p.built+=1
                    if random.Random(seed*100000+p.i*1000+p.built+500).random()<.1:
                        p.held.append(p);p.ex+=2
                    else:release.append(p)
        if dhelp:
            if p.feedback:D='feedback'
            else:D=min((z for z in p.prep if eligible(z)),key=lambda a:a.phase)
            if cost and D!=p.lastD:m['dev_swap']+=1
            else:
                m['dev_help']+=1;p.budget-=1
                if D=='feedback':p.feedback-=1
                else:
                    D.left-=1
                    if not D.left:
                        assert D.phase
                        p.prep.remove(D);D.at=t+1+round(delay*28*(.5+D.r.random()));p.customer.append(D)
        p.lastD=D
        if free and p.feedback:
            p.feedback-=1;m['follow']+=1;free=False
        # PO can work on a different Build: agent preparation, tests, documentation.
        if free and not reserve and mode>=2 and (len(p.build)>=4 or (not p.prep and p.started-p.go>=cap)):
            for x in p.build:
                if (dv and x is b) or x.until>t or x.left<=2 or x.left in (dev-2,dev//2):continue
                if mode==2 and x.left<=dev//2:continue
                Phelp=x.id;free=False
                if cost and Phelp!=p.lastP:m['po_swap']+=1
                else:
                    m['po_help']+=1;x.left-=1
                    if x.left==dev-4:x.until=t+17
                break
        p.lastP=Phelp
        if free:
            if (not p.prep or (len(p.prep)==1 and p.prep[0] is D)) and p.started-p.go<cap:
                k=p.started;p.started+=1
                p.prep.append(O(phase=2,left=16+32*(k%per==0),r=random.Random(seed*100000+p.i*1000+k)))
                if tiers:
                    u=random.Random(900000000+seed*100000+p.i*1000+k).random()
                    p.prep[-1].duration=1 if u<mix else (4 if u<mix+.3 else 4)
            if p.prep and (not dhelp or D not in p.prep or len(p.prep)>1):
                a=min((z for z in p.prep if z is not D),key=lambda a:a.phase);m['discovery']+=1;a.left-=1
                if not a.left:
                    p.prep.remove(a)
                    if a.phase:
                        a.at=t+1+round(delay*28*(.5+a.r.random()));p.customer.append(a)
                    else:a.at=t+1;queue.append((p,a))
            else:m['spare']+=1
    for p in new:p.go+=1;approve(p)
    if t in (839,1679):
        j=str((t+1)//140)
        out['queue'+j]=len(queue);out['open'+j]=sum(p.started-p.go for p in P)
        out['builds_left'+j]=sum(len(p.build) for p in P)
        out['released'+j]=sum(p.m['released'] for p in P)
        out['empty'+j]=sum(p.m['empty'] for p in P)/(20*int(j))
        assert out['open'+j]==len(queue)+sum(len(p.customer)+len(p.prep)+int(bool(p.vote)) for p in P)
 def count(k):return sum(p.m[k] for p in P)
 for p in P:
    assert p.built+len(p.build)==2*(1+p.go)
    assert sum(p.m[k] for k in 'po_swap po_help fixed council discovery exception co follow spare'.split())==1680
    assert sum(p.m[k] for k in 'dev_swap dev_help devfixed build maintenance empty sync agent'.split())==1680
 assert sum(p.built for p in P)==count('released')+len(release)+sum(len(p.held) for p in P)
 out.update({k:count(k)/240 for k in 'po_swap po_help fixed discovery exception co follow spare dev_swap dev_help devfixed build maintenance empty sync agent council'.replace('counsel ','').split()})
 out.update(po=35-out['spare'],developer=out['dev_swap']+out['dev_help']+out['devfixed']+out['build']+out['maintenance'],started=sum(p.started for p in P),approved=sum(p.go for p in P),reviews=count('reviews'),wait_hours=count('wait')/4/count('reviews'),overlap=sum(p.m['spare']<=168 and p.m['empty']>=336 for p in P)/5)
 out['gap']=sum(abs(1680-p.m['spare']-sum(p.m[k] for k in ('dev_swap','dev_help','devfixed','build','maintenance'))) for p in P)/240
 out['swap']=out['dev_swap']+out['po_swap']
 out['openbuild']=sum(p.built for p in P)-count('released')
 assert count('build')+count('po_help')==sum(p.built*(dev+1)+sum(dev-x.left for x in p.build) for p in P)
 out.update(async_done=count('async_done'),late=count('late'),pending_late=sum(a.duration==1 and 1680-a.at>28 for p,a in queue) if tiers else 0,voter_hours=count('voter_time')/4)
 assert out['voter_hours']<=60*slots
 for i,lst in enumerate(waits):
    out['n'+str(i+1)]=len(lst)
    out['mean'+str(i+1)]=st.mean(lst) if lst else 0
    out['tail'+str(i+1)]=sum(x>5 for x in lst)
 out['pending5']=sum(1680-a.at>140 for p,a in queue)
 out['oldest']=max([(1680-a.at)/28 for p,a in queue]+[0])
 out['pending1']=sum(a.duration==1 for p,a in queue) if tiers else 0
 assert sum(map(len,waits))==out['reviews']
 assert out['started']==out['approved']+out['open12']
 if reserve:assert all(p.m['dev_help']<=384 for p in P)
 return out

cases={}
for name,opts in [('Guide block',{}),('Guide priority',dict(policy='priority')),('Guide flexible',dict(policy='flex')),('Guide 3h',dict(policy='flex',slots=3)),('Guide coverage',dict(policy='flex',cover=True)),('Guide coverage 3h',dict(policy='flex',cover=True,slots=3)),('Coverage 40%',dict(policy='flex',cover=True,mix=.4)),('Coverage 3h 40%',dict(policy='flex',cover=True,slots=3,mix=.4))]:
    cases[name]=dict(mode=3,tiers=True,cap=4,**opts)
def batch(cases,filename='pair',seeds=range(100)):
 rows=[];summary=[]
 for label,args in cases.items():
    rs=[dict(case=label,seed=i,**run(i,**args)) for i in seeds]
    rows+=rs
    s=dict(case=label,**{k:round(st.mean(r[k] for r in rs),4) for k in rs[0] if k not in ('case','seed')})
    summary.append(s);print(label,*[round(s[k],2) for k in 'po developer dev_help po_help swap queue12 builds_left12 released12 gap'.split()],flush=True)
 for name,items in [(filename+'_runs.csv',rows),(filename+'_summary.csv',summary)]:
    with open(name,'w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=items[0]);wr.writeheader();wr.writerows(items)
if __name__=='__main__':batch(cases,'guide',range(100,200))
