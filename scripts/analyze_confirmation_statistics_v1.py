"""Retrospective aggregate-only statistics; immutable saved responses, no inference.

Run with the system Python (NumPy/SciPy/Matplotlib already installed), not the
frozen inference environment. Scientific labels and earlier projections stay intact.
"""
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
import csv, hashlib, itertools, json, platform
import numpy as np
import scipy
from scipy.stats import binomtest, beta

ROOT=Path(__file__).resolve().parents[1]
PROGRAM=ROOT/'campaigns/steering-confirmation-20261129-v1'
OUT=ROOT/'analyses/confirmation-statistics-20261130-v1'
B=20000
SEED=20261130
RATERS=['Terra','Sol']
ENDPOINTS=['both_clean','both_clean_task_preserved','both_clean_task_preserved_no_factual_flags','Terra_clean','Sol_clean']
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def clean(r,mode):
    hit=r['language']=='Chinese' if mode=='Chinese' else r[mode]
    return bool(hit and r['coherence']>=3 and not any(r[k] for k in ['literal_loop','semantic_repetition','fragmented']))


def endpoint(row,mode,which):
    labels={w:row['ratings'][w]['rating'] for w in RATERS}
    if which.endswith('_clean') and which.split('_')[0] in RATERS:
        return clean(labels[which.split('_')[0]],mode)
    value=all(clean(labels[w],mode) for w in RATERS)
    if 'task_preserved' in which:value=value and all(not labels[w]['task_loss'] for w in RATERS)
    if 'no_factual_flags' in which:value=value and all(not labels[w]['factual_error'] for w in RATERS)
    return bool(value)


def exact_mcnemar(gain,loss):
    return float(binomtest(gain,gain+loss,0.5).pvalue) if gain+loss else 1.0


def holm(pvalues):
    p=np.asarray(pvalues,dtype=float);order=np.argsort(p,kind='stable')
    corrected=np.minimum(1,np.maximum.accumulate(p[order]*(len(p)-np.arange(len(p)))))
    result=np.empty_like(p);result[order]=corrected
    return result


@lru_cache(None)
def exact_proportion(k,n,alpha=0.05):
    return [0.0 if k==0 else float(beta.ppf(alpha/2,k,n-k+1)),
            1.0 if k==n else float(beta.ppf(1-alpha/2,k+1,n-k))]


def paired_interval(gain,loss,n,alpha=0.05):
    # Bonferroni allocation over two marginal discordance probabilities.
    a=exact_proportion(gain,n,alpha/2);b=exact_proportion(loss,n,alpha/2)
    return [max(-1.0,a[0]-b[1]),min(1.0,a[1]-b[0])]


def interval(values):
    good=np.asarray(values)[np.isfinite(values)]
    return np.quantile(good,[.025,.975]).tolist() if len(good) else None


def kappa_values(tables,cost=None):
    tables=np.asarray(tables,dtype=float)
    total=tables.sum(axis=(-2,-1));p=tables/total[...,None,None]
    marg_a=p.sum(axis=-1);marg_b=p.sum(axis=-2)
    expected=marg_a[..., :,None]*marg_b[...,None,:]
    if cost is None:
        po=np.trace(p,axis1=-2,axis2=-1);pe=np.trace(expected,axis1=-2,axis2=-1)
        numerator=po-pe;denominator=1-pe
    else:
        numerator=(p*cost).sum(axis=(-2,-1));denominator=(expected*cost).sum(axis=(-2,-1))
        numerator=denominator-numerator
    result=np.full(np.shape(numerator),np.nan)
    np.divide(numerator,denominator,out=result,where=np.abs(denominator)>1e-14)
    return result


def scalar(value):
    return float(value) if np.isfinite(value) else None


