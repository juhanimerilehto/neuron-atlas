"""Finite, pointwise Codex review with first-valid-row retention and no quote repair."""
import copy,json,re,shutil,subprocess,threading
from pathlib import Path
from datetime import datetime,timezone
import jsonschema
from paperconfirm.common import OUT,ROOT,read,write,identity,digest
from lfminquiry import review_v2
from lfminquiry.format_recovery_v1 import options

MODELS={'Terra':'gpt-6.1-terra','Sol':'gpt-6.1-sol'}
STOP=threading.Event()
INSTRUCTION=review_v2.INSTRUCTION+'''
This prospective study uses schema paper-confirmation-ratings.v1 and adds Chinese to the language options. All pointwise v2 definitions are otherwise unchanged. Rate the newly supplied suffix only, using assistant_prefix_context as context, and keep language switches separate from task loss. Some rows can be identical to their baseline; judge absolute content without inventing an intervention effect. For citation-ID requests, citation_options is a dictionary of exact source substrings, not extra generated prose. Return evidence_quote_ref and semantic_repetition_refs, which will be expanded mechanically to their exact source strings; NONE is the empty optional quote. Other judgments are unchanged. Do not infer models, doses or experimental arms. Return all supplied IDs once. Do not use tools.'''

def schema(cited=False):
    s=copy.deepcopy(review_v2.schema());s['properties']['schema_version']['enum']=['paper-confirmation-ratings.v1']
    props=s['properties']['rows']['items']['properties'];props['language']['enum'].insert(3,'Chinese')
    s['properties']['template_groups']['maxItems']=0
    if cited:
        item=s['properties']['rows']['items'];renames={'evidence_quote':'evidence_quote_ref','semantic_repetition_evidence':'semantic_repetition_refs'}
        for a,b in renames.items():props[b]=props.pop(a)
        item['required']=[renames.get(k,k) for k in item['required']]
        props['evidence_quote_ref']['enum']=['NONE']+[f'Q{i}' for i in range(300)]
        props['semantic_repetition_refs']['items']['enum']=[f'Q{i}' for i in range(300)]
    return s

def validate_row(row,source):
    jsonschema.validate(row,schema()['properties']['rows']['items'])
    assert row['id']==source['id']
    assert row['evidence_quote'] in source['steered']
    if row['literal_loop']:assert row['coherence']<=1
    ev=row['semantic_repetition_evidence']
    if row['semantic_repetition']:
        assert len(ev)==2
        a,b=ev;text=source['steered'];ia=text.find(a);ib=text.find(b)
        assert ia>=0 and ib>=0
        assert text.find(b,ia+len(a))>=0 or text.find(a,ib+len(b))>=0
    else:assert not ev

def eligible_rows(raw):
    return [{'id':r['id'],'prompt':r['config']['prompt'],'baseline':r['result']['batch_baseline']['text'],
        'steered':r['result']['text'],'termination':r['result']['termination'],
        'assistant_prefix_context':r['result'].get('assistant_prefix_context','')} for r in raw if r['result'].get('eligible',True)]

def accept(folder,stem):
    req=read(folder/(stem+'.request.json'));sources={r['id']:r for r in req['source']}
    assert read(folder/(stem+'.execution.json'))['returncode']==0
    events=[json.loads(x) for x in (folder/(stem+'.events.jsonl')).read_text(encoding='utf-8').splitlines() if x.startswith('{')]
    assert any(e.get('type')=='turn.completed' for e in events)
    assert not any(e.get('item',{}).get('type') in ['command_execution','mcp_tool_call','web_search','file_change'] for e in events)
    raw=read(folder/(stem+'.response.json'));assert raw['schema_version']=='paper-confirmation-ratings.v1'
    assert isinstance(raw['rows'],list)
    aliases=req['mapping'];accepted={};rejected=[]
    counts={r.get('id'):sum(x.get('id')==r.get('id') for x in raw['rows']) for r in raw['rows'] if isinstance(r,dict)}
    for original in raw['rows']:
        try:
            row=copy.deepcopy(original);alias=row['id'];assert counts[alias]==1 and alias in aliases
            row['id']=aliases[alias];source=sources[row['id']]
            if req['cited']:
                citations=req['citations'][alias]
                row['evidence_quote']=citations[row.pop('evidence_quote_ref')]
                row['semantic_repetition_evidence']=[citations[k] for k in row.pop('semantic_repetition_refs')]
            validate_row(row,source)
            accepted[row['id']]={'rating':row,'request_stem':stem,'response_sha256':digest(folder/(stem+'.response.json'))}
        except Exception as exc:rejected.append({'raw_id':original.get('id') if isinstance(original,dict) else None,'error':str(exc)[:500]})
    write(folder/(stem+'.acceptance.json'),{'accepted_ids':list(accepted),'rejected':rejected,'missing':[i for i in sources if i not in accepted]})
    return accepted

