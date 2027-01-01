"""Generate publication figures from the archived CSVs. Requires matplotlib."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
def read(p):
 with (ROOT/'results'/p).open() as f:return list(csv.DictReader(f))
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#25313d','text.color':'#25313d','axes.grid':True,'grid.alpha':.22,'axes.axisbelow':True})
colors={'PO':'#E3A139','Developer':'#385C90','Council':'#A96485','Orchestrator':'#2C887D','Platform':'#7574A5','none':'#D2D9DF'}
mini={r['case']:r for r in read('mini/summary.csv')}
names=['2 Pairs','4 Pairs','5x','6 Pairs','8 Pairs','10 Pairs','12 Pairs','15 Pairs']
x=[int(mini[n]['pairs']) for n in names]
fig,ax=plt.subplots(2,1,figsize=(8,5.25),height_ratios=[1,1.1],sharex=True)
m=[float(mini[n]['released_mean']) for n in names];lo=[float(mini[n]['released_p10']) for n in names];hi=[float(mini[n]['released_p90']) for n in names]
ax[0].plot(x,m,'o-',color='#1D6A85',lw=2);ax[0].fill_between(x,lo,hi,color='#1D6A85',alpha=.15,label='10th–90th percentile')
ax[0].set_ylabel('Releases / 12 weeks');ax[0].set_ylim(0,235);ax[0].legend(loc='lower right',frameon=False)
for xx,yy in zip(x,m):ax[0].annotate(f'{yy:.0f}',(xx,yy),xytext=(0,8),textcoords='offset points',ha='center',fontsize=8)
bottom=[0]*len(x)
for role in colors:
 vals=[100*int(mini[n]['current_constraint_'+role])/50 for n in names]
 if sum(vals)==0:continue
 ax[1].bar(x,vals,bottom=bottom,width=.68,color=colors[role],label=role)
 bottom=[p+q for p,q in zip(bottom,vals)]
ax[1].set_ylabel('Dominant constraint\n(% of 50 runs)');ax[1].set_xlabel('Atomic Pairs in one Stream');ax[1].set_xticks(x);ax[1].set_ylim(0,100);ax[1].legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,-.21),frameon=False)
fig.subplots_adjust(left=.1,right=.98,top=.95,bottom=.18,hspace=.22);fig.savefig(ROOT/'figures/stream-size.png',dpi=180);plt.close(fig)
names=['Reference','2x','5x','Council 1h','Platform constrained']
labels=['20h build','10h build','4h build','4h · Council 1h/day','4h · Platform 0.25h/day']
fig,ax=plt.subplots(figsize=(8,3.35))
y=list(range(len(names)))
for yy,n in zip(y,names):
 r=mini[n];left=0
 for role in colors:
  v=100*int(r['current_constraint_'+role])/50
  if v:ax.barh(yy,v,left=left,color=colors[role],height=.64);left+=v
ax.set_yticks(y,labels);ax.invert_yaxis();ax.set_xlim(0,100);ax.set_xlabel('Share of 50 runs, dominant final-week constraint (%)')
from matplotlib.patches import Patch
roles=['Developer','PO','Council','Platform'];ax.legend(handles=[Patch(color=colors[r],label=r) for r in roles],ncol=4,loc='upper center',bbox_to_anchor=(.5,-.2),frameon=False)
fig.subplots_adjust(left=.27,right=.98,top=.97,bottom=.24);fig.savefig(ROOT/'figures/constraint-shift.png',dpi=180);plt.close(fig)
