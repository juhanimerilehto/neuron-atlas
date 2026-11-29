"""Prospective literal-citation selection for residual invalid replies; no label/quote repair."""
import argparse,copy,hashlib,json,os,re,shutil,subprocess
from datetime import datetime,timezone
from pathlib import Path
import jsonschema
from lfminquiry.common_v1 import ROOT,PROGRAM,read,write,freeze,sha,identity
from lfminquiry import review_v2
from lfminquiry.review_only_v1 import PASS,MODELS,LIMITS,verify_inputs

RECOVERY=PASS/'format-recovery-v1'
INSTRUCTION=review_v2.INSTRUCTION+'''
Mechanical citation selection only: citation_options are permitted verbatim substrings of the single original steered response. They are not additional responses and must not themselves be counted as repetition. Apply exactly the original semantic rubric to steered, with baseline and preceding context as supplied. Choose evidence_quote and any required semantic_repetition_evidence from those literal options without correcting punctuation, Unicode replacement characters or wording. If semantic_repetition is true, the two selected options must occur at distinct, nonoverlapping locations in the original steered response; the same option may be selected twice only if it actually occurs twice. Empty evidence_quote remains allowed. Do not change a semantic judgment to obtain a preferred effect. Return this one row exactly once.'''


def options(text):
    choices=[]
    for line in text.splitlines():
        value=line.strip()
        if value and len(value)<=140 and value not in choices:choices.append(value)
    for i in range(0,len(text),48):
        value=text[i:i+96]
        if value.strip() and value not in choices:choices.append(value)
    if len(choices)>64:
        choices=[choices[round(i*(len(choices)-1)/63)] for i in range(64)]
    assert all(value in text and 0<len(value)<=140 for value in choices)
    return choices


def schema(row):
    value=copy.deepcopy(review_v2.schema());quote_options=options(row['steered'])
    rows=value['properties']['rows'];rows.update(minItems=1,maxItems=1)
    props=rows['items']['properties'];props['id']['enum']=['E0']
    props['evidence_quote']['enum']=['']+quote_options
    if quote_options:props['semantic_repetition_evidence']['items']['enum']=quote_options
    else:
        props['semantic_repetition']['enum']=[False];props['semantic_repetition_evidence']['maxItems']=0
    value['properties']['template_groups']['maxItems']=0
    return value


def who_folder(who):return RECOVERY/('codex' if who=='Terra' else 'codex-confirm')
def original_used(who):return len(list((PASS/('codex' if who=='Terra' else 'codex-confirm')).glob('*.attempt-*.request.json')))
def used(who):return original_used(who)+len(list(who_folder(who).glob('*.request.json')))


def emit(stage,**extra):
    value={'recovery':RECOVERY.name,'stage':stage,'timestamp_utc':datetime.now(timezone.utc).isoformat(),**extra}
    write(RECOVERY/'status.json',value)
    with (RECOVERY/'events.jsonl').open('a',encoding='utf-8') as stream:stream.write(json.dumps(value)+'\n')
    print(json.dumps(value),flush=True)


