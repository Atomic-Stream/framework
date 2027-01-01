"""Python 3.11+. Run python hydra.py for all matched experiments."""
from collections import Counter
import csv,random,statistics as st
from types import SimpleNamespace as O


def schedule(seed,i,role,hours,absence,hand,prob,protected,cover,v):
    # Build staffing calendar; units are 15 minutes. A handoff is one change of lead.
    n=1 if hours==35 else 2
    roster=[[] for _ in range(1680)]
    leave=[set() for _ in range(n)]
    for j in range(n):
        rng=random.Random(seed*10000+i*100+role*10+j)
        vac=rng.randrange(1,11)
        for day in range(60):
            w=day%5
            if n==1 or (j==0 and w<3) or (j==1 and w>=2):
                k=14 if hours==17.5 and w==2 else 28
                if absence and day//5==vac:leave[j].add(day)
                for t in range(day*28,day*28+k):roster[t].append(j)
        if absence:
            choices=[day for day in range(60) if j in roster[day*28] and day not in leave[j]]
            if n==2: # one day plus 1/5 chance of another = 1.2 days per 3-day worker
                sick=1+int(rng.random()<.2)
            else:sick=2
            leave[j].update(rng.sample(choices,sick))
    fixed=set();avail=[];present=[];charges=Counter()
    for t in range(1680):
        d,h=divmod(t,28);w=d%5;mo=d%20
        if mo==19 or (mo==18 and h>=16) or (mo==9 and h<4) or (w==4 and h>=26) or (role==0 and ((w==0 and h==0) or (w==1 and h<4))):fixed.add(t)
        ids=[j for j in roster[t] if d not in leave[j]]
        present.append(ids)
        if t in fixed:v['fixed',role]+=len(ids)
        if role==0:
            for j in ids:v['att',i,j,d//5]+=1
        avail.append([] if t in fixed else ids.copy())
    def charge(j,times,num,key):
        for t in times:
            if not num:break
            if j in avail[t]:
                avail[t].remove(j);num-=1;v[key,role]+=1
        v['unserved',role]+=num
        return num
    if n==2 and hand:
        rng=random.Random(90000000+seed*100+i*2+role)
        for week in range(12):
            t=week*140
            # 45 min scheduled overlap and 30 min write/read at the weekend boundary.
            for j in [0,1]:
                charge(j,range(t+56,t+84),hand,'comms')
                charge(j,range(t,t+28) if not j else range(t+139,t+111,-1),2,'comms')
            for j,day in [(0,t),(1,t+56)]:
                if not any(j in present[x] for x in range(t,t+140)):continue
                if rng.random()<prob:
                    v['mis',role]+=1;charge(j,range(day,t+140),8,'repair')
    if protected:
        for week in range(12):
            for j in range(n):
                num=round(sum(j in present[x] for x in range(140*week,140*week+140))*.1)
                v['missed',i,j,week,role]=charge(j,range(140*week+139,140*week-1,-1),num,'protected')
    gap=0
    for d in range(60):
        if not present[28*d]:
            gap+=1;v['gap',role]+=1
            if gap>1:
                v['long',role]+=1
                if cover:
                    for t in range(d*28+4,d*28+12):
                        if t not in fixed:avail[t].append(2);v['backup',role]+=1
        else:gap=0
    return avail

def simulate(seed,hp=35,hd=35,absence=True,hand=3,prob=.15,protected=False,cover=False,rate=0,helpdev=True,cap=4,build=5,research=6,delay=3):
    B=helpdev;C=D=E=setup=reserve=False
    effort=4*build;checkpoints=(effort-2,effort//2,3)
    pairs=[]
    for i in range(5):
        pairs.append(O(i=i,work=[],jobs=[],m=Counter(),due=Counter(),feedback=0,ex=0,started=0,go=0,built=0,last=None,lastp=None,helped=-1))
    v=Counter()
    for p in pairs:
        p.rost=[schedule(seed,p.i,r,h,absence,hand,prob,protected,cover,v) for r,h in enumerate((hp,hd))]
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

            if p.due[t]>0:
                n=p.due[t];p.m['released']+=n
                p.due[-t-140]-=2*n;p.due[-t-280]-=2*n
            if t:p.feedback-=p.due[-t]
        for p in pairs:
            m=p.m;ids=p.rost[0][t];free=len(ids)
            def use():
                nonlocal free
                free-=1
                who=ids[free];v['used',0]+=1
                if who==2:v['used_backup',0]+=1
            if free and p.ex:
                p.ex-=1;use();m['except']+=1
                if not p.ex:p.due[t+3]+=m['hold'];m['hold']=0
            for who in p.rost[1][t]:
                b=next((x for x in p.jobs if x.at<=t and getattr(x,'used',-1)!=t and (free or x.n not in checkpoints)),None)
                if b:
                    if b.n in checkpoints:use();m['co']+=1
                    m['build']+=1;b.used=t;progress(p,b)
                elif B and (dh:=helpable(p)):
                    assist(p,dh);m['dhelp']+=1
                else:
                    v['dev_spare']+=1;continue
                v['used',1]+=1
                if who==2:v['used_backup',1]+=1
            for _ in range(free):
                if p.feedback:use();p.feedback-=1;m['follow']+=1;continue
                a=min((a for a in p.work if a.used!=t and a.at<=t),key=lambda a:a.phase,default=None)
                if not a and len(p.work)<cap and (not rate or p.started<=t*rate/140):
                    k=p.started;p.started+=1
                    a=O(phase=2,at=t,used=-1,n=4*(research-2)+32*(k%4==0),r=random.Random(seed*100000+p.i*1000+k))
                    p.work.append(a)
                if a:
                    use();a.used=t;m['council' if a.phase==-1 else 'discovery']+=1;advance(p,a)
            for j in ids[:free]:
                if j!=2:v['spare',p.i,j,t//140]+=1
    def s(k):return sum(p.m[k] for p in pairs)
    for p in pairs:
        m=p.m
        assert 2*(1+p.go)==p.built+len(p.jobs) and p.go+len(p.work)==p.started
        assert m['released']+m['hold']+sum(n for at,n in p.due.items() if at>=1680 and n>0)==p.built
        assert m['build']==p.built*effort+sum(effort-e.n for e in p.jobs)
    n=1+(hp!=35)
    attended=[];worked=[]
    # Protected time is reserved for recovery/learning and excluded from delivery load.
    for i in range(5):
        for j in range(n):
            for w in range(12):
                a=v['att',i,j,w]
                if not a:continue
                attended.append(a)
                worked.append(a-v['spare',i,j,w]-(round(a*.1)-v['missed',i,j,w,0] if protected else 0))
    assert min(worked)>=0
    assert sum(worked)==v['used',0]-v['used_backup',0]+v['comms',0]+v['repair',0]+v['fixed',0]
    return dict(releases=s('released'),attended=st.mean(attended)/4,work=st.mean(worked)/4,busy=100*sum(worked)/sum(attended),high=100*st.mean(b>=.9*a for b,a in zip(worked,attended)),po_hand=v['comms',0]/240,po_repair=v['repair',0]/240,dev_hand=v['comms',1]/240,dev_repair=v['repair',1]/240,mis=v['mis',0],days_no_po=v['gap',0]/5,days_no_dev=v['gap',1]/5,second_plus=v['long',0]/5,backup=(v['backup',0]+v['backup',1])/240,people=5*(n+1+(hd!=35)),open_builds=sum(len(p.jobs) for p in pairs),reviews=s('reviews'),unserved=(v['unserved',0]+v['unserved',1])/240)
if __name__=='__main__':
    rows=[]
    for group,opts in [('base',{}),('no absence',dict(absence=False)),('protected',dict(protected=True)),('limited',dict(rate=2)),('high friction',dict(hand=6,prob=.30)),('backup',dict(cover=True))]:
        for case,hp,hd in [('Pair',35,35),('Equal',17.5,35),('PO',21,35),('Hydra',21,21)]:
            if group=='high friction' and case=='Pair':continue
            rs=[dict(group=group,case=case,seed=i,**simulate(i,hp,hd,**opts)) for i in range(100,150)]
            rows+=rs
            print(group,case,*[round(st.mean(a[k] for a in rs),2) for k in 'releases attended work busy high po_hand po_repair days_no_po days_no_dev backup unserved'.split()],flush=True)
            with open('runs.csv','w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
