"""Check the limited public projection against the complete private study.

This is a publication-scope audit, not a substitute for the independent full
local raw-review audit. No inference, reviewer calls or evidence mutations.
"""
from pathlib import Path
import argparse, hashlib, json

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'campaigns/steering-confirmation-20261129-v1'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('release',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args(); release=(ROOT/args.release).resolve()
    dest=release/'site-source/evidence'/OUT.name
    full=read(OUT/'cases.json'); plan=read(OUT/'plan.json')
    selection=read(dest/'public-selection-v1.json')
    prompts=[p['text'] for p in plan['prompts'][:2]]
    expected=[r for r in full if r['config']['prompt'] in prompts]
    published=read(dest/'cases.json')
    assert len(full)==4000 and 0<len(published)<4000
    assert published==expected, 'Public cases must exactly match the declared subset, including ratings'
    assert selection['published_prompts']==prompts
    assert selection['case_ids']==[r['id'] for r in published]
    assert selection['published_cases']==len(published)
    assert selection['canonical_private_cases_sha256']==sha(OUT/'cases.json')
    index={r['id']:r for r in published}
    for r in published:
        if r['config']['type']=='history':
            source=index[r['config']['history_source_job_id']]
            assert source['result']['token_ids']==r['config']['history_token_ids']
    for name in ['outcomes.json','report-statistics.json','review-completion-v2-audit.json','independent-completion-audit.json']:
        assert sha(OUT/name)==sha(dest/name),name
    complete=read(OUT/'independent-completion-audit.json')
    assert complete['passed'] and not complete['partial'] and complete['completed']==4000
    assert complete['checker_sha256']==sha(ROOT/'scripts/check_confirmation_evidence.py')
    assert all(r['accepted']==3820 and r['missing']==0 for r in complete['reviews'].values())
    catalogue=read(release/'site-source/catalogue.json')
    assert len(catalogue['records'])==568
    previous=read(OUT/'previous-catalogue.json'); current={r['id']:r for r in catalogue['records']}
    # Public compact records are checked by the established site validator;
    # private preservation of all544 full records is covered by the full audit.
    assert len(previous['records'])==544 and all(r['id'] in current for r in previous['records'])
    additions=[r for r in catalogue['records'] if r.get('campaign_id','').startswith(OUT.name)]
    assert len(additions)==24
    outcomes=read(dest/'outcomes.json')
    for r in additions:
        profile=next(p for p in outcomes['profiles'] if r['campaign_id']==OUT.name+'-'+p['checkpoint'] and p['setting']==r['hypothesis']['best_condition'] and not p['sample_seed'])
        for who in ['Terra','Sol']: assert r['pointwise_metrics'][who]==profile[who]
        pairs=read(release/'site-source'/r['public_finding_ref'])[r['id']]
        assert all(p['prompt'] in prompts and p['id'] in index for p in pairs)
    assert not list(release.rglob('private-key.json')) and not list(release.rglob('blinded-pack.json'))
    for path in release.rglob('*.json'):
        if path.stat().st_size== (OUT/'cases.json').stat().st_size:
            assert sha(path)!=sha(OUT/'cases.json'), 'Full response corpus must stay private'
    result={'passed':True,'scope':'Limited public selection only; full local numerical/raw-review audit is separately preserved.',
        'full_study_assignments':4000,'published_cases':len(published),'published_prompts':len(prompts),
        'canonical_case_bytes_and_ratings_preserved':True,'complete_aggregate_results_preserved':True,
        'prior_record_ids_preserved':544,'catalogue_observations':568,'full_response_corpus_published':False,
        'human_validation':'pending_actual_readers','selection_sha256':sha(dest/'public-selection-v1.json'),
        'checker_sha256':sha(Path(__file__))}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result))

if __name__=='__main__':main()