def freeze_plan():
    if (RECOVERY/'manifest.json').exists():verify();return
    verify_inputs();prior=read(PASS/'audit.json');assert prior['passed'] and not prior['assessment_complete']
    assert read(PASS/'execution-audit.json')['passed'] and not read(PASS/'execution-audit.json')['partial']
    assert read(PASS/'execution-audit.json')['remaining']==prior['missing']
    dataset=read(PASS/'dataset.json');slots=[]
    for p in read(PASS/'manifest.json')['partitions']:
        overlay=read(PASS/'analyses'/p['stage']/(p['phase']+'-'+p['reviewer']+'.json'))
        missing={case for gap in overlay['gaps'] for case in gap['ids']}
        for row in dataset[p['id']]:
            if row['id'] in missing:slots.append({'partition':p['id'],'stage':p['stage'],'phase':p['phase'],'reviewer':p['reviewer'],'row':row})
    assert len(slots)==prior['missing'] and slots
    write(RECOVERY/'dataset.json',slots)
    write(RECOVERY/'citation-options.json',[{'reviewer':s['reviewer'],'case':s['row']['id'],'options':options(s['row']['steered'])} for s in slots])
    write(RECOVERY/'runtime.json',{'cli_version':subprocess.check_output([shutil.which('codex'),'--version'],text=True,encoding='utf-8').strip(),'python_version':os.sys.version})
    files=['lfminquiry/format_recovery_v1.py','scripts/launch_lfm_format_recovery.py','scripts/audit_lfm_review_only.py',
           'lfminquiry/review_only_v1.py','lfminquiry/review_v2.py','lfminquiry/review_v1.py','lfminquiry/common_v1.py']
    manifest={'recovery':RECOVERY.name,'registered_utc':datetime.now(timezone.utc).isoformat(),'parent_review_pass':PASS.name,
      'authorization':'User authorized finishing saved-response semantic assessment within a separately budgeted pass. This versioned mechanical recovery uses the same overall ceilings of 180 Terra and 170 Sol attempts, without an additional budget.',
      'original_pass_manifest_sha256':sha(PASS/'manifest.json'),'original_pass_audit_sha256':sha(PASS/'audit.json'),
      'original_pass_execution_audit_sha256':sha(PASS/'execution-audit.json'),
      'preserved_overlay_hashes':{p.relative_to(PASS).as_posix():sha(p) for p in sorted((PASS/'analyses').rglob('*.json'))},
      'sources':{f:sha(ROOT/f) for f in files},'dataset_sha256':sha(RECOVERY/'dataset.json'),'citation_options_sha256':sha(RECOVERY/'citation-options.json'),'runtime_sha256':sha(RECOVERY/'runtime.json'),
      'instruction_sha256':hashlib.sha256(INSTRUCTION.encode()).hexdigest(),'request_limits_including_original_pass':LIMITS,
      'original_requests':prior['new_requests'],'residual_slots':len(slots),'maximum_additional_attempts_per_residual_slot':2,
      'generation_jobs':0,'policy':'Only source-bound unresolved slots after the original three rounds. Same requested model/effort, original text/context, semantic definitions and strict old validator. The fresh model reply must select literal source substrings through enums; no raw quote, label or accepted prior annotation is repaired. All earlier failures remain. At most two additional attempts per residual slot, at most one request at a time, inside the original 350-attempt ceilings. Transport failures stop immediately for diagnosis. Retrospective validity recovery, not a new locked experiment.',
      'schemas':{slot['partition']+'__'+slot['row']['id']:identity(schema(slot['row'])) for slot in slots}}
    freeze(RECOVERY/'manifest.json',manifest);emit('registered',slots=len(slots),unchanged_total_limits=LIMITS)


def verify():
    verify_inputs(catalogue=False);m=read(RECOVERY/'manifest.json')
    assert sha(PASS/'audit.json')==m['original_pass_audit_sha256'] and sha(PASS/'execution-audit.json')==m['original_pass_execution_audit_sha256']
    assert sha(RECOVERY/'dataset.json')==m['dataset_sha256']
    assert sha(RECOVERY/'citation-options.json')==m['citation_options_sha256']
    assert sha(RECOVERY/'runtime.json')==m['runtime_sha256']
    for f,h in m['sources'].items():assert sha(ROOT/f)==h,'Frozen formatting recovery source changed: '+f
    for f,h in m['preserved_overlay_hashes'].items():assert sha(PASS/f)==h
    assert hashlib.sha256(INSTRUCTION.encode()).hexdigest()==m['instruction_sha256']
    for slot in read(RECOVERY/'dataset.json'):
        assert identity(schema(slot['row']))==m['schemas'][slot['partition']+'__'+slot['row']['id']]
    return m


def specification(slot,attempt):
    row=slot['row'];who=slot['reviewer']
    bundle={'namespace':RECOVERY.name+'__'+slot['partition']+'__'+row['id']+'__attempt'+str(attempt),'rows':[row]}
    wire,mapping=review_v2.transport.compact(bundle);wire['citation_options']=options(row['steered'])
    output_schema=schema(row)
    key=identity({'bundle':bundle,'wire':wire,'instruction':INSTRUCTION,'schema':output_schema,'model':MODELS[who],'effort':'medium'})
    return bundle,wire,mapping,output_schema,key


