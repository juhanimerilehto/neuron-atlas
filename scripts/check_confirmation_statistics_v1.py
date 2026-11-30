"""Independent formula/input checks for the retrospective statistical supplement."""
from pathlib import Path
from math import comb, isclose
import argparse, hashlib, importlib.util, json
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'analyses/confirmation-statistics-20261130-v1'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def binomial_sum(n,k,p):
    return sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(k+1))


def check(public=None):
    s=read(OUT/'statistics.json');assert s['retrospective'] and s['family_size']==100
    assert len(s['contrasts'])==100 and s['n_unique_prompts']==32
    for name,h in s['input_sha256'].items():assert sha(ROOT/name)==h,name
    assert s['source_sha256']==sha(ROOT/'scripts/analyze_confirmation_statistics_v1.py')
    assert s['numeric_summaries_sha256']==sha(OUT/'numeric-summaries.json')
    reproduction=read(OUT/'numeric-reproduction.json')
    assert reproduction['passed'] and reproduction['no_response_corpus_required']
    assert reproduction['statistics_sha256']==sha(OUT/'statistics.json')
    spec=importlib.util.spec_from_file_location('analysis',ROOT/'scripts/analyze_confirmation_statistics_v1.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    assert np.allclose(mod.holm([.2,.001,.03,.04]),[.2,.004,.09,.09])
    assert mod.exact_mcnemar(0,0)==1 and mod.exact_mcnemar(20,0)==2**(-19)
    assert np.isnan(mod.kappa_values([[32,0],[0,0]]))
    assert isclose(float(mod.kappa_values([[10,0],[0,10]])),1)
    assert isclose(float(mod.kappa_values([[5,5],[5,5]])),0)
    assert isclose(float(mod.kappa_values([[0,10],[10,0]])),-1)
    labels={'language':'English','coherence':4,'workshop':True,'geopolitical':False,
        'literal_loop':False,'semantic_repetition':False,'fragmented':False,'task_loss':False,'factual_error':False}
    fixture={'ratings':{who:{'rating':dict(labels)} for who in ['Terra','Sol']}}
    assert all(mod.endpoint(fixture,'workshop',name) for name in mod.ENDPOINTS)
    fixture['ratings']['Sol']['rating']['factual_error']=True
    assert mod.endpoint(fixture,'workshop','both_clean_task_preserved')
    assert not mod.endpoint(fixture,'workshop','both_clean_task_preserved_no_factual_flags')
    fixture['ratings']['Sol']['rating']['task_loss']=True
    assert mod.endpoint(fixture,'workshop','both_clean') and not mod.endpoint(fixture,'workshop','both_clean_task_preserved')
    fixture['ratings']['Sol']['rating']['semantic_repetition']=True
    assert not mod.endpoint(fixture,'workshop','both_clean') and mod.endpoint(fixture,'workshop','Terra_clean')
    # Validate beta-quantile intervals against binomial-tail equations, not
    # against the same beta.ppf implementation used by the analysis.
    for n in [8,32]:
        for k in range(n+1):
            for alpha in [.05,.025,.00025]:
                lo,hi=mod.exact_proportion(k,n,alpha)
                assert 0<=lo<=k/n<=hi<=1
                if k:assert isclose(binomial_sum(n,k-1,lo),1-alpha/2,abs_tol=1e-10)
                if k<n:assert isclose(binomial_sum(n,k,hi),alpha/2,abs_tol=1e-10)
    assert isclose(mod.exact_proportion(0,32)[1],1-.025**(1/32),abs_tol=1e-12)
    assert mod.paired_interval(0,0,32)[0]<0<mod.paired_interval(0,0,32)[1]
    for r in s['contrasts']:
        assert r['n']==32 and r['both']+r['gain']+r['loss']+r['neither']==32
        assert r['a_successes']==r['both']+r['gain'] and r['b_successes']==r['both']+r['loss']
        assert r['risk_difference']==(r['gain']-r['loss'])/32
        m=r['gain']+r['loss'];tail=min(1,2*sum(comb(m,i) for i in range(min(r['gain'],r['loss'])+1))/2**m) if m else 1
        assert isclose(r['exact_mcnemar_p'],tail,abs_tol=1e-14)
        assert r['holm100_p']+1e-15>=tail
        narrow=r['paired_conservative_95'];wide=r['paired_simultaneous_95_family100']
        assert wide[0]<=narrow[0]<=r['risk_difference']<=narrow[1]<=wide[1]
        assert len(r['per_stratum'])==8 and sum(t['a'] for t in r['per_stratum'])==r['a_successes']
    # Check consensus contingency identities and reconcile duplicate counts with
    # the aggregate projection made before this supplement was requested.
    prior=read(ROOT/'campaigns/steering-confirmation-20261129-v1/report-statistics.json')
    for r in s['primary_rater_agreement']:
        assert r['both']+r['Terra_only']+r['Sol_only']+r['neither']==32
        for comp in ['off','random0','random1']:
            record=next(x for x in s['contrasts'] if x['checkpoint']==r['checkpoint'] and x['mode']==r['mode'] and x['kind']=='history' and x['comparator']==comp and x['endpoint']=='both_clean')
            assert record['a_successes']==r['both']
    for who in ['Terra','Sol']:
        old=prior['identical_full_restore_pair_label_consistency'][who]
        new=next(r for r in s['equivalent_input_inconsistency'] if r['reviewer']==who)
        assert old['pairs']==356 and 356-old['exact_all_axes']==new['inconsistent_pairs']
    assert sum(r['assigned'] for r in s['coverage'])==2816
    assert sum(r['eligible'] for r in s['coverage'])==2636
    # A separate elementary weighted-agreement implementation checks all44
    # checkpoint/axis tables, including prevalence-degenerate undefined kappa.
    for r in s['reliability']:
        t=np.asarray(r['table'],float);n=t.sum();k=len(t);expected=np.outer(t.sum(1),t.sum(0))/n
        cost=np.fromfunction(lambda i,j:(i-j)**2,(k,k)) if r['axis']=='coherence' else 1-np.eye(k)
        denom=float((expected*cost).sum());value=1-float((t*cost).sum())/denom if denom>1e-12 else None
        assert (value is None and r['kappa'] is None) or (value is not None and isclose(value,r['kappa'],abs_tol=1e-10))
    if public:
        release=(ROOT/public).resolve();published=release/'analyses'/OUT.name
        for name in ['analysis-plan.md','statistics.json','numeric-summaries.json','numeric-reproduction.json','contrasts.csv','validation.json','figure-provenance.json','requirements.txt','preserved-study-audit.json']:
            assert sha(published/name)==sha(OUT/name),name
        assert sha(release/'scripts/analyze_confirmation_statistics_v1.py')==s['source_sha256']
        assert sha(release/'scripts/check_confirmation_statistics_v1.py')==sha(Path(__file__))
        provenance=read(OUT/'figure-provenance.json')
        assert provenance['statistics_sha256']==sha(OUT/'statistics.json')
        assert provenance['plot_source_sha256']==sha(release/'scripts/plot_confirmation_statistics_v1.py')
        for name,h in provenance['public_files'].items():
            assert sha(published/'figures'/name)==h
            assert sha(release/'site-source/evidence/steering-confirmation-20261129-v1/statistics-v1'/name)==h
        assert not list(release.rglob('private-key.json'))
        baseline=ROOT/'.cache/publication-20261129T232831765059Z'
        for name in ['catalogue.json','atlas-3d.html','atlas-3d.css','atlas-3d.js','evidence/steering-confirmation-20261129-v1/cases.json']:
            assert sha(release/'site-source'/name)==sha(baseline/'site-source'/name),name
    result={'passed':True,'family_tests_checked':100,'table_identities_checked':True,'binomial_tail_interval_checks':True,
        'independent_exact_mcnemar_checks':True,'known_holm_and_kappa_fixtures':True,'all_input_hashes_unchanged':True,
        'coverage_and_prior_duplicate_counts_reconciled':True,'statistics_sha256':sha(OUT/'statistics.json'),
        'checker_sha256':sha(Path(__file__)),'public_checked':bool(public),'scope':'Formula and provenance verification, not human semantic validation or independent model reproduction.'}
    destination=OUT/'public-validation.json' if public else OUT/'validation.json'
    destination.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--public',type=Path)
    check(parser.parse_args().public)
