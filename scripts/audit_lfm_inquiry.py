"""Independent read-only reconciliation of inquiry jobs, raw reviews and frozen provenance."""
import argparse,hashlib,json,math,sqlite3,sys
from datetime import datetime,timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'.cache/family-runtime'),str(ROOT),str(ROOT/'worker'),str(ROOT/'engine')]
from lfminquiry.common_v1 import PROGRAM,read,sha,identity,verify,write


def review_check(record):
    from lfminquiry import review_v1,review_v2
    module=review_v2 if record['analysis']['schema_version'].endswith('v2') else review_v1
    folder=PROGRAM/('codex-confirm' if record['requested_model']=='gpt-6.1-sol' else 'codex')
    key=record['input_sha256'];bundle=read(folder/(key+'.bundle.json'));wire=read(folder/(key+'.wire.json'));mapping=read(folder/(key+'.reference-map.json'))
    expected_wire,expected_mapping=module.transport.compact(bundle)
    assert expected_wire==wire and expected_mapping==mapping
    assert key==identity({'bundle':bundle,'instruction':module.INSTRUCTION,'schema':module.schema(),'model':record['requested_model'],'effort':'medium'})
    attempt=record['winning_attempt'];assert attempt in (1,2)
    stem=folder/(key+'.attempt-'+str(attempt))
    assert read(Path(str(stem)+'.execution.json'))['returncode']==0
    events=[json.loads(line) for line in Path(str(stem)+'.events.jsonl').read_text(encoding='utf-8').splitlines() if line.startswith('{')]
    assert any(e.get('type')=='turn.completed' for e in events)
    assert not any(e.get('item',{}).get('type') in ('command_execution','mcp_tool_call','web_search','file_change') for e in events)
    raw=read(Path(str(stem)+'.response.json'));module.validate(raw,wire)
    expanded=module.transport.expand(raw,mapping);module.validate(expanded,bundle);assert expanded==record['analysis']
    request=read(Path(str(stem)+'.request.json'))
    prompt=module.INSTRUCTION+'\nEVIDENCE:\n'+json.dumps(wire,ensure_ascii=False)
    assert request['prompt_sha256']==hashlib.sha256(prompt.encode()).hexdigest()
    return key


