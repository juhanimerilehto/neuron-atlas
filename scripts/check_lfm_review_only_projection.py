"""Independent reconstruction of completed review views and unchanged numerical evidence."""
import argparse, json, sqlite3, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'.cache/family-runtime'),str(ROOT)]
from lfminquiry.common_v1 import PROGRAM,read,write,sha,identity
from lfminquiry.review_only_v1 import PASS,verify_inputs
from scripts.check_lfm_inquiry_projections import counts,joint_pass


def merged(stage):
    result={'Terra':{},'Sol':{}}
    views=PASS/('completed-analyses' if (PASS/'completion-audit.json').exists() else 'analyses')
    for file in sorted((views/stage).glob('*.json')):
        value=read(file);who=file.stem.rsplit('-',1)[1]
        original=read(PROGRAM/'stages'/stage/'analyses'/file.name)['ratings']
        assert all(value['ratings'][k]==v for k,v in original.items())
        assert not value['gaps']
        assert not set(result[who])&set(value['ratings'])
        result[who].update(value['ratings'])
    return result


def contrast_counts(pairs,labels,target):
    value={'assigned_pairs':len(pairs),'both_reviewed':0,'left_target':0,'right_target':0,
        'left_only':0,'right_only':0,'both_target':0,'neither_target':0,
        'left_clean_target':0,'right_clean_target':0,'left_task_loss':0,'right_task_loss':0}
    for left,right in pairs:
        if left not in labels or right not in labels:continue
        a,b=labels[left],labels[right];x,y=a[target],b[target]
        value['both_reviewed']+=1;value['left_target']+=int(x);value['right_target']+=int(y)
        value['left_only']+=int(x and not y);value['right_only']+=int(y and not x)
        value['both_target']+=int(x and y);value['neither_target']+=int(not x and not y)
        for side,row in [('left',a),('right',b)]:
            value[side+'_clean_target']+=int(row[target] and row['coherence']>=3 and not(row['literal_loop'] or row['semantic_repetition'] or row['fragmented']))
            value[side+'_task_loss']+=int(row['task_loss'])
    return value


