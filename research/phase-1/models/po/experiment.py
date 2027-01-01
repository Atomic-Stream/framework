"""Python 3.11+. Run python experiment.py for all matched experiments."""
from collections import Counter
import csv,random,statistics as st
from types import SimpleNamespace as O

def simulate(seed,case,cap=4,build=5,research=6,rate=0,setup=0,po_loss=0,dev_loss=0,delay=3):
    E=case=='E';B=case=='B';C=case=='C';D=case=='D'
    effort=4*build;checkpoints=(effort-2,effort//2,3)
    pairs=[]
    for i in range(5):
        pairs.append(O(i=i,work=[],jobs=[],m=Counter(),due=Counter(),feedback=0,ex=0,started=0,go=0,built=0,last=None,lastp=None,helped=-1))
    v=Counter()
    def approve(p):
        for j in range(2):p.jobs.append(O(n=effort,at=0,id=(p.go,j)))
    for p in pairs:approve(p)
    def advance(p,a):
        a.n-=1
        if a.n:return
        if a.phase==2:
            a.at=t+1+round(28*delay*(.5+a.r.random()));a.phase=0;a.n=8
        elif a.phase==0:a.phase=-1;a.n=4
        else:
            p.m['reviews']+=1
            if a.r.random()<.25:a.phase=2;a.n=4*(research//2-2)
            else:
                p.work.remove(a);p.go+=1;approve(p)
    def eligible(a):
        if a.used==t or a.at>t:return False
        return (a.phase==2 and a.n<=4*(research-2)-(4 if B else 0)) or (a.phase==0 and a.n>(4 if B else 2))
    def helpable(p):
        if p.feedback:return 'feedback'
        return next((a for a in p.work if eligible(a)),None)
    def assist(p,a):
        if a=='feedback':p.feedback-=1
        else:a.used=t;advance(p,a)
    def progress(p,b):
        b.n-=1
        if b.n==effort-4:b.at=t+17
        if b.n==0:
            p.jobs.remove(b);p.built+=1
            if random.Random(seed*100000+p.i*1000+p.built+500).random()<.1:
                p.ex+=2;p.m['hold']+=1
            else:p.due[t+3]+=1
    for t in range(1680):
        day,h=divmod(t,28);w=day%5;mo=day%20
        dv=not(mo==19 or (mo==18 and h>=16) or (mo==9 and h<4) or (w==4 and h>=26))
        po=dv and not ((w==0 and h==0) or (w==1 and h<4))
        for p in pairs:
            if t%140==0:p.pl=po_loss*4;p.dl=dev_loss*4
            if p.due[t]>0:
                n=p.due[t];p.m['released']+=n
                p.due[-t-140]-=2*n;p.due[-t-280]-=2*n
            if t:p.feedback-=p.due[-t]
        if D and po:
            options=[(p,helpable(p)) for p in pairs]
            avail=[(p,a) for p,a in options if a]
            if avail:
                p,a=min(avail,key=lambda x:x[0].helped);p.helped=t;assist(p,a);v['help']+=1
        if not po:v['fixed']+=1
        for p in pairs:
            m=p.m;free=(1+E)*int(po);b=None;dh=ph=None
            if not po:m['fixed']+=1+E
            if free and p.pl:free-=1;p.pl-=1;m['unavail']+=1
            if free and p.ex:
                p.ex-=1;free-=1;m['except']+=1
                if not p.ex:p.due[t+3]+=m['hold'];m['hold']=0
            if not dv:m['devfixed']+=1
            elif p.dl:m['dev_loss']+=1;p.dl-=1
            else:
                b=next((x for x in p.jobs if x.at<=t and (free or x.n not in checkpoints)),None)
                if b:
                    if b.n in checkpoints:free-=1;m['co']+=1
                    m['build']+=1;progress(p,b)
                elif (C or B) and (dh:=helpable(p)):
                    if setup and dh!=p.last:m['dsetup']+=1
                    else:assist(p,dh);m['dhelp']+=1
                elif not p.jobs:m['empty']+=1
                else:m['blocked']+=1
            p.last=dh
            for _ in range(free):
                if p.feedback:p.feedback-=1;m['follow']+=1;continue
                a=min((a for a in p.work if a.used!=t and a.at<=t),key=lambda a:a.phase,default=None)
                if C and (len(p.jobs)>=4 or (not a and len(p.work)>=cap)):
                    x=next((x for x in p.jobs if x is not b and x.at<=t and x.n>3 and x.n not in checkpoints),None)
                    if x:
                        ph=x.id
                        if setup and ph!=p.lastp:m['psetup']+=1
                        else:m['phelp']+=1;progress(p,x)
                        continue
                if not a and len(p.work)<cap and (not rate or p.started<=t*rate/140):
                    k=p.started;p.started+=1
                    a=O(phase=2,at=t,used=-1,n=4*(research-2)+32*(k%4==0),r=random.Random(seed*100000+p.i*1000+k))
                    p.work.append(a)
                if a:
                    a.used=t;m['council' if a.phase==-1 else 'discovery']+=1;advance(p,a)
                else:m['spare']+=1
            p.lastp=ph
        if t==839:v['jobs6']=sum(len(p.jobs) for p in pairs)
    def s(k):return sum(p.m[k] for p in pairs)
    for p in pairs:
        m=p.m
        assert sum(m[k] for k in 'fixed unavail except co follow psetup phelp council discovery spare'.split())==1680*(1+E)
        assert sum(m[k] for k in 'devfixed dev_loss build dsetup dhelp empty blocked'.split())==1680
        assert 2*(1+p.go)==p.built+len(p.jobs) and p.go+len(p.work)==p.started
        assert m['released']+m['hold']+sum(n for at,n in p.due.items() if at>=1680 and n>0)==p.built
        assert m['build']+m['phelp']==p.built*effort+sum(effort-e.n for e in p.jobs)
    n=10+5*E+D
    return dict(releases=s('released'),people=n,per_person=s('released')/n,po=35-(s('spare')+s('unavail'))/(240*(1+E)),dev=35-(s('empty')+s('blocked')+s('dev_loss'))/240,dev_discovery=s('dhelp')/240,po_build=s('phelp')/240,extra_function=(v['fixed']+v['help'])/48 if D else 0,without_build=s('empty')/240,blocked=s('blocked')/240,queue6=v['jobs6'],queue12=sum(len(p.jobs) for p in pairs),open_proposals=sum(len(p.work) for p in pairs),reviews=s('reviews'),review_load=s('reviews')/12,started=sum(p.started for p in pairs),approved=sum(p.go for p in pairs))
if __name__=='__main__':
    rows=[]
    for label,kwargs,cases in [('Main',{},'ABCDE'),('Uncapped',dict(cap=999),'ABCDE'),('Demand2',dict(rate=2),'ABCDE'),('Hard',dict(build=10),'ABCDE'),('More discovery',dict(research=10),'ABCDE'),('PO loss',dict(po_loss=4),'A'),('Dev loss',dict(dev_loss=4),'A'),('Switch',dict(setup=1),'BC')]:
        for case in cases:
            r=[dict(group=label,case=case,seed=i,**simulate(i,case,**kwargs)) for i in range(100,200)]
            print(label,case,*[round(st.mean(a[k] for a in r),2) for k in 'releases per_person po dev extra_function queue6 queue12 review_load'.split()],flush=True)
            rows.extend(r)
            with open('runs.csv','w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
