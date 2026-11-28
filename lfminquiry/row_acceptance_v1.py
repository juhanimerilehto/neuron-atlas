"""Versioned validity recovery; raw labels and rubricv2 stay unchanged, partial rows are explicit."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import copy,json,jsonschema
from lfminquiry.common_v1 import PROGRAM,read,write,identity,sha,event
from lfminquiry import review_v2

SUPPLEMENTAL_REQUEST_LIMIT=32


def key_for(bundle,model):
    return identity({'bundle':bundle,'instruction':review_v2.INSTRUCTION,'schema':review_v2.schema(),'model':model,'effort':'medium'})


def execution(folder,key,attempt):
    stem=folder/(key+'.attempt-'+str(attempt))
    request=read(Path(str(stem)+'.request.json'));bundle=read(folder/(key+'.bundle.json'));wire=read(folder/(key+'.wire.json'))
    assert key==key_for(bundle,request['requested_model'])
    import hashlib
    prompt=review_v2.INSTRUCTION+'\nEVIDENCE:\n'+json.dumps(wire,ensure_ascii=False)
    assert request['prompt_sha256']==hashlib.sha256(prompt.encode()).hexdigest()
    assert read(Path(str(stem)+'.execution.json'))['returncode']==0
    events=[json.loads(line) for line in Path(str(stem)+'.events.jsonl').read_text(encoding='utf-8').splitlines() if line.startswith('{')]
    assert any(e.get('type')=='turn.completed' for e in events)
    assert not any(e.get('item',{}).get('type') in ('command_execution','mcp_tool_call','web_search','file_change') for e in events)
    raw=read(Path(str(stem)+'.response.json'))
    # Validate the root envelope independently; individual rows are validated without editing them.
    envelope={**raw,'rows':[],'template_groups':[]};jsonschema.validate(envelope,review_v2.schema())
    return raw,Path(str(stem)+'.response.json')


def valid_rows(raw,wire,mapping):
    sources={r['id']:r for r in wire['rows']};duplicates=Counter(r.get('id') for r in raw['rows'])
    accepted={};rejected=[]
    for row in raw['rows']:
        alias=row.get('id')
        try:
            assert alias in sources and duplicates[alias]==1
            review_v2.validate({'schema_version':'lfm-inquiry-ratings.v2','rows':[row],'template_groups':[]},{'rows':[sources[alias]]})
            expanded={**row,'id':mapping[alias]}
            accepted[expanded['id']]={'annotation':expanded,'alias':alias,'raw_row_sha256':identity(row)}
        except Exception as error:
            rejected.append({'alias':alias,'error_type':type(error).__name__,'error_sha256':identity(str(error))})
    return accepted,rejected


def obtain(agent,bundle):
    key=key_for(bundle,agent.model);whole=None;failure=None
    try:whole=agent.review(bundle)
    except RuntimeError as error:
        if str(error)!='Two review attempts failed validation; original evidence retained':raise
        failure=str(error)
    except AssertionError as error:
        if 'ceiling' not in str(error).lower():raise
        failure='Global or supplementary request ceiling reached; no extra request issued'
    wire,mapping=review_v2.transport.compact(bundle)
    accepted={};invalid=[]
    attempts=[whole['winning_attempt']] if whole else [1,2]
    for attempt in attempts:
        try:raw,response=execution(agent.directory,key,attempt)
        except Exception as error:
            invalid.append({'attempt':attempt,'execution_unavailable':True,'error_type':type(error).__name__});continue
        rows,rejected=valid_rows(raw,wire,mapping)
        invalid += [{'attempt':attempt,**r} for r in rejected]
        for case,row in rows.items():
            if case in accepted:continue
            accepted[case]={**row,'source_bundle_key':key,'source_attempt':attempt,'raw_response_sha256':sha(response),
                'source_requested_model':agent.model}
    if whole:
        assert {r['id']:r for r in whole['analysis']['rows']}=={k:v['annotation'] for k,v in accepted.items()}
    expected={r['id'] for r in bundle['rows']}
    return {'schema':'lfm-row-acceptance.v1','namespace':bundle['namespace'],'source_bundle_key':key,
        'requested_model':agent.model,'whole_bundle_accepted':whole is not None,'accepted_rows':list(accepted.values()),
        'missing_ids':sorted(expected-set(accepted)),'invalid_or_incomplete_attempt_rows':invalid,'original_failure':failure,
        'policy':'Keep a previously accepted whole bundle unchanged. For rejected bundles, choose the first individually valid row in attempt order. No label, quote or evidence ID is repaired; raw attempts remain intact. Template groups from rejected bundles are not accepted by this pointwise recovery.'}


def supplemental_used(folder):
    keys=[]
    for file in folder.glob('*.bundle.json'):
        if '_rowsupp_' in read(file).get('namespace',''):keys.append(file.name.removesuffix('.bundle.json'))
    return sum(len(list(folder.glob(key+'.attempt-*.request.json'))) for key in keys)


def assess(directory,phase,rows,independent=False):
    who='Sol' if independent else 'Terra';agent=review_v2.reviewer(independent)
    ordered=sorted(rows,key=lambda r:identity({'phase':phase,'who':who,'id':r['id']}))
    groups=[ordered[i:i+32] for i in range(0,len(ordered),32)]
    records=[];ratings={}
    def one(item):
        i,chunk=item;bundle={'namespace':directory.name+'_'+phase+'_'+who+'_'+str(i),'rows':chunk}
        record=obtain(agent,bundle);write(directory/'row-recovery'/(phase+'-'+who+'-'+str(i)+'.json'),record)
        return record
    def merge(record):
        records.append(record)
        for item in record['accepted_rows']:
            annotation=item['annotation'];assert annotation['id'] not in ratings
            ratings[annotation['id']]={**annotation,'review_input_sha256':item['source_bundle_key'],
                'source_attempt':item['source_attempt'],'acceptance_protocol':'lfm-row-acceptance.v1'}
    with ThreadPoolExecutor(max_workers=2) as pool:
        for record in pool.map(one,enumerate(groups)):
            merge(record);event(directory,'reviewing',phase=phase,reviewer=who,groups_finished=len(records),total=len(groups),rows_accepted=len(ratings),rows_assigned=len(rows),acceptance='row-validity-v1')
    missing=sorted([r for r in rows if r['id'] not in ratings],key=lambda r:r['id'])
    for i in range(0,len(missing),8):
        remaining=SUPPLEMENTAL_REQUEST_LIMIT-supplemental_used(agent.directory)
        current=len(list(agent.directory.glob('*.attempt-*.request.json')))
        supplement=review_v2.reviewer(independent);supplement.limit=min(supplement.limit,current+max(0,remaining))
        bundle={'namespace':directory.name+'_'+phase+'_'+who+'_rowsupp_'+str(i//8),'rows':missing[i:i+8]}
        record=obtain(supplement,bundle);write(directory/'row-recovery'/(phase+'-'+who+'-supp-'+str(i//8)+'.json'),record);merge(record)
    unresolved=sorted(r['id'] for r in rows if r['id'] not in ratings)
    write(directory/'analyses'/(phase+'-'+who+'.json'),{'ratings':ratings,
        'gaps':[{'ids':unresolved,'reason':'No strictly valid pointwise assessment within retained attempts and bounded supplementary pool'}] if unresolved else [],
        'template_groups':[],'acceptance_protocol':'lfm-row-acceptance.v1',
        'template_group_scope':'Original group labels remain in raw accepted/rejected bundles. Pointwise recovery does not promote cross-prompt template claims.'})
    event(directory,'review_phase_complete',phase=phase,reviewer=who,rows_accepted=len(ratings),rows_assigned=len(rows),missing=len(unresolved))
    return ratings


def verify_record(record):
    independent=record['requested_model']=='gpt-6.1-sol';folder=PROGRAM/('codex-confirm' if independent else 'codex')
    key=record['source_bundle_key'];bundle=read(folder/(key+'.bundle.json'))
    assert key==key_for(bundle,record['requested_model'])
    wire,mapping=review_v2.transport.compact(bundle)
    assert wire==read(folder/(key+'.wire.json')) and mapping==read(folder/(key+'.reference-map.json'))
    chosen={};by_attempt={}
    if record['whole_bundle_accepted']:
        whole=read(folder/(key+'.analysis.json'));attempts=[whole['winning_attempt']]
    else:attempts=[1,2]
    for attempt in attempts:
        try:raw,response=execution(folder,key,attempt)
        except Exception:continue
        valid,_=valid_rows(raw,wire,mapping)
        by_attempt[attempt]=(valid,sha(response))
        for case in valid:chosen.setdefault(case,attempt)
    assert set(chosen)=={r['annotation']['id'] for r in record['accepted_rows']}
    seen=set()
    for item in record['accepted_rows']:
        attempt=item['source_attempt'];assert attempt in (1,2)
        valid,response_hash=by_attempt[attempt]
        case=item['annotation']['id'];assert case not in seen;seen.add(case)
        assert attempt==chosen[case] and item['source_requested_model']==record['requested_model']
        assert item['source_bundle_key']==key and item['raw_response_sha256']==response_hash
        assert {k:item[k] for k in ('annotation','alias','raw_row_sha256')}==valid[case]
    assert set(record['missing_ids'])=={r['id'] for r in bundle['rows']}-seen
    return seen


def replay_reviews(directory):
    for file in (directory/'row-recovery').glob('*.json'):verify_record(read(file))
    for independent in (False,True):
        agent=review_v2.reviewer(independent)
        assert supplemental_used(agent.directory)<=SUPPLEMENTAL_REQUEST_LIMIT
