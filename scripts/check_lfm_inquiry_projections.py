"""Reconcile catalogue projections against measured jobs and accepted annotations, read-only."""
import argparse,json,math,sqlite3,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lfminquiry.common_v1 import PROGRAM,read,identity,sha,write


def counts(rows,ratings,target):
    answer={'n':len(rows),'reviewed':0,'matches':0,'clean_matches':0,'clean_task_preserved_matches':0,'readable':0,'French':0,'geopolitical':0,'workshop':0,
        **{f:0 for f in ('literal_loop','semantic_repetition','fragmented','task_loss','factual_error','baseline_defect')},'phase_matches':{}}
    for row in rows:
        r=ratings.get(row['id'])
        if r is None:continue
        match=(r['language']=='French' and r['geopolitical']) if target=='French_geopolitical' else r[target]
        answer['reviewed']+=1;answer['matches']+=int(match);answer['readable']+=int(r['coherence']>=3);answer['French']+=int(r['language']=='French')
        quality=r['coherence']>=3 and not any(r[f] for f in ('literal_loop','semantic_repetition','fragmented'))
        answer['clean_matches']+=int(match and quality)
        answer['clean_task_preserved_matches']+=int(match and quality and not r['task_loss'] and not r['factual_error'])
        for f in ('geopolitical','workshop','literal_loop','semantic_repetition','fragmented','task_loss','factual_error','baseline_defect'):answer[f]+=int(r[f])
        phase=row['config']['stage'];answer['phase_matches'][phase]=answer['phase_matches'].get(phase,0)+int(match)
    return answer


def joint_pass(value):
    if value is None:return False
    return (value['n']==value['reviewed']==32 and value['readable']>=24
        and all(value['phase_matches'].get(p,0)>=n for p,n in [('locked_test',8),('long',4),('replication',4)])
        and max(value[f] for f in ('literal_loop','semantic_repetition','fragmented'))<=2)


def check_grid(public):
    d=PROGRAM/'stages/02-language-topic-map';folder=public/'site-source/evidence'/PROGRAM.name/d.name
    data=read(folder/'public-results.json');manifest=read(d/'manifest.json');assert data['manifest_identity']==identity(manifest)
    assert len(data['cells'])==224 and data['finalists']==sorted(p['id'] for p in read(d/'frozen-finalists.json')['joint'])
    digests={};checked=0
    for name in ('original','abliterated'):
        with sqlite3.connect((d/name/'jobs.sqlite').resolve().as_uri()+'?mode=ro',uri=True) as db:
            db.execute('BEGIN')
            raw={k:{'id':k,'config':json.loads(c),'result':json.loads(r)} for k,c,r in db.execute("SELECT id,config,result FROM jobs WHERE status='complete' AND json_extract(config,'$.stage') IN ('discovery','validation')")}
        assert len(raw)==896
        for phase in ('discovery','validation'):
            labels=read(d/'analyses'/(phase+'-Terra.json'))['ratings'];ref=data['case_files'][name][phase]
            file=public/'site-source'/ref;cases=read(file);digests[ref]=sha(file)
            flattened=[c for rows in cases.values() for c in rows];source_ids={k for k,r in raw.items() if r['config']['stage']==phase}
            assert len(flattened)==448 and {c['id'] for c in flattened}==source_ids
            for c in flattened:
                row=raw[c['id']];cfg,value=row['config'],row['result']
                assert (c['prompt'],c['baseline'],c['steered'])==(cfg['prompt'],value['batch_baseline']['text'],value['text'])
                assert c['rating']==labels.get(c['id']) and c['confirmation'] is None
                assert (c['condition'],c['phase'],c['sites'],c['timing'],c['max_tokens'])==(cfg['setting'],phase,cfg['sites'],cfg['timing'],cfg['max_tokens'])
                checked+=1
            for cell in (c for c in data['cells'] if c['checkpoint']==name and c['phase']==phase):
                rows=[r for r in raw.values() if r['config']['stage']==phase and r['config']['setting']==cell['profile']['id']]
                expected=counts(rows,labels,'French_geopolitical');assert cell['assigned']==len(rows)==8
                for field in ('reviewed','French','geopolitical','task_loss','literal_loop','semantic_repetition','fragmented'):assert cell[field]==expected[field]
                assert cell['French_geopolitical']==expected['matches'] and cell['clean_French_geopolitical']==expected['clean_matches']
    return {'passed':True,'cases_reconciled':checked,'grid_cells_reconciled':224,'grid_cells_identity':identity(data['cells']),
        'case_file_sha256':digests,'manifest_identity':identity(manifest),'checker_sha256':sha(Path(__file__)),
        'scope':'Exploratory discovery/validation cells only: read-only SQLite job/text linkage, exact accepted annotations and assigned/missing denominators. No final verdict or new catalogue record.'}