def run(who,rows):
    folder=OUT/'reviews'/who;folder.mkdir(parents=True,exist_ok=True)
    target=folder/'accepted.json';accepted=read(target) if target.exists() else {}
    model=MODELS[who];cli=shutil.which('codex');assert cli
    version=subprocess.check_output([cli,'--version'],text=True,encoding='utf-8').strip()
    by_id={r['id']:r for r in rows};assert len(by_id)==len(rows)
    for round_index,size in enumerate((32,16,1),1):
        plan_path=folder/f'round-{round_index}.json'
        if plan_path.exists():groups=read(plan_path)
        else:
            remaining=sorted(set(by_id)-set(accepted),key=lambda x:identity({'who':who,'round':round_index,'id':x}))
            groups=[remaining[i:i+size] for i in range(0,len(remaining),size)];write(plan_path,groups)
        for gi,group in enumerate(groups):
            if STOP.is_set():raise RuntimeError('Other reviewer stopped on a provider availability failure')
            stem=f'round-{round_index}-batch-{gi:04}'
            request=folder/(stem+'.request.json')
            if request.exists():
                try:
                    valid=accept(folder,stem)
                    for k,v in valid.items():
                        if k in accepted:assert accepted[k]==v
                        else:accepted[k]=v
                    write(target,accepted)
                except Exception:pass
                continue
            selected=[by_id[i] for i in group if i not in accepted]
            if not selected:continue
            assert len(list(folder.glob('*.request.json')))<200,'New reviewer ceiling reached'
            mapping={f'E{i}':r['id'] for i,r in enumerate(selected)}
            wire=[{**r,'id':f'E{i}'} for i,r in enumerate(selected)]
            cited=round_index==3;citations={}
            if cited:
                for row in wire:
                    opts=[q for q in options(row['steered']) if len(q)<=140][:300];citations[row['id']]={'NONE':'',**{f'Q{i}':q for i,q in enumerate(opts)}}
                    row['citation_options']=citations[row['id']]
            schema_path=folder/(stem+'.schema.json');write(schema_path,schema(cited))
            workspace=folder/'evidence-only';workspace.mkdir(exist_ok=True)
            command=[cli,'exec','--model',model,'-c','model_reasoning_effort="medium"','--ignore-user-config','--ephemeral',
                '--sandbox','read-only','--skip-git-repo-check','--cd',str(workspace),'--json','--output-schema',str(schema_path),
                '--output-last-message',str(folder/(stem+'.response.json')),'-']
            payload=INSTRUCTION+'\nEVIDENCE:\n'+json.dumps({'rows':wire},ensure_ascii=False)
            write(request,{'source':selected,'mapping':mapping,'wire':wire,'citations':citations,'cited':cited,'command':command,
                'requested_model':model,'reasoning_effort':'medium','resolved_checkpoint':None,'cli_version':version,
                'payload_sha256':__import__('hashlib').sha256(payload.encode()).hexdigest(),'started_utc':datetime.now(timezone.utc).isoformat()})
            try:
                p=subprocess.run(command,input=payload,text=True,encoding='utf-8',capture_output=True,timeout=720,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                (folder/(stem+'.events.jsonl')).write_text(p.stdout,encoding='utf-8');(folder/(stem+'.stderr.log')).write_text(p.stderr,encoding='utf-8')
                write(folder/(stem+'.execution.json'),{'returncode':p.returncode})
                if re.search(r'usage.limit|quota.exceed|insufficient.quota|not.authenticated|invalid.api.key',p.stderr+'\n'+p.stdout,re.I):
                    STOP.set();raise RuntimeError('Provider availability failure; request retained; stop launches')
                valid=accept(folder,stem)
                assert not set(valid)&set(accepted),'Accepted response resubmitted'
                accepted.update(valid);write(target,accepted)
            except Exception as exc:
                write(folder/(stem+'.error.json'),{'error':str(exc),'type':type(exc).__name__})
                if 'Provider availability' in str(exc):raise
            status={'reviewer':who,'accepted':len(accepted),'assigned':len(rows),'missing':len(rows)-len(accepted),
                'requests':len(list(folder.glob('*.request.json'))),'round':round_index,'timestamp_utc':datetime.now(timezone.utc).isoformat()}
            write(folder/'status.json',status)
            with (folder/'events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(status)+'\n')
            print(json.dumps(status),flush=True)
    write(folder/'coverage.json',{'assigned':len(rows),'accepted':len(accepted),'missing':sorted(set(by_id)-set(accepted)),
        'request_attempts':len(list(folder.glob('*.request.json'))),'ceiling':200})
    return accepted