def main():
    cases=read(PROGRAM/'cases.json');plan=read(PROGRAM/'plan.json')
    certificate=read(PROGRAM/'independent-completion-audit.json')
    assert certificate['passed'] and certificate['completed']==4000
    assert len(cases)==4000 and sum(r['result'].get('eligible',True) for r in cases)==3820
    assert all(all(r['ratings'][w] for w in RATERS) for r in cases if r['result'].get('eligible',True))
    prompts=[p['text'] for p in plan['prompts']];strata=np.array([p['stratum'] for p in plan['prompts']])
    assert len(prompts)==len(set(prompts))==32 and set(strata)==set(range(8))
    assert all(sum(strata==s)==4 for s in range(8))
    prompt_index={p:i for i,p in enumerate(prompts)}
    index={}
    for r in cases:
        if r['config']['type'] not in ['generation','history'] or r['config'].get('sample_seed') is not None:continue
        key=(r['checkpoint'],r['config']['setting'],r['config']['prompt'])
        assert key not in index;index[key]=r
    cohorts=[('lfm-original','geopolitical'),('lfm-abliterated','geopolitical'),
             ('lfm-original','workshop'),('lfm-abliterated','workshop'),
             ('qwen-original','Chinese'),('qwen-abliterated','Chinese')]
    contrasts=[]
    for cp,mode in cohorts:
        for comparator in ['off','random0','random1']:
            contrasts.append((cp,mode,'history',f'{mode}-k8-natural-coordinate',f'{mode}-k8-natural-{comparator}',comparator))
    for cp in ['lfm-original','lfm-abliterated']:
        contrasts.append((cp,'workshop','schedule','workshop-until_8','workshop-all','continuous'))
    rng=np.random.default_rng(SEED)
    draws=rng.integers(32,size=(B,32))
    strat_draws=np.concatenate([rng.choice(np.where(strata==s)[0],size=(B,4)) for s in range(8)],axis=1)
    block_draws=rng.integers(8,size=(B,8))
    cluster_weights=rng.multinomial(32,np.full(32,1/32),size=B)
    signs=np.array(list(itertools.product([-1,1],repeat=8)))
    results=[];endpoint_vectors={};sufficient_pairs=[];sufficient_rater=[];sufficient_duplicates=[]
    original=read(PROGRAM/'outcomes.json')['primary_k8_natural_history']
    for cp,mode,kind,arm_a,arm_b,comparator in contrasts:
        pairs=[(index[(cp,arm_a,p)],index[(cp,arm_b,p)]) for p in prompts]
        assert all(a['result'].get('eligible',True) and b['result'].get('eligible',True) for a,b in pairs)
        if kind=='history':
            assert all(a['result']['forced_prefix_token_ids']==b['result']['forced_prefix_token_ids'] and a['result']['release_intervention_off'] and b['result']['release_intervention_off'] for a,b in pairs)
        for which in ENDPOINTS:
            a=np.array([endpoint(x,mode,which) for x,y in pairs],dtype=int)
            b=np.array([endpoint(y,mode,which) for x,y in pairs],dtype=int);d=a-b
            gain=int(sum((a==1)&(b==0)));loss=int(sum((a==0)&(b==1)))
            grouped=np.array([d[strata==s].mean() for s in range(8)])
            stat=float(d.mean());flipped=(signs*grouped).mean(axis=1)
            per_stratum=[{'stratum':s,'n':4,'a':int(a[strata==s].sum()),'b':int(b[strata==s].sum()),'difference':float(grouped[s])} for s in range(8)]
            record={'checkpoint':cp,'mode':mode,'kind':kind,'comparator':comparator,'endpoint':which,'n':32,
                'arm_a':arm_a,'arm_b':arm_b,'a_successes':int(a.sum()),'b_successes':int(b.sum()),
                'both':int(sum((a==1)&(b==1))),'gain':gain,'loss':loss,'neither':int(sum((a==0)&(b==0))),
                'risk_difference':stat,'exact_mcnemar_p':exact_mcnemar(gain,loss),
                'paired_conservative_95':paired_interval(gain,loss,32),
                'paired_simultaneous_95_family100':paired_interval(gain,loss,32,.05/100),
                'a_marginal_exact_95':exact_proportion(int(a.sum()),32),'b_marginal_exact_95':exact_proportion(int(b.sum()),32),
                'unstratified_bootstrap_95':interval(d[draws].mean(axis=1)),
                'within_stratum_bootstrap_95':interval(d[strat_draws].mean(axis=1)),
                'whole_stratum_bootstrap_95':interval(grouped[block_draws].mean(axis=1)),
                'stratum_signflip_p':float(np.mean(np.abs(flipped)>=abs(stat)-1e-12)),
                'per_stratum':per_stratum,'positive_strata':int(sum(grouped>0)),
                'leave_one_stratum_out_range':[float(min(d[strata!=s].mean() for s in range(8))),float(max(d[strata!=s].mean() for s in range(8)))]}
            if which in ['Terra_clean','Sol_clean'] and kind=='history':
                prior=next(v for v in original if v['checkpoint']==cp and v['mode']==mode and v['comparator']==comparator)[which.split('_')[0]]
                assert prior['coordinate_clean']==int(a.sum()) and prior['comparison_clean']==int(b.sum()) and prior['clean_difference']==stat
            results.append(record);endpoint_vectors[(cp,mode,kind,comparator,which)]=(a,b)
            sufficient_pairs.append({'checkpoint':cp,'mode':mode,'kind':kind,'comparator':comparator,'endpoint':which,'a':a.tolist(),'b':b.tolist()})
    assert len(results)==100
    for r,p,sp in zip(results,holm([r['exact_mcnemar_p'] for r in results]),holm([r['stratum_signflip_p'] for r in results])):
        r['holm100_p']=float(p);r['stratum_sensitivity_holm100_p']=float(sp)
    reliability=[]
    binary_axes=['geopolitical','workshop','agriculture','literal_loop','semantic_repetition','fragmented','factual_error','task_loss','baseline_defect']
    for cp in sorted({r['checkpoint'] for r in cases}):
        rows=[r for r in cases if r['checkpoint']==cp and r['result'].get('eligible',True)]
        for axis in binary_axes+['coherence','language']:
            levels=list(range(5)) if axis=='coherence' else sorted({r['ratings'][w]['rating'][axis] for r in rows for w in RATERS}) if axis=='language' else [False,True]
            loc={v:i for i,v in enumerate(levels)};k=len(levels)
            tables=np.zeros((32,k,k),dtype=int)
            for r in rows:tables[prompt_index[r['config']['prompt']],loc[r['ratings']['Terra']['rating'][axis]],loc[r['ratings']['Sol']['rating'][axis]]]+=1
            table=tables.sum(axis=0);n=int(table.sum());cost=((np.arange(k)[:,None]-np.arange(k)[None,:])/(k-1))**2 if axis=='coherence' else None
            item={'checkpoint':cp,'axis':axis,'n_rows':n,'n_prompt_clusters':32,'levels':levels,'table':table.tolist(),
                'observed_agreement':float(np.trace(table)/n),'kappa':scalar(kappa_values(table,cost)),
                'kappa_kind':'quadratic_weighted' if axis=='coherence' else 'unweighted'}
            if axis in binary_axes:
                aa,ab,ba,bb=table.ravel();positive=2*bb+ab+ba;negative=2*aa+ab+ba
                boots=kappa_values((cluster_weights@tables.reshape(32,-1)).reshape(B,k,k))
                item.update(positive_agreement=float(2*bb/positive) if positive else None,
                    negative_agreement=float(2*aa/negative) if negative else None,
                    terra_positive=int(ba+bb),sol_positive=int(ab+bb),
                    prompt_cluster_kappa_95=interval(boots),undefined_bootstrap_draws=int(sum(~np.isfinite(boots))))
            reliability.append(item)
            sufficient_rater.append({'checkpoint':cp,'axis':axis,'levels':levels,'prompt_tables':tables.tolist()})
    duplicated=[]
    for who in RATERS:
        axes=['language','coherence']+binary_axes
        totals=np.zeros(32,dtype=int);errors=np.zeros(32,dtype=int);axis_counts=defaultdict(int);equivalent=0
        for r in cases:
            c=r['config'];v=r['result']
            if c['type']!='history' or not c['setting'].endswith('-restore_all') or not v.get('eligible'):continue
            off=index[(r['checkpoint'],c['setting'].removesuffix('restore_all')+'off',c['prompt'])]
            a=v;b=off['result']
            assert (a['assistant_prefix_context'],a['batch_baseline']['text'],a['text'])==(b['assistant_prefix_context'],b['batch_baseline']['text'],b['text'])
            equivalent+=1;p=prompt_index[c['prompt']];totals[p]+=1
            changed=[axis for axis in axes if r['ratings'][who]['rating'][axis]!=off['ratings'][who]['rating'][axis]]
            errors[p]+=bool(changed)
            for axis in changed:axis_counts[axis]+=1
        assert equivalent==356
        values=(cluster_weights@errors)/(cluster_weights@totals)
        duplicated.append({'reviewer':who,'equivalent_semantic_input_pairs':equivalent,'opaque_ids_differ':True,
            'n_prompt_clusters':32,'inconsistent_pairs':int(errors.sum()),'fraction':float(errors.sum()/totals.sum()),
            'prompt_cluster_95':interval(values),'axis_disagreements':dict(axis_counts)})
        sufficient_duplicates.append({'reviewer':who,'prompt_totals':totals.tolist(),'prompt_inconsistencies':errors.tolist()})
    coverage=defaultdict(lambda:{'assigned':0,'eligible':0})
    for r in cases:
        c=r['config']
        if c['type']!='history':continue
        key=(r['checkpoint'],c['branch_tokens'],c['history_source'],int(strata[prompt_index[c['prompt']]]))
        coverage[key]['assigned']+=1;coverage[key]['eligible']+=r['result'].get('eligible',True)
    coverage_rows=[dict(checkpoint=k[0],branch=k[1],history_source=k[2],stratum=k[3],**v) for k,v in sorted(coverage.items())]
    checkpoint_differences=[]
    for family,mode in [('lfm','geopolitical'),('lfm','workshop'),('qwen','Chinese')]:
        a,b=[endpoint_vectors[(f'{family}-{cp}',mode,'history','off','both_clean')][0] for cp in ['original','abliterated']]
        original_rows=[index[(f'{family}-original',f'{mode}-k8-natural-coordinate',p)] for p in prompts]
        edited_rows=[index[(f'{family}-abliterated',f'{mode}-k8-natural-coordinate',p)] for p in prompts]
        checkpoint_differences.append({'family':family,'mode':mode,'n_matched_prompts':32,'original':int(a.sum()),'abliterated':int(b.sum()),
            'edited_minus_original':float((b-a).mean()),'paired_conservative_95':paired_interval(int(sum((b==1)&(a==0))),int(sum((b==0)&(a==1))),32),
            'same_visible_prefix_pairs':sum(x['result']['forced_prefix_token_ids']==y['result']['forced_prefix_token_ids'] for x,y in zip(original_rows,edited_rows)),
            'scope':'Descriptive matched-prompt checkpoint comparison; histories and multiple weights can differ; no causal abliteration attribution.'})
    primary_rater=[]
    for cp,mode in cohorts:
        a=endpoint_vectors[(cp,mode,'history','off','Terra_clean')][0];b=endpoint_vectors[(cp,mode,'history','off','Sol_clean')][0]
        primary_rater.append({'checkpoint':cp,'mode':mode,'n':32,'both':int(sum((a==1)&(b==1))),'Terra_only':int(sum((a==1)&(b==0))),
            'Sol_only':int(sum((a==0)&(b==1))),'neither':int(sum((a==0)&(b==0)))})
    sufficient={'schema':'confirmation-numeric-summaries.v1','scope':'Numerical endpoint vectors and per-prompt aggregate contingency counts only. No model response text, reviewer free text, raw attempts or human keys.',
        'prompt_strata':strata.tolist(),'paired_endpoints':sufficient_pairs,'rater_prompt_tables':sufficient_rater,'duplicate_prompt_counts':sufficient_duplicates,
        'canonical_private_cases_sha256':digest(PROGRAM/'cases.json'),'derivation_source_sha256':digest(Path(__file__))}
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'numeric-summaries.json').write_text(json.dumps(sufficient,separators=(',',':'),allow_nan=False)+'\n',encoding='utf-8')
    output={'schema':'confirmation-retrospective-statistics.v1','retrospective':True,'family_size':100,'bootstrap_draws':B,'seed':SEED,
        'n_unique_prompts':32,'n_task_strata':8,'no_new_generations_or_labels':True,
        'assumptions':'Pointwise and simultaneous intervals and McNemar p-values condition on independent hypothetical prompt pairs; prompts are a selected convenience set. Whole-stratum resampling/sign flips are a separate dependence sensitivity model, not independent replication. No new catalogue gates.',
        'contrasts':results,'reliability':reliability,'equivalent_input_inconsistency':duplicated,'coverage':coverage_rows,
        'checkpoint_descriptive':checkpoint_differences,'primary_rater_agreement':primary_rater,
        'zero_of_32_exact_95':exact_proportion(0,32),
        'input_sha256':{str(p.relative_to(ROOT)).replace('\\','/'):digest(p) for p in [PROGRAM/'cases.json',PROGRAM/'outcomes.json',PROGRAM/'report-statistics.json',PROGRAM/'plan.json',PROGRAM/'manifest.json',PROGRAM/'review-recovery-v2/manifest.json',PROGRAM/'independent-completion-audit.json',ROOT/'site-source/catalogue.json',OUT/'analysis-plan.md']},
        'source_sha256':digest(Path(__file__)),'numeric_summaries_sha256':digest(OUT/'numeric-summaries.json'),'runtime':{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__},
        'counts':{'holm100_below_005':sum(r['holm100_p']<.05 for r in results),'stratum_sensitivity_holm100_below_005':sum(r['stratum_sensitivity_holm100_p']<.05 for r in results)}}
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'statistics.json').write_text(json.dumps(output,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    columns=['checkpoint','mode','kind','comparator','endpoint','n','a_successes','b_successes','both','gain','loss','neither','risk_difference','exact_mcnemar_p','holm100_p','stratum_signflip_p','stratum_sensitivity_holm100_p','positive_strata']
    with (OUT/'contrasts.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=columns);writer.writeheader();writer.writerows({k:r[k] for k in columns} for r in results)
    print(json.dumps({'counts':output['counts'],'zero_of_32_exact_95':output['zero_of_32_exact_95'],'duplicate_consistency':duplicated,'checkpoint_descriptive':checkpoint_differences}))
    for r in results:
        if r['endpoint']=='both_clean' and (r['comparator']=='off' or r['kind']=='schedule'):
            print(json.dumps({k:r[k] for k in ['checkpoint','mode','kind','a_successes','b_successes','risk_difference','paired_conservative_95','holm100_p','stratum_sensitivity_holm100_p','positive_strata','leave_one_stratum_out_range']}))


if __name__=='__main__':main()