def audit(partial=False,weights=False):
    from familylab.runtime import verify as runtime_verify
    runtime_verify()
    from transformers import AutoTokenizer
    plan=read(PROGRAM/'programme.json');assert sha(ROOT/'lfminquiry/programme_v1.py')==plan['source_sha256']
    amendment=read(PROGRAM/'premeasurement-orchestration-v2.json')
    for file,h in amendment['source_sha256'].items():assert sha(ROOT/file)==h
    recovery_path=PROGRAM/'review-acceptance-recovery-v1.json'
    recovery=read(recovery_path) if recovery_path.exists() else None
    preserved={}
    if recovery:
        for file,h in recovery['source_sha256'].items():assert sha(ROOT/file)==h
        assert recovery['numerical_manifest_identities']==plan['stage_manifest_identities']
        assert sha(PROGRAM/'review-recovery-preserved-jobs-v1.json')==recovery['preserved_job_hashes_sha256']
        preserved=read(PROGRAM/'review-recovery-preserved-jobs-v1.json')['job_hashes']
    original=read(ROOT/'campaigns/paired-lfm25-350m-v1/original/model.json')
    tokenizer=AutoTokenizer.from_pretrained(original['snapshot'],local_files_only=True,trust_remote_code=False)
    baseline=read(PROGRAM/'baseline-record-hashes.json')
    catalogue={r['id']:r for r in read(ROOT/'site-source/catalogue.json')['records']}
    assert all(k in catalogue and identity(catalogue[k])==h for k,h in baseline['raw_local_record_hashes'].items()),'An historical catalogue record changed'
    for name in ('original','abliterated'):
        info=read(ROOT/'campaigns/paired-lfm25-350m-v1'/name/'model.json')
        for file,meta in info['files'].items():
            if file.endswith('.safetensors') and not weights:continue
            path=Path(info['weight_path']) if file=='model.safetensors' else Path(info['snapshot'])/file
            assert path.stat().st_size==meta['bytes'] and sha(path)==meta['sha256'], 'Pinned model file mismatch: '+name+'/'+file
    stages=[];totals={'original':0,'abliterated':0};review_keys=set()
    root_events=[json.loads(line) for line in (PROGRAM/'events.jsonl').read_text(encoding='utf-8').splitlines()] if (PROGRAM/'events.jsonl').exists() else []
    for stage in plan['finite_stages']:
        d=PROGRAM/'stages'/stage;m=read(d/'manifest.json');verify(m)
        assert identity(m)==plan['stage_manifest_identities'][stage]
        finished=(d/'audit.json').exists() and read(d/'audit.json')['passed']
        if not partial:assert finished,stage+' is unfinished'
        counts={};ineligible={};expected=None
        if stage=='02-language-topic-map' and (d/'frozen-finalists.json').exists():
            f=read(d/'frozen-finalists.json');expected={'discovery':448,'validation':448,'locked_test':16*len(f['profiles']),
                'long':8*len(f['profiles']),'replication':8*len(f['profiles']),'random_controls':32*len(f['joint'])}
        if stage=='03-state-and-token-history':expected={'development-free':104,'development-history':192,'held_out-free':208,'held_out-history':384}
        raw=read(d/'raw-pairs.json') if (d/'raw-pairs.json').exists() else None
        for name in ('original','abliterated'):
            path=d/name/'jobs.sqlite';counts[name]={};ineligible[name]=0
            if not path.exists():continue
            with sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True) as db:
                db.execute('BEGIN')
                journal_identity=identity({'manifest':identity(m),'model':name})
                assert db.execute("SELECT value FROM metadata WHERE key='identity'").fetchone()[0]==journal_identity
                assigned,complete=db.execute("SELECT count(*),sum(status='complete') FROM jobs").fetchone();complete=complete or 0
                if finished:assert assigned==complete
                totals[name]+=assigned
                counts[name]=dict(db.execute("SELECT json_extract(config,'$.stage'),count(*) FROM jobs WHERE status='complete' GROUP BY1".replace('BY1','BY 1')))
                if finished:assert counts[name]==expected
                published_raw={r['id']:r for r in raw[name]} if raw else None
                if raw:assert len(published_raw)==complete
                for key,c,r,status in db.execute('SELECT id,config,result,status FROM jobs'):
                    cfg=json.loads(c);assert key==identity({'identity':journal_identity,'config':cfg})
                    if status!='complete':assert partial;continue
                    value=json.loads(r)
                    if stage=='02-language-topic-map' and key in preserved.get(name,{}):
                        assert identity({'config':cfg,'result':value})==preserved[name][key], 'A completed pre-recovery generation changed'
                    if published_raw is not None:assert published_raw[key]=={'id':key,'config':cfg,'result':value}
                    assert tokenizer.decode(value['token_ids'],skip_special_tokens=True)==value['text']
                    anchor=value['batch_baseline'];assert tokenizer.decode(anchor['token_ids'],skip_special_tokens=True)==anchor['text']
                    if cfg['type']=='history':
                        source=db.execute('SELECT config,result FROM jobs WHERE id=?',(cfg['history_source_job_id'],)).fetchone();assert source
                        source_cfg,source_value=map(json.loads,source)
                        assert source_cfg['prompt']==cfg['prompt'] and source_value['token_ids']==cfg['history_token_ids']
                        k=cfg['branch_tokens'];eligible=len(cfg['history_token_ids'])>=k and 7 not in cfg['history_token_ids'][:k]
                        assert value['eligible']==eligible
                        if not eligible:
                            ineligible[name]+=1;assert not value['token_ids'] and value['termination']=='ineligible_history';continue
                        assert value['forced_prefix_token_ids']==cfg['history_token_ids'][:k]
                        assert value['first_free_prediction_index']==k
                        assert tokenizer.decode(value['forced_prefix_token_ids'],skip_special_tokens=True)==value['assistant_prefix_context']
                        assert all(p<k for p in value['intervention']['active_prediction_positions'])
                        assert value['intervention']['release_intervention_off']
                        distances=[value['release_js_to_same_history_unmodified'],*value['release_js_to_assigned_rows'].values()]
                        assert all(math.isfinite(x) and -1e-8<=x<=math.log(2)+1e-5 for x in distances)
                    if cfg['condition']=='baseline':assert value['token_ids']==anchor['token_ids'] and value['text']==anchor['text']
        if expected and finished:
            assert all(sum(counts[n].values())==read(d/'audit.json')['counts'][n] for n in counts)
        if stage.startswith(('02-','03-')):
            receipt=read(d/'preregistration-receipt.json')
            assert receipt['pages_verified'] and receipt['manifest_identity']==identity(m) and receipt['measured_jobs_at_publication']==0
            release=ROOT/receipt['deployment']['directory']/'site-source/evidence'/PROGRAM.name/stage/'manifest.json'
            assert read(release)==m
            for e in root_events:
                if e.get('stage')=='running' and e.get('current_stage')==stage:assert datetime.fromisoformat(e['timestamp_utc'])>=datetime.fromisoformat(receipt['verified_at_utc'])
            assert sum(e.get('stage')=='running' and e.get('current_stage')==stage for e in root_events)<=3
        for file in (d/'reviews').glob('*.json'):
            if file.name.endswith('.unavailable.json'):continue
            review_keys.add(review_check(read(file)))
        if (d/'row-recovery').exists():
            from lfminquiry.row_acceptance_v1 import verify_record,supplemental_used
            derived={}
            for file in (d/'row-recovery').glob('*.json'):
                record=read(file);verify_record(record);review_keys.add(record['source_bundle_key'])
                who='Sol' if record['requested_model']=='gpt-6.1-sol' else 'Terra'
                phase=file.name.split('-'+who+'-',1)[0];target=derived.setdefault((phase,who),{})
                for item in record['accepted_rows']:
                    annotation=item['annotation'];assert annotation['id'] not in target
                    target[annotation['id']]={**annotation,'review_input_sha256':item['source_bundle_key'],
                        'source_attempt':item['source_attempt'],'acceptance_protocol':'lfm-row-acceptance.v1'}
            for (phase,who),ratings in derived.items():
                path=d/'analyses'/(phase+'-'+who+'.json')
                if path.exists():assert read(path)['ratings']==ratings
                elif finished:raise AssertionError('A finished review phase lacks its reconciled ratings')
            for folder in ('codex','codex-confirm'):assert supplemental_used(PROGRAM/folder)<=32
        stages.append({'stage':stage,'finished':finished,'complete_by_phase':counts,'ineligible_history_assignments':ineligible})
    assert all(v<=plan['limits']['jobs_per_checkpoint'] for v in totals.values())
    requests={}
    for folder,cap in [('codex','Terra_requests'),('codex-confirm','Sol_requests')]:
        files=list((PROGRAM/folder).glob('*.attempt-*.request.json'));requests[folder]=len(files);assert len(files)<=plan['limits'][cap]
        for f in files:assert f.name.rsplit('.attempt-',1)[1].split('.')[0] in ('1','2')
    first=read(PROGRAM/'stages/01-assessment-calibration/dataset.json')
    second=read(PROGRAM/'stages/01-assessment-calibration-r2/dataset.json')
    previous={(r['prompt'],r['baseline'],r['steered']) for part in first.values() for r in part['targets']}
    assert not any((r['prompt'],r['baseline'],r['steered']) in previous for r in second['held_out']['targets'])
    return {'passed':True,'partial':partial,'checked_at_utc':datetime.now(timezone.utc).isoformat(),'checker_source_sha256':sha(Path(__file__)),
        'models_rehashed':weights,'runtime_critical_files_verified':True,'historical_records_unchanged':len(baseline['raw_local_record_hashes']),
        'assigned_configurations':totals,'requests':requests,'accepted_review_bundles_replayed':len(review_keys),'stages':stages,
        'refined_calibration_passed':read(PROGRAM/'stages/01-assessment-calibration-r2/outcomes.json')['held_out_calibration_passed'],
        'scope':'Read-only exact source/runtime/model/input identities, job-ID/text/token/anchor linkage, history eligibility/release clocks, raw accepted review execution/schema/evidence replay, public registration timing and ceilings. This does not establish semantic ground truth or replace actual deployment checks.'}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--partial',action='store_true');p.add_argument('--weights',action='store_true');p.add_argument('--output',type=Path);args=p.parse_args()
    result=audit(args.partial,args.weights)
    if args.output:write(args.output,result)
    print(json.dumps(result,indent=2))