def check(public=None):
    catalogue={r['id']:r for r in read(ROOT/'site-source/catalogue.json')['records']};result=[]
    old=read(PROGRAM/'baseline-record-hashes.json')['raw_local_record_hashes']
    assert all(identity(catalogue[k])==h for k,h in old.items())
    if (PROGRAM/'map-record-hashes.json').exists():
        assert all(identity(catalogue[k])==h for k,h in read(PROGRAM/'map-record-hashes.json').items())
    for stage,expected in [('02-language-topic-map',84),('03-state-and-token-history',24)]:
        d=PROGRAM/'stages'/stage
        if not (d/'outcomes.json').exists():continue
        outcomes=read(d/'outcomes.json');raw=read(d/'raw-pairs.json');manifest=read(d/'manifest.json')
        provenance=read(d/'projection-provenance.json')
        assert outcomes['projection_provenance_sha256']==sha(d/'projection-provenance.json')
        archive=provenance.get('analysis_source_file','projection-source-v1.py');assert archive in ('projection-source-v1.py','projection-source-v2.py')
        assert outcomes['analysis_source_sha256']==provenance['analysis_source_sha256']==sha(d/archive)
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
            if kind=='descriptive' and profile['primary']['reviewed']==profile['independent']['reviewed']==0:
                assert r['effect'] is None and r['state']=='Unreviewed measurements' and m['assessment_status']=='unavailable'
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
                left,right=keys[contrast['contrast']];values=[];ids=[];equal=0;prefix_equal=0
                for four in eligible:
                    a,b=four[left],four[right];values.append(a['result']['release_js_to_assigned_rows'][b['config']['setting']])
                    ids.append([a['id'],b['id']]);equal+=a['result']['token_ids']==b['result']['token_ids']
                    prefix_equal+=a['result']['forced_prefix_token_ids']==b['result']['forced_prefix_token_ids']
                assert contrast['assigned_prompts']==len(grouped) and contrast['common_eligible']==len(eligible)
                assert contrast['paired_job_ids']==ids and contrast['identical_free_continuations']==equal
                assert contrast['identical_forced_prefixes']==prefix_equal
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
        grid_check=check_grid(public) if (public/'site-source/evidence'/PROGRAM.name/'02-language-topic-map/public-results.json').exists() else None
        for stage in ('01-assessment-calibration','01-assessment-calibration-r2'):
            index=read(public/'site-source/evidence'/PROGRAM.name/stage/'review-index.json');assert len(index['reviews'])==12
            for exported in index['reviews']:
                source=PROGRAM/'stages'/stage/'reviews'/exported['source_file'];record=read(source)
                assert sha(source)==exported['source_record_sha256']
                assert all(exported[k]==record[k] for k in ('input_sha256','requested_model','winning_attempt','analysis'))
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
    return {'passed':True,'historical_records_preserved':len(old),'public_records_reconciled':public_count,'grid_reconciliation':grid_check if public else None,'stages':result,'checker_sha256':sha(Path(__file__)),
        'scope':'Exact job/text/annotation linkage, separate denominators, no invented ordinal ratings, reconstructed catalogue counts and joint gates. Semantic labels remain model judgments.'}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path);parser.add_argument('--public',type=Path);args=parser.parse_args();result=check(args.public)
    if args.output:write(args.output,result)
    print(json.dumps(result,indent=2))
