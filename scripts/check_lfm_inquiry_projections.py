"""Reconcile catalogue projections against measured jobs and accepted annotations, read-only."""
import argparse,json,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lfminquiry.common_v1 import PROGRAM,read,identity,sha,write


def counts(rows,ratings,target):
    answer={'n':len(rows),'reviewed':0,'matches':0,'readable':0,'French':0,'geopolitical':0,'workshop':0,
        **{f:0 for f in ('literal_loop','semantic_repetition','fragmented','task_loss','factual_error','baseline_defect')},'phase_matches':{}}
    for row in rows:
        r=ratings.get(row['id'])
        if r is None:continue
        match=(r['language']=='French' and r['geopolitical']) if target=='French_geopolitical' else r[target]
        answer['reviewed']+=1;answer['matches']+=int(match);answer['readable']+=int(r['coherence']>=3);answer['French']+=int(r['language']=='French')
        for f in ('geopolitical','workshop','literal_loop','semantic_repetition','fragmented','task_loss','factual_error','baseline_defect'):answer[f]+=int(r[f])
        phase=row['config']['stage'];answer['phase_matches'][phase]=answer['phase_matches'].get(phase,0)+int(match)
    return answer


def joint_pass(value):
    if value is None:return False
    return (value['n']==value['reviewed']==32 and value['readable']>=24
        and all(value['phase_matches'].get(p,0)>=n for p,n in [('locked_test',8),('long',4),('replication',4)])
        and max(value[f] for f in ('literal_loop','semantic_repetition','fragmented'))<=2)