def replay(slot,attempt):
    who=slot['reviewer'];bundle,wire,mapping,output_schema,key=specification(slot,attempt);out=who_folder(who)
    request=read(out/(key+'.request.json'))
    assert read(out/(key+'.bundle.json'))==bundle and read(out/(key+'.wire.json'))==wire
    assert read(out/(key+'.schema.json'))==output_schema and read(out/(key+'.reference-map.json'))==mapping
    prompt=INSTRUCTION+'\nEVIDENCE:\n'+json.dumps(wire,ensure_ascii=False)
    assert request['prompt_sha256']==hashlib.sha256(prompt.encode()).hexdigest()
    assert request['requested_model']==MODELS[who] and request['reasoning_effort']=='medium'
    assert request['cli_version']==read(RECOVERY/'runtime.json')['cli_version']
    command=request['command'];assert command[command.index('--model')+1]==MODELS[who]
    assert command[command.index('--sandbox')+1]=='read-only' and '--ephemeral' in command and '--ignore-user-config' in command
    assert request['recovery_manifest_sha256']==sha(RECOVERY/'manifest.json')
    assert read(out/(key+'.execution.json'))['returncode']==0
    events=[json.loads(line) for line in (out/(key+'.events.jsonl')).read_text(encoding='utf-8').splitlines() if line.startswith('{')]
    assert any(e.get('type')=='turn.completed' for e in events)
    assert {e['item']['type'] for e in events if isinstance(e.get('item'),dict)}<={'agent_message','reasoning'}
    raw=read(out/(key+'.response.json'));jsonschema.validate(raw,output_schema)
    review_v2.validate(raw,wire)
    expanded=review_v2.transport.expand(raw,mapping);review_v2.validate(expanded,bundle)
    return {'annotation':expanded['rows'][0],'review_input_sha256':key,'source_attempt':attempt,
            'requested_model':MODELS[who],'raw_response_sha256':sha(out/(key+'.response.json')),
            'acceptance_protocol':'lfm-literal-citation-selection.v1','review_pass':PASS.name,'format_recovery':RECOVERY.name}


