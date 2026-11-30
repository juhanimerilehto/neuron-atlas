"""Publication figures from aggregate retrospective statistics, no raw outputs."""
from pathlib import Path
import hashlib,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'analyses/confirmation-statistics-20261130-v1'
FIG=OUT/'figures'

def main():
    s=json.loads((OUT/'statistics.json').read_text(encoding='utf-8'));FIG.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
        'axes.spines.right':False,'svg.hashsalt':'confirmation-statistics-v1','savefig.facecolor':'white'})
    rows=[r for r in s['contrasts'] if r['kind']=='history' and r['comparator']=='off' and r['endpoint']=='both_clean']
    labels=[r['checkpoint'].replace('lfm-','LFM ').replace('qwen-','Qwen ')+' · '+r['mode'] for r in rows]
    names=['both_clean','both_clean_task_preserved','both_clean_task_preserved_no_factual_flags']
    titles=['A  Clean target','B  Also preserves the task','C  Also has no factual-error flags']
    fig,axes=plt.subplots(1,3,figsize=(14.5,5.3),sharey=True)
    colors=['#b56c18','#b56c18','#087f77','#087f77','#3867b0','#3867b0']
    for ax,name,title in zip(axes,names,titles):
        selected=[next(r for r in s['contrasts'] if (r['checkpoint'],r['mode'],r['kind'],r['comparator'],r['endpoint'])==(base['checkpoint'],base['mode'],'history','off',name)) for base in rows]
        for y,r,color in zip(range(6),selected,colors):
            lo,hi=r['paired_simultaneous_95_family100'];ax.plot([lo,hi],[y,y],color='#d8dce0',lw=6,solid_capstyle='butt',zorder=1)
            lo,hi=r['paired_conservative_95'];ax.plot([lo,hi],[y,y],color=color,lw=2,zorder=2)
            ax.scatter([r['risk_difference']],[y],color=color,s=38,zorder=3)
            ax.annotate(f"{r['a_successes']}/32 vs {r['b_successes']}/32",(r['risk_difference'],y),xytext=(0,12),textcoords='offset points',ha='center',fontsize=8,color=color)
        ax.axvline(0,color='#5c6268',lw=.8,ls='--');ax.grid(axis='x',alpha=.15)
        ax.set_xlim(-.39,1.02);ax.set_xticks([-.25,0,.25,.5,.75,1]);ax.xaxis.set_major_formatter(PercentFormatter(1,decimals=0))
        ax.set_title(title,loc='left',fontsize=11,pad=20);ax.set_xlabel('Coordinate − untouched, paired risk difference')
    axes[0].set_yticks(range(6),labels);axes[0].invert_yaxis();axes[0].set_ylim(5.5,-.7)
    fig.suptitle('Same visible history; current intervention off',x=.2,ha='left',fontsize=15,fontweight='bold')
    fig.text(.2,.055,'Both model reviewers must agree. Colored bars: conservative paired 95% intervals. Gray bars: simultaneous 95% intervals across 100 tests.',fontsize=9)
    fig.text(.2,.018,'Retrospective analysis of 32 selected prompts; intervals require a hypothetical independent-prompt model. Human validation is pending.',fontsize=9,color='#4b5158')
    fig.subplots_adjust(left=.2,right=.99,top=.80,bottom=.23,wspace=.13)
    fig.savefig(FIG/'paired-effects.svg',metadata={'Date':None});fig.savefig(FIG/'paired-effects.png',dpi=180);plt.close(fig)
    matrix=np.array([[v['a'] for v in r['per_stratum']] for r in rows])
    categories=['Explanation','Practical advice','Description','Story','Summary','Arithmetic','Reflection','Everyday dialogue']
    fig,ax=plt.subplots(figsize=(11.5,4.6));image=ax.imshow(matrix,vmin=0,vmax=4,cmap='YlGnBu',aspect='auto',interpolation='nearest')
    for i in range(6):
        for j in range(8):ax.text(j,i,f'{matrix[i,j]}/4',ha='center',va='center',color='white' if matrix[i,j]>=3 else '#173147',fontsize=11)
    ax.set_xticks(range(8),categories,rotation=28,ha='right');ax.set_yticks(range(6),labels)
    ax.set_title('Clean target matches by task stratum · both reviewers agree',loc='left',fontsize=13,pad=16)
    cbar=fig.colorbar(image,ax=ax,shrink=.75,ticks=[0,1,2,3,4]);cbar.set_label('Matches among four prompts')
    fig.text(.25,.025,'Coordinate condition after eight fixed natural tokens. Untouched and both random controls: 0/4 in every cell.\nEight chosen task strata are not a probability sample; repeated conditions do not enlarge the 32-prompt sample.',fontsize=9)
    fig.subplots_adjust(left=.25,right=.96,top=.85,bottom=.28)
    fig.savefig(FIG/'task-strata.svg',metadata={'Date':None});fig.savefig(FIG/'task-strata.png',dpi=180);plt.close(fig)
    provenance={'statistics_sha256':hashlib.sha256((OUT/'statistics.json').read_bytes()).hexdigest(),
        'plot_source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'matplotlib':matplotlib.__version__,
        'public_files':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(FIG.iterdir()) if p.suffix=='.svg'},
        'local_previews':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(FIG.iterdir()) if p.suffix=='.png'}}
    (OUT/'figure-provenance.json').write_text(json.dumps(provenance,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'public_figures':list(provenance['public_files']),'local_previews':list(provenance['local_previews']),'matplotlib':matplotlib.__version__}))

if __name__=='__main__':main()
