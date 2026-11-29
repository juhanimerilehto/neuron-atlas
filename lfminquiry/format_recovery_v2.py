"""Backend-compatible citation references, with reversible registered excerpt expansion."""
import argparse,copy,hashlib,json,os,re,shutil,subprocess
from datetime import datetime,timezone
import jsonschema
from lfminquiry.common_v1 import ROOT,PROGRAM,read,write,freeze,identity,sha
from lfminquiry.review_only_v1 import PASS,MODELS,LIMITS,verify_inputs,worker_lock
from lfminquiry import review_v2,format_recovery_v1 as previous

RECOVERY=PASS/'format-recovery-v2'
INSTRUCTION=review_v2.INSTRUCTION+'''
Mechanical citation-reference selection only: citation_options maps short IDs to exact substrings of the single original steered response. It is not an additional response and must not itself be counted as repetition. Apply the unchanged semantic rubric to the original steered response, baseline and prefix. Return evidence_quote_ref instead of a copied quotation; NONE means an empty optional quote. Return semantic_repetition_refs instead of copied repetition passages. A true repetition judgment still requires exactly two distinct nonoverlapping occurrences in the original response; the same reference can be selected twice only if its text occurs twice there. Reference expansion is mechanical and does not alter any semantic judgment. Do not normalize, invent or rewrite citations. Return this one row exactly once.'''


def citation_map(row):return {'NONE':'',**{'Q'+str(i):text for i,text in enumerate(previous.options(row['steered']))}}


def schema(row):
    result=copy.deepcopy(review_v2.schema());result['properties']['schema_version']['enum']=['lfm-citation-id-ratings.v1']
    rows=result['properties']['rows'];rows.update(minItems=1,maxItems=1)
    item=rows['items'];props=item['properties'];props['id']['enum']=['E0']
    props['evidence_quote_ref']=props.pop('evidence_quote');props['evidence_quote_ref']['enum']=list(citation_map(row))
    props['semantic_repetition_refs']=props.pop('semantic_repetition_evidence')
    refs=[key for key in citation_map(row) if key!='NONE']
    if refs:props['semantic_repetition_refs']['items']['enum']=refs
    else:props['semantic_repetition']['enum']=[False];props['semantic_repetition_refs']['maxItems']=0
    rename={'evidence_quote':'evidence_quote_ref','semantic_repetition_evidence':'semantic_repetition_refs'}
    item['required']=[rename.get(key,key) for key in item['required']]
    result['properties']['template_groups']['maxItems']=0
    return result


def expand_citations(raw,row):
    result=copy.deepcopy(raw);assert result['schema_version']=='lfm-citation-id-ratings.v1'
    result['schema_version']='lfm-inquiry-ratings.v2';mapping=citation_map(row)
    for value in result['rows']:
        value['evidence_quote']=mapping[value.pop('evidence_quote_ref')]
        value['semantic_repetition_evidence']=[mapping[key] for key in value.pop('semantic_repetition_refs')]
    return result


def folder(who):return RECOVERY/('codex' if who=='Terra' else 'codex-confirm')
def prior_keys(slot):
    return [previous.specification(slot,a)[-1] for a in (1,2) if (previous.who_folder(slot['reviewer'])/(previous.specification(slot,a)[-1]+'.request.json')).exists()]
def prior_used(who):return len(list(previous.who_folder(who).glob('*.request.json')))
def used(who):return previous.original_used(who)+prior_used(who)+len(list(folder(who).glob('*.request.json')))


def emit(stage,**extra):
    value={'recovery':RECOVERY.name,'stage':stage,'timestamp_utc':datetime.now(timezone.utc).isoformat(),**extra}
    write(RECOVERY/'status.json',value)
    with (RECOVERY/'events.jsonl').open('a',encoding='utf-8') as stream:stream.write(json.dumps(value)+'\n')
    print(json.dumps(value),flush=True)


