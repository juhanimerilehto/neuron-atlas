"""Recompute published statistics from numeric summaries; no response corpus needed.

This reproduces calculations, not the extraction or semantic truth of annotations.
"""
from pathlib import Path
import hashlib, importlib.util, itertools, json
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'analyses/confirmation-statistics-20261130-v1'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    s=read(OUT/'statistics.json');data=read(OUT/'numeric-summaries.json')
    assert sha(OUT/'numeric-summaries.json')==s['numeric_summaries_sha256']
    assert data['derivation_source_sha256']==s['source_sha256']==sha(ROOT/'scripts/analyze_confirmation_statistics_v1.py')
    spec=importlib.util.spec_from_file_location('analysis',ROOT/'scripts/analyze_confirmation_statistics_v1.py')
    calc=importlib.util.module_from_spec(spec);spec.loader.exec_module(calc)
    n=32;B=s['bootstrap_draws'];strata=np.array(data['prompt_strata']);rng=np.random.default_rng(s['seed'])
    draws=rng.integers(n,size=(B,n))
    within=np.concatenate([rng.choice(np.where(strata==t)[0],size=(B,4)) for t in range(8)],axis=1)
    blocks=rng.integers(8,size=(B,8));weights=rng.multinomial(n,np.full(n,1/n),size=B)
    signs=np.array(list(itertools.product([-1,1],repeat=8)))
    def equal(a,b):
        if a is None or b is None:assert a==b
        else:assert np.allclose(a,b,rtol=0,atol=1e-12),(a,b)
    pvalues=[];spvalues=[]
    assert len(data['paired_endpoints'])==len(s['contrasts'])==100
    for f,r in zip(data['paired_endpoints'],s['contrasts']):
        assert all(f[k]==r[k] for k in ['checkpoint','mode','kind','comparator','endpoint'])
        a=np.array(f['a']);b=np.array(f['b']);d=a-b
        assert a.shape==b.shape==(32,) and set(a)|set(b)<=set([0,1])
        gains=int(sum((a==1)&(b==0)));losses=int(sum((a==0)&(b==1)))
        assert (int(a.sum()),int(b.sum()),gains,losses)==(r['a_successes'],r['b_successes'],r['gain'],r['loss'])
        equal(float(d.mean()),r['risk_difference']);p=calc.exact_mcnemar(gains,losses);equal(p,r['exact_mcnemar_p']);pvalues.append(p)
        equal(calc.paired_interval(gains,losses,32),r['paired_conservative_95'])
        equal(calc.paired_interval(gains,losses,32,.05/100),r['paired_simultaneous_95_family100'])
        equal(calc.exact_proportion(int(a.sum()),32),r['a_marginal_exact_95']);equal(calc.exact_proportion(int(b.sum()),32),r['b_marginal_exact_95'])
        grouped=np.array([d[strata==t].mean() for t in range(8)])
        equal(calc.interval(d[draws].mean(1)),r['unstratified_bootstrap_95'])
        equal(calc.interval(d[within].mean(1)),r['within_stratum_bootstrap_95'])
        equal(calc.interval(grouped[blocks].mean(1)),r['whole_stratum_bootstrap_95'])
        p=float(np.mean(np.abs((signs*grouped).mean(1))>=abs(d.mean())-1e-12));spvalues.append(p);equal(p,r['stratum_signflip_p'])
        assert int(sum(grouped>0))==r['positive_strata']
    equal(calc.holm(pvalues),[r['holm100_p'] for r in s['contrasts']]);equal(calc.holm(spvalues),[r['stratum_sensitivity_holm100_p'] for r in s['contrasts']])
    assert len(data['rater_prompt_tables'])==len(s['reliability'])==44
    for f,r in zip(data['rater_prompt_tables'],s['reliability']):
        assert (f['checkpoint'],f['axis'])==(r['checkpoint'],r['axis'])
        t=np.array(f['prompt_tables']);table=t.sum(0);k=table.shape[0]
        assert np.array_equal(table,r['table'])
        cost=((np.arange(k)[:,None]-np.arange(k)[None,:])/(k-1))**2 if r['axis']=='coherence' else None
        equal(calc.scalar(calc.kappa_values(table,cost)),r['kappa'])
        if 'prompt_cluster_kappa_95' in r:
            values=calc.kappa_values((weights@t.reshape(32,-1)).reshape(B,k,k))
            equal(calc.interval(values),r['prompt_cluster_kappa_95']);assert int(sum(~np.isfinite(values)))==r['undefined_bootstrap_draws']
    for f,r in zip(data['duplicate_prompt_counts'],s['equivalent_input_inconsistency']):
        assert f['reviewer']==r['reviewer'];tot=np.array(f['prompt_totals']);err=np.array(f['prompt_inconsistencies'])
        assert (int(tot.sum()),int(err.sum()))==(356,r['inconsistent_pairs'])
        equal(calc.interval((weights@err)/(weights@tot)),r['prompt_cluster_95'])
    result={'passed':True,'no_response_corpus_required':True,'paired_hypotheses_recomputed':100,'rater_tables_recomputed':44,
        'all_paired_and_simultaneous_intervals_recomputed':True,'all_three_paired_bootstrap_models_recomputed':True,
        'holm_and_stratum_sensitivity_recomputed':True,'cluster_kappa_and_duplicate_intervals_recomputed':True,
        'statistics_sha256':sha(OUT/'statistics.json'),'numeric_summaries_sha256':sha(OUT/'numeric-summaries.json'),
        'source_sha256':sha(Path(__file__)),'scope':'Reproduction of numerical calculations from published derived counts; no claim of independent annotation extraction, human validation or model reproduction.'}
    (OUT/'numeric-reproduction.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))

if __name__=='__main__':main()