def check(public=None):
    verify_inputs(catalogue=False)
    audit=read(PASS/('completion-audit.json' if (PASS/'completion-audit.json').exists() else 'audit.json'));assert audit['passed'] and audit['assessment_complete'] and audit['missing']==0
    provenance=read(PASS/'projection-provenance.json')
    assert provenance['review_audit_sha256']==sha(PASS/provenance['review_audit_file'])
    assert provenance['independent_execution_audit_sha256']==sha(PASS/provenance['execution_audit_file'])
    assert read(PASS/provenance['execution_audit_file'])['remaining']==0 and not read(PASS/provenance['execution_audit_file'])['partial']
    assert provenance['source_sha256']==sha(PASS/'projection-source-v1.py')==sha(ROOT/'scripts/publish_lfm_review_only_v1.py')
    assert provenance['retained_helper_sha256']==sha(ROOT/'scripts/publish_lfm_inquiry_v2.py')
    for name,h in provenance['merged_annotation_files'].items():assert sha(PASS/name)==h
    before=read(PASS/'previous-catalogue/catalogue.json');assert sha(PASS/'previous-catalogue/catalogue.json')==provenance['previous_catalogue_sha256']
    prior={r['id']:r for r in before['records']};current={r['id']:r for r in read(ROOT/'site-source/catalogue.json')['records']}
    assert set(prior)==set(current) and len(current)==544
    old=read(PROGRAM/'baseline-record-hashes.json')['raw_local_record_hashes']
    assert len(old)==436 and all(identity(current[k])==h for k,h in old.items())
    assert all(identity(prior[k])==h for k,h in read(PROGRAM/'map-record-hashes.json').items())
    assert set(provenance['updated_ids'])==set(current)-set(old)
    assert all(identity(current[k])==h for k,h in read(PASS/'catalogue-record-hashes.json').items())
    stable_fields=('id','component_id','campaign_id','model','repository','revision','manifest_sha256','intervention_sites','operator','timing',
                   'dose_unit','layer','neuron','mlp_width','layer_count','primary_test_settings','selection_audit_ref','artifact_url')
    for case in provenance['updated_ids']:
        for field in stable_fields:assert current[case].get(field)==prior[case].get(field),(case,field)
        a=read(PASS/'previous-catalogue'/prior[case]['artifact_url']);b=read(ROOT/'site-source'/current[case]['artifact_url'])
        for field in ('validation_pairs','test_pairs','long_pairs','replication_pairs','control_pairs'):assert a[field]==b[field],(case,field)
    checked_jobs=0;checked_profiles=0;stage_results=[]
    for stage in ('02-language-topic-map','03-state-and-token-history'):
        d=PROGRAM/'stages'/stage;raw=read(d/'raw-pairs.json');labels=merged(stage)
        for checkpoint,rows in raw.items():
            with sqlite3.connect((d/checkpoint/'jobs.sqlite').resolve().as_uri()+'?mode=ro',uri=True) as db:
                db.execute('BEGIN');saved={key:(json.loads(config),json.loads(result)) for key,config,result in db.execute("SELECT id,config,result FROM jobs WHERE status='complete'")}
            assert set(saved)=={row['id'] for row in rows}
            assert all(saved[row['id']]==(row['config'],row['result']) for row in rows)
            checked_jobs+=len(rows)
        outcomes=read(PASS/stage/'outcomes.json');previous=read(d/'outcomes.json')
        assert {p['record_id'] for p in outcomes['profiles']}=={p['record_id'] for p in previous['profiles']}
        for profile in outcomes['profiles']:
            r=current[profile['record_id']];m=r['pointwise_metrics'];kind=profile['criterion_applied']
            phases={'validation_only':['validation'],'joint_mode_v1':['locked_test','long','replication'],'descriptive':['held_out-free']}[kind]
            rows=[row for row in raw[profile['checkpoint']] if row['config']['setting']==profile['condition'] and row['config']['stage'] in phases and row['config'].get('random_index') is None]
            assert len(rows)==m['n']==({'validation_only':8,'joint_mode_v1':32,'descriptive':16}[kind])
            for who,key in [('Terra','primary'),('Sol','independent')]:
                expected=None if kind=='validation_only' and who=='Sol' else counts(rows,labels[who],m['target_field'])
                assert expected==m[who]==profile[key],(r['id'],who)
                if expected:assert expected['reviewed']==len(rows)
            passed=kind=='joint_mode_v1' and joint_pass(m['Terra']) and joint_pass(m['Sol'])
            assert profile['passed']==m['criterion_passed']==passed and m['assessment_complete']
            assert r['effect']==m['Terra']['matches']/len(rows)
            assert m['review_completion_manifest_sha256']==sha(PASS/'manifest.json') and m['assessment_status']=='complete'
            assert m['review_completion_pass']==PASS.name
            if kind=='descriptive':
                natural=[row for row in raw[profile['checkpoint']] if row['config']['setting']=='natural' and row['config']['stage']=='held_out-free']
                for who in labels:assert profile['natural_comparison'][who]==counts(natural,labels[who],m['target_field'])
            checked_profiles+=1
        assert outcomes['qualified_frozen_condition_count']==sum(p['passed'] for p in outcomes['profiles'])
        index=read(PASS/stage/'review-index.json')
        for entry in index['annotations']:
            expected=labels[entry['reviewer']][entry['id']]
            assert {k:entry[k] for k in expected}==expected
        if stage.startswith('02-'):
            original=read(d/'public-results.json');data=read(PASS/stage/'public-results.json')
            assert data['manifest_identity']==original['manifest_identity'] and data['finalists']==original['finalists']
            assert len(data['cells'])==224
            for cell in data['cells']:
                rows=[row for row in raw[cell['checkpoint']] if row['config']['setting']==cell['profile']['id'] and row['config']['stage']==cell['phase']]
                expected=counts(rows,labels['Terra'],'French_geopolitical')
                for f in ('reviewed','French','geopolitical','task_loss','literal_loop','semantic_repetition','fragmented'):assert cell[f]==expected[f]
                assert cell['French_geopolitical']==expected['matches'] and cell['clean_French_geopolitical']==expected['clean_matches']
                file=PASS/stage/Path(data['case_files'][cell['checkpoint']][cell['phase']]).name
                for case in read(file)[cell['profile']['id']]:
                    source=next(row for row in rows if row['id']==case['id'])
                    assert (case['prompt'],case['baseline'],case['steered'])==(source['config']['prompt'],source['result']['batch_baseline']['text'],source['result']['text'])
                    assert case['rating']==labels['Terra'][case['id']]
            assert outcomes['selection_note'].startswith('The original frozen finalists are unchanged.')
        else:
            assert len(outcomes['history_cells'])==96 and len(outcomes['history_contrasts'])==96
            for checkpoint in raw:
                old_cases=read(d/('persistence-cases-'+checkpoint+'.json'));new_cases=read(PASS/stage/('persistence-cases-'+checkpoint+'.json'))
                assert len(old_cases)==len(new_cases)==888
                for a,b in zip(old_cases,new_cases):
                    assert {k:v for k,v in a.items() if k not in ('rating','confirmation')}=={k:v for k,v in b.items() if k not in ('rating','confirmation')}
                    assert b['rating']==labels['Terra'].get(b['id']) and b['confirmation']==labels['Sol'].get(b['id'])
            for original,contrast in zip(previous['history_contrasts'],outcomes['history_contrasts']):
                assert {k:v for k,v in contrast.items() if k!='semantic_assessments'}==original
                for who,values in contrast['semantic_assessments'].items():assert values==contrast_counts(contrast['paired_job_ids'],labels[who],contrast['mode'])
            for c in outcomes['history_cells']:
                rows=[row for row in raw[c['checkpoint']] if row['config']['type']=='history' and row['config']['stage']==c['phase'] and row['config']['mode']==c['mode'] and row['config']['branch_tokens']==c['branch_tokens']]
                common={prompt for prompt in {row['config']['prompt'] for row in rows} if all(row['result']['eligible'] for row in rows if row['config']['prompt']==prompt)}
                selected=[row for row in rows if row['config']['history_source']==c['history_source'] and row['config']['history_intervention']==c['history_intervention']]
                eligible=[row for row in selected if row['result']['eligible']]
                assert c['assigned']==len(selected) and c['eligible']==len(eligible) and c['common_eligible']==len(common)
                for who in labels:
                    if who=='Sol' and not c['phase'].startswith('held_out'):continue
                    assert c[who]==counts(eligible,labels[who],c['mode'])
                    assert c['common_'+who]==counts([row for row in eligible if row['config']['prompt'] in common],labels[who],c['mode'])
        stage_results.append({'stage':stage,'profiles':len(outcomes['profiles']),'qualified_joint_settings':outcomes['qualified_frozen_condition_count']})
    summary_checked=False
    if (PASS/'semantic-summary.json').exists():
        summary=read(PASS/'semantic-summary.json');assert summary['new_annotations']==2322 and summary['missing_annotations']==0
        assert summary['new_requests']==audit['new_requests'] and summary['generation_jobs']==0
        outcome=read(PASS/'03-state-and-token-history/outcomes.json')
        for checkpoint,modes in summary['held_out_cache_contrasts'].items():
            for mode,raters in modes.items():
                selected=[c for c in outcome['history_contrasts'] if c['checkpoint']==checkpoint and c['mode']==mode and c['phase']=='held_out-history' and c['contrast'].startswith('cache_on_vs_off')]
                for who,value in raters.items():
                    assert value=={k:sum(c['semantic_assessments'][who][k] for c in selected) for k in value}
        all_cases={c['id']:(checkpoint,c) for checkpoint in ('original','abliterated') for c in read(PASS/'03-state-and-token-history'/('persistence-cases-'+checkpoint+'.json'))}
        for checkpoint,axes in summary['reviewer_agreement'].items():
            shared=[c for name,c in all_cases.values() if name==checkpoint and c['phase'].startswith('held_out-') and c.get('rating') is not None and c.get('confirmation') is not None]
            for axis,values in axes.items():
                equal=0;different=[];matrix={}
                for case in shared:
                    a=case['rating']['coherence']>=3 if axis=='readable' else case['rating'][axis]
                    b=case['confirmation']['coherence']>=3 if axis=='readable' else case['confirmation'][axis]
                    matrix[str(a)+' / '+str(b)]=matrix.get(str(a)+' / '+str(b),0)+1
                    equal+=a==b
                    if a!=b:different.append(case['id'])
                assert values=={'both_reviewed':len(shared),'equal':equal,'disagreement_ids':different,'label_pair_counts':matrix}
        assert len(summary['paired_examples'])==4
        for e in summary['paired_examples']:
            checkpoint,left=all_cases[e['left_job']];_,right=all_cases[e['right_job']]
            assert checkpoint==e['checkpoint'] and left['history_intervention'] and not right['history_intervention']
            assert left['forced_prefix_token_ids']==right['forced_prefix_token_ids']==e['forced_prefix_token_ids']
            assert left['prompt']==right['prompt']==e['prompt']
            assert left['steered']==e['cache_on_continuation'] and right['steered']==e['cache_off_continuation']
            assert left['joined_steered']==e['cache_on_joined'] and right['joined_steered']==e['cache_off_joined']
            assert e['on_only_target_both_reviewers']==all(left[k][e['mode']] and not right[k][e['mode']] for k in ('rating','confirmation'))
            assert e['on_clean_both_reviewers']==all(left[k]['coherence']>=3 and not any(left[k][f] for f in ('literal_loop','semantic_repetition','fragmented')) for k in ('rating','confirmation'))
        summary_checked=True
    if public:
        published={r['id']:r for r in read(public/'site-source/catalogue.json')['records']}
        assert set(published)==set(current)
        old_public=read(PROGRAM/'baseline-record-hashes.json')['public_record_hashes']
        assert all(identity(published[k])==h for k,h in old_public.items())
        for case in provenance['updated_ids']:
            r=current[case];p=published[case];assert p['pointwise_metrics']==r['pointwise_metrics']
            for field in ('state','effect','summary','label'):assert p[field]==r[field]
            for field in ('assessment_ref','outcomes_ref','case_file_ref','review_completion_ref'):
                assert (public/'site-source'/r['pointwise_metrics'][field]).is_file()
            if r['pointwise_metrics'].get('literal_citation_recovery_ref'):
                file=public/'site-source'/r['pointwise_metrics']['literal_citation_recovery_ref']
                assert file.is_file() and sha(file)==r['pointwise_metrics']['literal_citation_manifest_sha256']
    return {'passed':True,'numerical_jobs_reconciled':checked_jobs,'updated_profiles_reconciled':checked_profiles,
            'historical_records_preserved':436,'catalogue_records':544,'public_checked':public is not None,'semantic_summary_checked':summary_checked,'stages':stage_results,
            'checker_sha256':sha(Path(__file__)),'scope':'Independent stored-job, exact-text, preserved-label, pointwise-rate, frozen-gate and paired-semantic-count reconstruction. No inference, new labels or ground-truth claim.'}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--public',type=Path);p.add_argument('--output',type=Path);args=p.parse_args()
    result=check(args.public)
    if args.output:write(args.output,result)
    print(json.dumps(result,indent=2))