def freeze_plan():
    if (RECOVERY/'manifest.json').exists():verify();return
    previous.verify();assert not list((previous.RECOVERY/'accepted').glob('*.json'))
    slots=read(previous.RECOVERY/'dataset.json');write(RECOVERY/'dataset.json',slots)
    write(RECOVERY/'citation-options.json',[{'reviewer':s['reviewer'],'case':s['row']['id'],'options':citation_map(s['row'])} for s in slots])
    preserved={f.relative_to(ROOT).as_posix():sha(f) for f in previous.RECOVERY.rglob('*') if f.is_file()}
    for who in MODELS:
        for f in previous.who_folder(who).glob('*.execution.json'):assert read(f)['returncode']!=0,'Preserve any successful prior recovery separately'
    write(RECOVERY/'preserved-format-v1-hashes.json',preserved)
    write(RECOVERY/'runtime.json',read(previous.RECOVERY/'runtime.json'))
    sources=['lfminquiry/format_recovery_v2.py','scripts/launch_lfm_citation_refs.py','lfminquiry/format_recovery_v1.py',
             'lfminquiry/review_only_v1.py','lfminquiry/review_v1.py','lfminquiry/review_v2.py','lfminquiry/common_v1.py']
    value={'recovery':RECOVERY.name,'registered_utc':datetime.now(timezone.utc).isoformat(),
        'correction':'The first literal-enum request returned HTTP400: enum literals with quotes/newlines are unsupported by this backend. Select short citation IDs and resolve them through the exact source-bound catalogue; never repair a raw quotation or semantic label.',
        'parent_format_manifest_sha256':sha(previous.RECOVERY/'manifest.json'),'original_review_manifest_sha256':sha(PASS/'manifest.json'),
        'original_execution_audit_sha256':sha(PASS/'execution-audit.json'),'dataset_sha256':sha(RECOVERY/'dataset.json'),
        'citation_options_sha256':sha(RECOVERY/'citation-options.json'),'preserved_format_v1_index_sha256':sha(RECOVERY/'preserved-format-v1-hashes.json'),
        'runtime_sha256':sha(RECOVERY/'runtime.json'),'sources':{f:sha(ROOT/f) for f in sources},
        'instruction_sha256':hashlib.sha256(INSTRUCTION.encode()).hexdigest(),
        'schemas':{s['partition']+'__'+s['row']['id']:identity(schema(s['row'])) for s in slots},
        'residual_slots':len(slots),'overall_request_limits':LIMITS,'original_requests':read(PASS/'audit.json')['new_requests'],
        'failed_literal_requests':{w:prior_used(w) for w in MODELS},
        'remaining_attempts':{s['reviewer']+'__'+s['row']['id']:2-len(prior_keys(s)) for s in slots},
        'policy':'Same models, medium reasoning, source texts, v2 semantic rules, zero target-model generation. Same 180/170 total ceilings. At most TWO additional attempts per residual slot across BOTH formatting versions; failed HTTP400 attempts count. Single requests, fail-fast transport. Raw citation IDs are retained; exact declared ID expansion precedes the original v2 validator. No accepted label is resubmitted.',
        'generation_jobs':0}
    assert all(n>=1 for n in value['remaining_attempts'].values())
    freeze(RECOVERY/'manifest.json',value);emit('registered',slots=len(slots),failed_literal_requests=value['failed_literal_requests'])


def verify():
    previous.verify();m=read(RECOVERY/'manifest.json')
    assert sha(previous.RECOVERY/'manifest.json')==m['parent_format_manifest_sha256']
    assert sha(PASS/'manifest.json')==m['original_review_manifest_sha256'] and sha(PASS/'execution-audit.json')==m['original_execution_audit_sha256']
    for name,key in [('dataset.json','dataset_sha256'),('citation-options.json','citation_options_sha256'),('runtime.json','runtime_sha256'),('preserved-format-v1-hashes.json','preserved_format_v1_index_sha256')]:assert sha(RECOVERY/name)==m[key]
    for f,h in m['sources'].items():assert sha(ROOT/f)==h,'Frozen citation-reference source changed: '+f
    for f,h in read(RECOVERY/'preserved-format-v1-hashes.json').items():assert sha(ROOT/f)==h
    assert hashlib.sha256(INSTRUCTION.encode()).hexdigest()==m['instruction_sha256']
    for s in read(RECOVERY/'dataset.json'):assert identity(schema(s['row']))==m['schemas'][s['partition']+'__'+s['row']['id']]
    return m


def specification(slot,attempt):
    bundle={'namespace':RECOVERY.name+'__'+slot['partition']+'__'+slot['row']['id']+'__attempt'+str(attempt),'rows':[slot['row']]}
    wire,mapping=review_v2.transport.compact(bundle);wire['citation_options']=citation_map(slot['row']);output_schema=schema(slot['row'])
    key=identity({'bundle':bundle,'wire':wire,'instruction':INSTRUCTION,'schema':output_schema,'model':MODELS[slot['reviewer']],'effort':'medium'})
    return bundle,wire,mapping,output_schema,key


