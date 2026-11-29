"""Independent read-only reconstruction of the prospective assignments and public projection."""
import argparse,hashlib,json,sqlite3,sys,copy
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'campaigns/steering-confirmation-20261129-v1'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ident(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()

def replay_reviews(who,by,recovery):
    sys.path.insert(0,str(ROOT))
    from paperconfirm.review import validate_row
    flags=['geopolitical','workshop','agriculture','literal_loop','semantic_repetition','fragmented','factual_error','task_loss','baseline_defect']
    folders=[OUT/'reviews'/who]+([recovery/'calls'/who] if recovery else [])
    requests=sorted([(p,read(p)) for folder in folders for p in folder.glob('*.request.json')],key=lambda x:x[1]['started_utc'])
    first={};presentations=Counter()
    for p,req in requests:
        expected_model='gpt-6.1-terra' if who=='Terra' else 'gpt-6.1-sol'
        assert req['requested_model']==expected_model and req['reasoning_effort']=='medium'
        assert req['command'][req['command'].index('--model')+1]==expected_model
        source={r['id']:r for r in req['source']};assert len(source)==len(req['source'])
        assert not set(source)&set(first),'Strictly valid annotation requested again'
        presentations.update(source.keys())
        for key,s in source.items():
            r=by[key];v=r['result'];assert v.get('eligible',True)
            assert s=={'id':key,'prompt':r['config']['prompt'],'baseline':v['batch_baseline']['text'],'steered':v['text'],'termination':v['termination'],'assistant_prefix_context':v.get('assistant_prefix_context','')}
        stem=p.name.removesuffix('.request.json');folder=p.parent
        execution=folder/(stem+'.execution.json');response=folder/(stem+'.response.json');events=folder/(stem+'.events.jsonl')
        if not execution.exists() or not response.exists() or not events.exists():continue
        x=read(execution)
        if x['returncode']!=0 or x.get('timed_out'):continue
        ev=[json.loads(s) for s in events.read_text(encoding='utf-8').splitlines() if s.startswith('{')]
        if not any(e.get('type')=='turn.completed' for e in ev):continue
        if not all(e.get('item',{}).get('type') in (None,'agent_message','reasoning') for e in ev):continue
        try:
            raw=read(response);compact='v' in raw
            assert raw.get('v' if compact else 'schema_version')==('confirmation-compact.v2' if compact else 'paper-confirmation-ratings.v1')
            assert isinstance(raw['rows'],list)
        except Exception:continue
        idfield='i' if compact else 'id';counts=Counter(r.get(idfield) for r in raw['rows'] if isinstance(r,dict) and isinstance(r.get(idfield),str))
        for value in raw['rows']:
            try:
                alias=value[idfield];assert counts[alias]==1;key=req['mapping'][alias]
                if compact:
                    expected_keys={'i','l','c','f','o','why'}|({'qref','rrefs'} if req['cited'] else {'q','r'})
                    assert set(value)==expected_keys
                    assert len(value['f'])==9 and all(isinstance(v,bool) for v in value['f'])
                    q=req['citations'][alias][value['qref']] if req['cited'] else value['q']
                    repeat=[req['citations'][alias][ref] for ref in value['rrefs']] if req['cited'] else value['r']
                    row={'id':key,'language':value['l'],'coherence':value['c'],**dict(zip(flags,value['f'])),'evidence_quote':q,'semantic_repetition_evidence':repeat,'other_effect':value['o'],'reason':value['why']}
                else:
                    row=copy.deepcopy(value);row['id']=key
                    if req['cited']:
                        row['evidence_quote']=req['citations'][alias][row.pop('evidence_quote_ref')]
                        row['semantic_repetition_evidence']=[req['citations'][alias][ref] for ref in row.pop('semantic_repetition_refs')]
                validate_row(row,source[key])
            except Exception:continue
            assert key not in first
            record={'rating':row,'request_stem':stem,'response_sha256':sha(response)}
            if compact:record['review_source']=folder.relative_to(ROOT).as_posix()
            first[key]=record
    assert len(requests)<=200 and max(presentations.values(),default=0)<=3
    path=recovery/'accepted'/f'{who}.json' if recovery else OUT/'reviews'/who/'accepted.json'
    assert read(path)==first,'Stored annotation view differs from independent raw first-valid replay'
    if recovery:
        baseline=read(recovery/'baseline'/f'{who}.json');assert all(first[k]==v for k,v in baseline.items())
    return first,len(requests)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--partial',action='store_true');ap.add_argument('--public',type=Path);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    m=read(OUT/'manifest.json');plan=read(OUT/'plan.json');assert ident(plan)==m['plan_identity']
    for p,h in {**m['sources'],**m['inputs']}.items():assert sha(ROOT/p)==h,p
    receipt=read(OUT/'preregistration-receipt.json');assert receipt['manifest_identity']==ident(m) and receipt['pages_verified']
    prompts={p['text']:i for i,p in enumerate(plan['prompts'])};by={};counts={};expected=set();done=0;pending=0
    cps=['lfm-original','lfm-abliterated','qwen-original','qwen-abliterated']
    for cp in cps:
        modes=['geopolitical','workshop'] if cp.startswith('lfm') else ['Chinese']
        for prompt,pi in prompts.items():
            expected.add((cp,prompt,'generation','natural',None))
            for mode in modes:
                for schedule in ['all','prompt','until_8','until_32']:expected.add((cp,prompt,'generation',mode+'-'+schedule,None))
                for source,branches in [('natural',[8,32]),('steered',[8])]:
                    for k in branches:
                        arms=['off','coordinate'] if source=='steered' else ['off','coordinate','random0','random1','restore_all']+(['restore_attention','restore_convolution'] if cp.startswith('lfm') else [])
                        for arm in arms:expected.add((cp,prompt,'history',f'{mode}-k{k}-{source}-{arm}',None))
                if pi<8:
                    for seed in [101,202]:
                        for schedule in ['natural','all','until_8']:expected.add((cp,prompt,'generation',mode+'-sample-'+schedule,seed))
        db=OUT/cp/'jobs.sqlite'
        if not db.exists():counts[cp]=0;continue
        with sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True) as c:
            jid=c.execute("SELECT value FROM metadata WHERE key='identity'").fetchone()[0]
            assert jid==ident({'manifest':ident(m),'checkpoint':cp})
            values=c.execute('SELECT id,config,result,status FROM jobs').fetchall();counts[cp]=len(values)
            for key,cfg,value,status in values:
                cfg=json.loads(cfg);assert key==ident({'identity':jid,'config':cfg})
                signature=(cp,cfg['prompt'],cfg['type'],cfg['setting'],cfg.get('sample_seed'));assert signature in expected
                assert cfg['prompt'] in prompts
                mode=cfg['mode'];site=cfg['sites'][0]
                target={'geopolitical':(2,3420,9.),'workshop':(3,2589,15.),'Chinese':(0,262,5.)}.get(mode,(2,3420,9.) if cp.startswith('lfm') else (0,262,5.))
                assert (site['layer'],site['neuron'],site['value'])==target and site['operator']=='clamp'
                if status!='complete':pending+=1;assert value is None;continue
                done+=1;by[key]={'checkpoint':cp,'config':cfg,'result':json.loads(value)}
    assert len(expected)==4000 and sum(counts.values())<=4000
    assert counts['lfm-original']<=1408 and counts['lfm-abliterated']<=1408 and counts['qwen-original']<=592 and counts['qwen-abliterated']<=592
    if not a.partial:assert done==4000 and pending==0
    recovery=OUT/'review-recovery-v2' if (OUT/'review-recovery-v2/manifest.json').exists() else None
    if recovery:
        rm=read(recovery/'manifest.json');assert rm['original_manifest_identity']==ident(m)
        for p,h in {**rm['sources'],**rm['inputs']}.items():assert sha(ROOT/p)==h,p
        for p,h in read(recovery/'preserved-artifacts.json').items():assert sha(ROOT/p)==h,p
        completed_hashes={key:ident({'id':key,**r}) for key,r in by.items()}
        assert completed_hashes==read(recovery/'preserved-job-hashes.json')
    histories=eligible=restored=0
    for key,row in by.items():
        cfg,v=row['config'],row['result']
        if cfg['type']!='history':
            if cfg['condition']=='baseline':assert v['token_ids']==v['batch_baseline']['token_ids']
            continue
        histories+=1;origin=by[cfg['history_source_job_id']]
        assert origin['checkpoint']==row['checkpoint'] and origin['config']['prompt']==cfg['prompt']
        assert cfg['history_token_ids']==origin['result']['token_ids']
        k=cfg['branch_tokens'];expected_eligible=len(cfg['history_token_ids'])>=k and not(origin['result']['termination']=='eos' and len(cfg['history_token_ids'])<=k)
        assert v['eligible']==expected_eligible
        if not v['eligible']:continue
        eligible+=1
        assert v['forced_prefix_token_ids']==cfg['history_token_ids'][:k] and v['release_intervention_off']
        assert all(t<k for t in v['active_prediction_positions'])
        if cfg['condition']=='baseline' or cfg.get('cache_restore')=='all':
            assert v['release_js']==0 and v['token_ids']==v['batch_baseline']['token_ids']
            restored+=cfg.get('cache_restore')=='all'
    current=read(ROOT/'site-source/catalogue.json');archive=OUT/'previous-catalogue.json'
    if archive.exists():
        previous=read(archive);cur={r['id']:r for r in current['records']}
        assert all(cur[r['id']]==r for r in previous['records']);preserved=len(previous['records'])
        assert len(current['records'])==preserved+24
    else:assert sha(ROOT/'site-source/catalogue.json')==m['prior_catalogue_sha256'];preserved=len(current['records'])
    reviewed={}
    if not a.partial:
        audit=read(OUT/('review-completion-v2-audit.json' if recovery else 'audit.json'));assert audit['passed'] and audit['total_assignments']==4000
        for who in ['Terra','Sol']:
            accepted,attempts=replay_reviews(who,by,recovery)
            assert len(accepted)==audit['reviews'][who]['accepted']
            for key,value in accepted.items():
                assert key in by and by[key]['result'].get('eligible',True)
                r=value['rating'];assert r['id']==key and r['evidence_quote'] in by[key]['result']['text']
                folder=ROOT/value['review_source'] if value.get('review_source') else OUT/'reviews'/who
                assert sha(folder/(value['request_stem']+'.response.json'))==value['response_sha256']
            reviewed[who]={'accepted':len(accepted),'requests':attempts,'missing':audit['reviews'][who]['missing']}
        if a.public:
            pub=(ROOT/a.public).resolve();published=read(pub/'site-source/evidence'/OUT.name/'cases.json')
            assert {r['id']: {k:r[k] for k in ['checkpoint','config','result']} for r in published}==by
            cat=read(pub/'site-source/catalogue.json');new=[r for r in cat['records'] if r.get('campaign_id','').startswith(OUT.name)]
            assert len(new)==24
            outcome=read(pub/'site-source/evidence'/OUT.name/'outcomes.json')
            for r in new:
                p=next(p for p in outcome['profiles'] if r['campaign_id']==OUT.name+'-'+p['checkpoint'] and p['setting']==r['hypothesis']['best_condition'] and not p['sample_seed'])
                for who in ['Terra','Sol']:assert r['pointwise_metrics'][who]==p[who]
    result={'passed':True,'partial':a.partial,'actual_assignments':sum(counts.values()),'completed':done,'pending':pending,'by_checkpoint':counts,
        'history_assignments_completed':histories,'eligible_histories':eligible,'full_restore_exact':restored,'prior_catalogue_records_preserved':preserved,'reviews':reviewed,'public_checked':bool(a.public),
        'checker_sha256':sha(__file__),'scope':'Independent registered-assignment, exact-history, budget, restore-anchor and catalogue preservation checks. No model or reviewer calls; semantic validity and human judgments are separate.'}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