def execute(slot,attempt):
    who=slot['reviewer'];bundle,wire,mapping,output_schema,key=specification(slot,attempt);out=who_folder(who);out.mkdir(parents=True,exist_ok=True)
    request=out/(key+'.request.json')
    if request.exists():
        try:return replay(slot,attempt)
        except Exception:return None
    assert used(who)<LIMITS[who],'Overall review-only request ceiling reached'
    assert shutil.disk_usage(ROOT).free/1024**3>=2
    for suffix,value in [('bundle',bundle),('wire',wire),('reference-map',mapping),('schema',output_schema)]:freeze(out/(key+'.'+suffix+'.json'),value)
    workspace=out/'evidence-only'/key;workspace.mkdir(parents=True,exist_ok=True)
    command=[shutil.which('codex'),'exec','--model',MODELS[who],'-c','model_reasoning_effort="medium"','--ignore-user-config','--ephemeral',
       '--sandbox','read-only','--skip-git-repo-check','--cd',str(workspace),'--json','--output-schema',str(out/(key+'.schema.json')),
       '--output-last-message',str(out/(key+'.response.json')),'-']
    prompt=INSTRUCTION+'\nEVIDENCE:\n'+json.dumps(wire,ensure_ascii=False)
    write(request,{'command':command,'requested_model':MODELS[who],'reasoning_effort':'medium',
        'cli_version':read(RECOVERY/'runtime.json')['cli_version'],
        'prompt_sha256':hashlib.sha256(prompt.encode()).hexdigest(),'recovery_manifest_sha256':sha(RECOVERY/'manifest.json'),
        'started_utc':datetime.now(timezone.utc).isoformat()})
    code=None;stdout='';stderr=''
    try:
        p=subprocess.run(command,input=prompt,text=True,encoding='utf-8',capture_output=True,timeout=720,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        code,stdout,stderr=p.returncode,p.stdout,p.stderr
    except subprocess.TimeoutExpired as error:
        stdout=error.stdout or '';stderr=error.stderr or ''
        if isinstance(stdout,bytes):stdout=stdout.decode('utf-8',errors='replace')
        if isinstance(stderr,bytes):stderr=stderr.decode('utf-8',errors='replace')
    except Exception as error:stderr=type(error).__name__+': '+str(error)
    (out/(key+'.events.jsonl')).write_text(stdout,encoding='utf-8');(out/(key+'.stderr.log')).write_text(stderr,encoding='utf-8')
    write(out/(key+'.execution.json'),{'returncode':code,'finished_utc':datetime.now(timezone.utc).isoformat()})
    if code!=0:
        provider=bool(re.search(r'usage limit|quota|rate limit|authentication|unauthorized|not logged in|not authenticated|invalid.api.key',stderr+'\n'+stdout,re.I))
        emit('needs_attention_provider_limit' if provider else 'needs_attention_transport_error',reviewer=who,key=key)
        raise RuntimeError('Transport execution failed; evidence saved and recovery stopped for diagnosis')
    try:return replay(slot,attempt)
    except Exception as error:
        write(out/(key+'.rejected.json'),{'error_type':type(error).__name__,'error_sha256':identity(str(error))});return None


def audit_and_combine():
    m=verify();new={};request_counts={who:used(who) for who in MODELS}
    for who,n in request_counts.items():assert n<=LIMITS[who]
    slots=read(RECOVERY/'dataset.json')
    for slot in slots:
        case=slot['row']['id'];who=slot['reviewer'];valid=None
        for attempt in (1,2):
            key=specification(slot,attempt)[-1]
            if not (who_folder(who)/(key+'.request.json')).exists():continue
            assert valid is None,'An accepted recovery slot was requested again'
            try:valid=replay(slot,attempt)
            except Exception:continue
        if valid:new[who,case]=valid
    assert len(new)==len(slots),'Residual formatting assessments remain unavailable; do not promote incomplete views'
    for p in read(PASS/'manifest.json')['partitions']:
        original=read(PASS/'analyses'/p['stage']/(p['phase']+'-'+p['reviewer']+'.json'))
        addition={case:{**item['annotation'],**{k:v for k,v in item.items() if k!='annotation'}} for (who,case),item in new.items() if who==p['reviewer'] and case in p['missing_ids']}
        assert not set(addition)&set(original['ratings'])
        value={**original,'ratings':{**original['ratings'],**addition},'gaps':[],
               'new_annotations':original['new_annotations']+len(addition),'format_recovery_manifest_sha256':sha(RECOVERY/'manifest.json')}
        assert len(value['ratings'])==p['assigned']
        write(PASS/'completed-analyses'/p['stage']/(p['phase']+'-'+p['reviewer']+'.json'),value)
    result={'passed':True,'assessment_complete':True,'checked_utc':datetime.now(timezone.utc).isoformat(),
        'new_requests':request_counts,'new_accepted':read(PASS/'audit.json')['new_accepted']+len(new),
        'missing':0,'format_recovery_annotations':len(new),'original_execution_audit_sha256':sha(PASS/'execution-audit.json'),
        'recovery_manifest_sha256':sha(RECOVERY/'manifest.json'),'generation_jobs':0,
        'partitions':[{**{k:p[k] for k in ('id','stage','phase','reviewer','assigned','retained')},'new':p['missing'],'reviewed':p['assigned'],'missing':0} for p in read(PASS/'manifest.json')['partitions']],
        'scope':'Original three-round assessment plus prospective literal-citation recovery; unchanged total budgets, old labels and target-model responses. Validity is not semantic truth.'}
    assert result['new_accepted']==2322
    write(RECOVERY/'audit.json',result);write(PASS/'completion-audit.json',result)
    write(PASS/'coverage-completed.json',{'partitions':result['partitions'],'new_accepted':result['new_accepted'],'missing':0,'requests':request_counts})
    emit('assessments_complete',accepted=result['new_accepted'],combined_requests=request_counts)
    return result


def run():
    verify();receipt=read(RECOVERY/'preregistration-receipt.json')
    assert receipt['pages_verified'] and receipt['manifest_sha256']==sha(RECOVERY/'manifest.json')
    assert subprocess.check_output([shutil.which('codex'),'--version'],text=True,encoding='utf-8').strip()==read(RECOVERY/'runtime.json')['cli_version']
    from lfminquiry.review_only_v1 import worker_lock
    with worker_lock():
        for slot in read(RECOVERY/'dataset.json'):
            accepted_file=RECOVERY/'accepted'/(slot['reviewer']+'-'+slot['row']['id']+'.json')
            if accepted_file.exists():continue
            for attempt in (1,2):
                value=execute(slot,attempt)
                if value:
                    write(accepted_file,value);break
            emit('reviewing',case=slot['row']['id'],reviewer=slot['reviewer'],combined_requests={w:used(w) for w in MODELS})
        audit_and_combine()


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['freeze','run','audit']);a=p.parse_args()
    {'freeze':freeze_plan,'run':run,'audit':audit_and_combine}[a.action]()