def replay(slot,attempt):
    who=slot['reviewer'];bundle,wire,mapping,output_schema,key=specification(slot,attempt);out=folder(who)
    req=read(out/(key+'.request.json'));prompt=INSTRUCTION+'\nEVIDENCE:\n'+json.dumps(wire,ensure_ascii=False)
    for name,value in [('bundle',bundle),('wire',wire),('schema',output_schema),('reference-map',mapping)]:assert read(out/(key+'.'+name+'.json'))==value
    assert req['prompt_sha256']==hashlib.sha256(prompt.encode()).hexdigest() and req['recovery_manifest_sha256']==sha(RECOVERY/'manifest.json')
    assert req['requested_model']==MODELS[who] and req['reasoning_effort']=='medium' and req['cli_version']==read(RECOVERY/'runtime.json')['cli_version']
    command=req['command'];assert command[command.index('--model')+1]==MODELS[who] and command[command.index('--sandbox')+1]=='read-only'
    assert '--ignore-user-config' in command and '--ephemeral' in command
    assert read(out/(key+'.execution.json'))['returncode']==0
    events=[json.loads(line) for line in (out/(key+'.events.jsonl')).read_text(encoding='utf-8').splitlines() if line.startswith('{')]
    assert any(e.get('type')=='turn.completed' for e in events)
    assert {e['item']['type'] for e in events if isinstance(e.get('item'),dict)}<={'agent_message','reasoning'}
    raw=read(out/(key+'.response.json'));jsonschema.validate(raw,output_schema)
    cited=expand_citations(raw,slot['row']);review_v2.validate(cited,wire)
    expanded=review_v2.transport.expand(cited,mapping);review_v2.validate(expanded,bundle)
    return {'annotation':expanded['rows'][0],'review_input_sha256':key,'source_attempt':attempt,'requested_model':MODELS[who],
        'raw_response_sha256':sha(out/(key+'.response.json')),'citation_map_sha256':identity(citation_map(slot['row'])),
        'raw_annotation_schema':'lfm-citation-id-ratings.v1','acceptance_protocol':'lfm-citation-reference-selection.v1',
        'review_pass':PASS.name,'format_recovery':RECOVERY.name}


def execute(slot,attempt):
    who=slot['reviewer'];bundle,wire,mapping,output_schema,key=specification(slot,attempt);out=folder(who);out.mkdir(parents=True,exist_ok=True)
    request=out/(key+'.request.json')
    if request.exists():
        try:return replay(slot,attempt)
        except Exception:return None
    own=sum(1 for a in (1,2) if (out/(specification(slot,a)[-1]+'.request.json')).exists())
    assert len(prior_keys(slot))+own<2 and used(who)<LIMITS[who]
    assert shutil.disk_usage(ROOT).free/1024**3>=2
    for suffix,value in [('bundle',bundle),('wire',wire),('reference-map',mapping),('schema',output_schema)]:freeze(out/(key+'.'+suffix+'.json'),value)
    workspace=out/'evidence-only'/key;workspace.mkdir(parents=True,exist_ok=True)
    command=[shutil.which('codex'),'exec','--model',MODELS[who],'-c','model_reasoning_effort="medium"','--ignore-user-config','--ephemeral','--sandbox','read-only','--skip-git-repo-check','--cd',str(workspace),'--json','--output-schema',str(out/(key+'.schema.json')),'--output-last-message',str(out/(key+'.response.json')),'-']
    prompt=INSTRUCTION+'\nEVIDENCE:\n'+json.dumps(wire,ensure_ascii=False)
    write(request,{'command':command,'requested_model':MODELS[who],'reasoning_effort':'medium','cli_version':read(RECOVERY/'runtime.json')['cli_version'],
        'prompt_sha256':hashlib.sha256(prompt.encode()).hexdigest(),'recovery_manifest_sha256':sha(RECOVERY/'manifest.json'),'started_utc':datetime.now(timezone.utc).isoformat()})
    code=None;stdout='';stderr=''
    try:
        p=subprocess.run(command,input=prompt,text=True,encoding='utf-8',capture_output=True,timeout=720,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));code,stdout,stderr=p.returncode,p.stdout,p.stderr
    except subprocess.TimeoutExpired as error:
        stdout=error.stdout or '';stderr=error.stderr or ''
        if isinstance(stdout,bytes):stdout=stdout.decode('utf-8',errors='replace')
        if isinstance(stderr,bytes):stderr=stderr.decode('utf-8',errors='replace')
    except Exception as error:stderr=type(error).__name__+': '+str(error)
    (out/(key+'.events.jsonl')).write_text(stdout,encoding='utf-8');(out/(key+'.stderr.log')).write_text(stderr,encoding='utf-8')
    write(out/(key+'.execution.json'),{'returncode':code,'finished_utc':datetime.now(timezone.utc).isoformat()})
    if code!=0:emit('needs_attention_transport_error',reviewer=who,key=key);raise RuntimeError('Transport failed; reference recovery stopped')
    try:return replay(slot,attempt)
    except Exception as error:write(out/(key+'.rejected.json'),{'error_type':type(error).__name__,'error_sha256':identity(str(error))});return None