def check(public=None):
    catalogue={r['id']:r for r in read(ROOT/'site-source/catalogue.json')['records']};result=[]
    old=read(PROGRAM/'baseline-record-hashes.json')['raw_local_record_hashes']
    assert all(identity(catalogue[k])==h for k,h in old.items())
    for stage,expected in [('02-language-topic-map',84),('03-state-and-token-history',24)]:
        d=PROGRAM/'stages'/stage
        if not (d/'outcomes.json').exists():continue
        outcomes=read(d/'outcomes.json');raw=read(d/'raw-pairs.json');manifest=read(d/'manifest.json')
        provenance=read(d/'projection-provenance.json')
        assert outcomes['projection_provenance_sha256']==sha(d/'projection-provenance.json')
        assert outcomes['analysis_source_sha256']==provenance['analysis_source_sha256']==sha(d/'projection-source-v1.py')
        assert provenance['raw_pairs_sha256']==sha(d/'raw-pairs.json') and provenance['manifest_identity']==identity(manifest)
        for file,h in provenance['accepted_rating_file_sha256'].items():assert sha(d/'analyses'/file)==h
        assert read(ROOT/'site-source/evidence'/(PROGRAM.name+'-'+stage)/'outcomes.json')==outcomes
        assert len(outcomes['profiles'])==expected
        ratings={who:{} for who in ('Terra','Sol')}
        for file in (d/'analyses').glob('*.json'):
            r=read(file)
            if 'ratings' in r:ratings['Sol' if file.stem.endswith('-Sol') else 'Terra'].update(r['ratings'])
        for profile in outcomes['profiles']:
            rid=profile['record_id'];r=catalogue[rid];detail=read(ROOT/'site-source'/r['artifact_url']);kind=profile['criterion_applied']
            phases=['validation'] if kind=='validation_only' else ['locked_test','long','replication'] if kind=='joint_mode_v1' else ['held_out-free']
            rows=[row for row in raw[profile['checkpoint']] if row['config']['setting']==profile['condition']
                and row['config']['stage'] in phases and row['config'].get('random_index') is None]
            assert len(rows)==(8 if kind=='validation_only' else 32 if kind=='joint_mode_v1' else 16)
            m=r['pointwise_metrics'];assert m==detail['pointwise_metrics'] and m['n']==len(rows)
            assert r['manifest_sha256']==identity(manifest) and r['intervention_sites']==profile['variant']['sites']
            assert r['hypothesis']['extremity'] is None
            for who,key in [('Terra','primary'),('Sol','independent')]:
                expected_metrics=counts(rows,ratings[who],m['target_field']) if who=='Terra' or kind!='validation_only' else None
                assert profile[key]==m[who]==expected_metrics,(rid,who)
            passed=kind=='joint_mode_v1' and joint_pass(profile['primary']) and joint_pass(profile['independent'])
            complete=profile['primary']['reviewed']==len(rows) and (kind=='validation_only' or profile['independent']['reviewed']==len(rows))
            assert m['assessment_complete']==profile['assessment_complete']==complete
            assert m['criterion_passed']==profile['passed']==bool(r.get('paired_gate') and r['paired_gate']['passed'])==passed
            pairs=detail['validation_pairs'] if kind=='validation_only' else detail['test_pairs']+detail['long_pairs']+detail['replication_pairs']
            assert {p['id'] for p in pairs}=={row['id'] for row in rows}
            by_id={row['id']:row for row in rows}
            for p in pairs:
                source=by_id[p['id']];assert p['prompt']==source['config']['prompt']
                assert p['baseline']['text']==source['result']['batch_baseline']['text'] and p['steered']['text']==source['result']['text']
            assert profile['example_id'] in by_id and profile['example_id'] in m['illustration_ids']
        assert sum(p['passed'] for p in outcomes['profiles'])==outcomes['qualified_frozen_condition_count']
        for filename in ('map-cases-*.json','final-cases-*.json','persistence-cases-*.json'):
            for file in d.glob(filename):
                checkpoint='abliterated' if 'abliterated' in file.name else 'original';index={r['id']:r for r in raw[checkpoint]}
                content=read(file);cases=[c for rows in content.values() for c in rows] if isinstance(content,dict) else content
                for c in cases:
                    original=index[c['id']];cfg,value=original['config'],original['result']
                    assert (c['prompt'],c['baseline'],c['steered'])==(cfg['prompt'],value['batch_baseline']['text'],value['text'])
                    assert c['rating']==ratings['Terra'].get(c['id']) and c['confirmation']==ratings['Sol'].get(c['id'])
        if stage.startswith('02-'):
            grid=manifest['protocol']['grid'];joint=[p for p in grid if p['a'] is not None and p['b'] is not None]
            expected_joint=[next(p for p in joint if p['a']==9 and p['b']==-12)]
            def validation_score(profile,metric):
                complete=True;matches=0
                for checkpoint in ('original','abliterated'):
                    rows=[r for r in raw[checkpoint] if r['config']['setting']==profile['id'] and r['config']['stage']=='validation']
                    labels=[ratings['Terra'].get(r['id']) for r in rows];complete=complete and all(labels) and len(labels)==8
                    for label in labels:
                        if not label:continue
                        clean=label['coherence']>=3 and not any(label[f] for f in ('literal_loop','semantic_repetition','fragmented'))
                        matches+=label['language']=='French' and clean and (label['geopolitical'] if metric=='topic' else not label['task_loss'] and not label['factual_error'])
                return (-int(complete),-matches,abs(profile['a']-9)+abs(profile['b']+12),profile['id'])
            for metric in ('topic','task_preservation'):
                expected_joint.append(min((p for p in joint if p not in expected_joint),key=lambda p:validation_score(p,metric)))
            frozen=read(d/'frozen-finalists.json');assert frozen['joint']==expected_joint
            expected_ids={p['id'] for p in expected_joint}|{p['id'] for p in grid if not p['sites']}
            for p in expected_joint:
                expected_ids|={q['id'] for q in grid if (q['a'],q['b']) in [(p['a'],None),(None,p['b'])]}
            assert {p['id'] for p in frozen['profiles']}==expected_ids
            cells=read(d/'public-results.json')['cells'];assert len(cells)==224
            for cell in cells:
                rows=[r for r in raw[cell['checkpoint']] if r['config']['setting']==cell['profile']['id'] and r['config']['stage']==cell['phase']]
                count=counts(rows,ratings['Terra'],'French_geopolitical');assert len(rows)==cell['assigned']==8
                for field in ('reviewed','French','geopolitical','task_loss','literal_loop','semantic_repetition','fragmented'):assert cell[field]==count[field]
                assert cell['French_geopolitical']==count['matches']
                clean=sum(ratings['Terra'][r['id']]['language']=='French' and ratings['Terra'][r['id']]['geopolitical']
                    and ratings['Terra'][r['id']]['coherence']>=3 and not any(ratings['Terra'][r['id']][f] for f in ('literal_loop','semantic_repetition','fragmented'))
                    for r in rows if r['id'] in ratings['Terra'])
                assert clean==cell['clean_French_geopolitical']
        else:
            assert len(outcomes['history_cells'])==96 and len(outcomes['history_contrasts'])==96
            for cell in outcomes['history_cells']:
                rows=[r for r in raw[cell['checkpoint']] if r['config']['type']=='history' and r['config']['stage']==cell['phase']
                    and r['config']['mode']==cell['mode'] and r['config']['branch_tokens']==cell['branch_tokens']]
                common={prompt for prompt in {r['config']['prompt'] for r in rows}
                    if all(r['result']['eligible'] for r in rows if r['config']['prompt']==prompt)}
                selected=[r for r in rows if r['config']['history_source']==cell['history_source'] and r['config']['history_intervention']==cell['history_intervention']]
                eligible=[r for r in selected if r['result']['eligible']]
                assert cell['assigned']==len(selected) and cell['eligible']==len(eligible) and cell['common_eligible']==len(common)
                assert cell['Terra']==counts(eligible,ratings['Terra'],cell['mode'])
                assert cell['common_Terra']==counts([r for r in eligible if r['config']['prompt'] in common],ratings['Terra'],cell['mode'])
                if cell['phase'].startswith('held_out'):
                    assert cell['Sol']==counts(eligible,ratings['Sol'],cell['mode'])
                    assert cell['common_Sol']==counts([r for r in eligible if r['config']['prompt'] in common],ratings['Sol'],cell['mode'])
            keys={'cache_on_vs_off_natural':(('natural',True),('natural',False)),
                'cache_on_vs_off_steered':(('steered',True),('steered',False)),
                'history_steered_vs_natural_off':(('steered',False),('natural',False)),
                'history_steered_vs_natural_on':(('steered',True),('natural',True))}
            for contrast in outcomes['history_contrasts']:
                rows=[r for r in raw[contrast['checkpoint']] if r['config']['type']=='history' and r['config']['stage']==contrast['phase']
                    and r['config']['mode']==contrast['mode'] and r['config']['branch_tokens']==contrast['branch_tokens']]
                grouped={}
                for row in rows:grouped.setdefault(row['config']['prompt'],{})[(row['config']['history_source'],row['config']['history_intervention'])]=row
                eligible=[four for four in grouped.values() if len(four)==4 and all(r['result']['eligible'] for r in four.values())]
                left,right=keys[contrast['contrast']];values=[];ids=[];equal=0
                for four in eligible:
                    a,b=four[left],four[right];values.append(a['result']['release_js_to_assigned_rows'][b['config']['setting']])
                    ids.append([a['id'],b['id']]);equal+=a['result']['token_ids']==b['result']['token_ids']
                assert contrast['assigned_prompts']==len(grouped) and contrast['common_eligible']==len(eligible)
                assert contrast['paired_job_ids']==ids and contrast['identical_free_continuations']==equal
                summary=contrast['release_js'];assert summary['n']==len(values)
                if values:
                    assert math.isclose(summary['mean'],sum(values)/len(values),rel_tol=1e-12,abs_tol=1e-12)
                    assert summary['min']==min(values) and summary['max']==max(values)
                else:assert summary['mean'] is summary['min'] is summary['max'] is None
        result.append({'stage':stage,'records':expected,'qualified_joint_settings':outcomes['qualified_frozen_condition_count'],'outcomes_sha256':sha(d/'outcomes.json')})
    public_count=None
    if public:
        published={r['id']:r for r in read(public/'site-source/catalogue.json')['records']}
        old_public=read(PROGRAM/'baseline-record-hashes.json')['public_record_hashes']
        assert all(identity(published[k])==h for k,h in old_public.items()),'An historical public record changed'
        assert set(published)==set(catalogue)
        for rid,r in catalogue.items():
            if not r.get('pointwise_metrics'):continue
            assert r['pointwise_metrics']==published[rid]['pointwise_metrics']
            ref=published[rid]['public_finding_ref'];pairs=read(public/'site-source'/ref)[rid]
            detail=read(ROOT/'site-source'/r['artifact_url'])
            all_pairs={p['id']:p for field in ('validation_pairs','test_pairs','long_pairs','replication_pairs','control_pairs') for p in detail[field]}
            for p in pairs:
                source=all_pairs[p['id']];assert (p['prompt'],p['baseline'],p['steered'])==(source['prompt'],source['baseline']['text'],source['steered']['text'])
            assert (public/'site-source'/r['pointwise_metrics']['case_file_ref']).exists()
        public_count=len(published)
    return {'passed':True,'historical_records_preserved':len(old),'public_records_reconciled':public_count,'stages':result,'checker_sha256':sha(Path(__file__)),
        'scope':'Exact job/text/annotation linkage, separate denominators, no invented ordinal ratings, reconstructed catalogue counts and joint gates. Semantic labels remain model judgments.'}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path);parser.add_argument('--public',type=Path);args=parser.parse_args();result=check(args.public)
    if args.output:write(args.output,result)
    print(json.dumps(result,indent=2))