def audit_and_combine():
    m=verify();slots=read(RECOVERY/'dataset.json');accepted={}
    for slot in slots:
        value=None
        for attempt in (1,2):
            key=specification(slot,attempt)[-1]
            if not (folder(slot['reviewer'])/(key+'.request.json')).exists():continue
            assert value is None
            try:value=replay(slot,attempt)
            except Exception:continue
        assert value is not None,'Residual reference assessment is missing'
        accepted[slot['reviewer'],slot['row']['id']]=value
    for p in read(PASS/'manifest.json')['partitions']:
        before=read(PASS/'analyses'/p['stage']/(p['phase']+'-'+p['reviewer']+'.json'))
        additions={case:{**v['annotation'],**{k:x for k,x in v.items() if k!='annotation'}} for (who,case),v in accepted.items() if who==p['reviewer'] and case in p['missing_ids']}
        assert not set(before['ratings'])&set(additions)
        result={**before,'ratings':{**before['ratings'],**additions},'gaps':[],'new_annotations':before['new_annotations']+len(additions),'format_recovery_manifest_sha256':sha(RECOVERY/'manifest.json')}
        assert len(result['ratings'])==p['assigned'];write(PASS/'completed-analyses'/p['stage']/(p['phase']+'-'+p['reviewer']+'.json'),result)
    counts={who:used(who) for who in MODELS};assert all(counts[w]<=LIMITS[w] for w in MODELS)
    result={'passed':True,'assessment_complete':True,'checked_utc':datetime.now(timezone.utc).isoformat(),'new_requests':counts,
        'new_accepted':read(PASS/'audit.json')['new_accepted']+len(accepted),'missing':0,'format_recovery_annotations':len(accepted),
        'format_recovery':RECOVERY.name,'recovery_manifest_sha256':sha(RECOVERY/'manifest.json'),'failed_literal_requests':{w:prior_used(w) for w in MODELS},
        'generation_jobs':0,'partitions':[{**{k:p[k] for k in ('id','stage','phase','reviewer','assigned','retained')},'new':p['missing'],'reviewed':p['assigned'],'missing':0} for p in read(PASS/'manifest.json')['partitions']],
        'scope':'Original review plus source-bound citation-reference correction; original rubric and exact source excerpts, same 180/170 ceilings, no label repair or target-model generations.'}
    assert result['new_accepted']==2322
    write(RECOVERY/'audit.json',result);write(PASS/'completion-audit.json',result)
    write(PASS/'coverage-completed.json',{'partitions':result['partitions'],'new_accepted':2322,'missing':0,'requests':counts})
    emit('assessments_complete',accepted=2322,combined_requests=counts)


def run():
    verify();receipt=read(RECOVERY/'preregistration-receipt.json');assert receipt['pages_verified'] and receipt['manifest_sha256']==sha(RECOVERY/'manifest.json')
    assert subprocess.check_output([shutil.which('codex'),'--version'],text=True,encoding='utf-8').strip()==read(RECOVERY/'runtime.json')['cli_version']
    with worker_lock():
        for slot in read(RECOVERY/'dataset.json'):
            target=RECOVERY/'accepted'/(slot['reviewer']+'-'+slot['row']['id']+'.json')
            if target.exists():continue
            for attempt in range(1+len(prior_keys(slot)),3):
                value=execute(slot,attempt)
                if value:write(target,value);break
            emit('reviewing',case=slot['row']['id'],reviewer=slot['reviewer'],combined_requests={w:used(w) for w in MODELS})
        audit_and_combine()


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['freeze','run','audit']);a=p.parse_args();{'freeze':freeze_plan,'run':run,'audit':audit_and_combine}[a.action]()
