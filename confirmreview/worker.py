"""Finite streamed review recovery; never loads a target model or edits old evidence."""
import json,re,shutil,subprocess,threading,time
from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor,wait
from collections import Counter
from filelock import FileLock
from confirmreview.common import ROOT,PROGRAM,OUT,read,write,verify,event,identity,sha
from confirmreview.codec import MODELS,INSTRUCTION,schema,wire,accept
STOP=threading.Event()

def requests(who):return len(list((PROGRAM/'reviews'/who).glob('*.request.json')))+len(list((OUT/'calls'/who).glob('*.request.json')))
def aggregate():
    return {who:{'accepted':len(read(OUT/'accepted'/f'{who}.json')) if (OUT/'accepted'/f'{who}.json').exists() else len(read(OUT/'baseline'/f'{who}.json')),
        'assigned':3820,'requests':requests(who),'ceiling':200} for who in MODELS}

def reviewer(who):
    folder=OUT/'calls'/who;folder.mkdir(parents=True,exist_ok=True)
    baseline=read(OUT/'baseline'/f'{who}.json');path=OUT/'accepted'/f'{who}.json'
    accepted=read(path) if path.exists() else dict(baseline)
    assert all(accepted[k]==v for k,v in baseline.items())
    sources={r['id']:r for r in read(OUT/'dataset.json')}
    counts=Counter(read(OUT/'original-presentations.json')[who])
    for f in sorted(folder.glob('*.request.json')):
        spec=read(f);counts.update(r['id'] for r in spec['source'])
        try:valid,_=accept(folder,f.name.removesuffix('.request.json'))
        except Exception:continue
        for k,v in valid.items():
            if k in accepted:assert accepted[k]==v
            else:accepted[k]=v
    write(path,accepted);consecutive=0
    cli=shutil.which('codex');assert cli
    version=subprocess.check_output([cli,'--version'],text=True,encoding='utf-8').strip()
    for phase,size in [('availability',8),('main',24),('residual',8),('cited',1)]:
        plan_path=folder/f'{phase}-plan.json'
        if plan_path.exists():groups=read(plan_path)
        else:
            threshold=3 if phase=='cited' else 2
            pending=sorted((k for k in sources if k not in accepted and counts[k]<threshold),key=lambda k:identity({'phase':phase,'who':who,'id':k}))
            groups=[pending[:8]] if phase=='availability' and pending else [pending[i:i+size] for i in range(0,len(pending),size)]
            write(plan_path,groups)
        for gi,group in enumerate(groups):
            if STOP.is_set():raise RuntimeError('Recovery stopped after a provider or transport failure')
            stem=f'{phase}-{gi:04}';request=folder/(stem+'.request.json')
            if request.exists():continue
            selected=[sources[k] for k in group if k not in accepted and counts[k]<3]
            if not selected:continue
            assert requests(who)<200,'Combined reviewer request ceiling reached'
            assert shutil.disk_usage(ROOT).free>=2*1024**3,'Disk reserve reached'
            cited=phase=='cited';payload,mapping,citations=wire(selected,cited)
            sfile=folder/(stem+'.schema.json');write(sfile,schema(cited))
            workspace=folder/'evidence-only';workspace.mkdir(exist_ok=True)
            command=[cli,'exec','--model',MODELS[who],'-c','model_reasoning_effort="medium"','--ignore-user-config','--ephemeral','--sandbox','read-only',
                '--skip-git-repo-check','--cd',str(workspace),'--json','--output-schema',str(sfile),'--output-last-message',str(folder/(stem+'.response.json')),'-']
            prompt=INSTRUCTION+'\nEVIDENCE:\n'+json.dumps({'rows':payload},ensure_ascii=False)
            write(request,{'source':selected,'wire':payload,'mapping':mapping,'citations':citations,'cited':cited,'command':command,
                'requested_model':MODELS[who],'reasoning_effort':'medium','resolved_checkpoint':None,'cli_version':version,
                'prompt_sha256':__import__('hashlib').sha256(prompt.encode()).hexdigest(),'started_utc':datetime.now(timezone.utc).isoformat()})
            counts.update(r['id'] for r in selected)
            assert max(counts.values())<=3
            failed=False
            try:
                timed_out=False
                with (folder/(stem+'.events.jsonl')).open('w',encoding='utf-8') as stdout,(folder/(stem+'.stderr.log')).open('w',encoding='utf-8') as stderr:
                    p=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=stdout,stderr=stderr,text=True,encoding='utf-8',creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                    try:p.communicate(input=prompt,timeout=720)
                    except subprocess.TimeoutExpired:
                        timed_out=True;p.kill();p.communicate(timeout=15)
                write(folder/(stem+'.execution.json'),{'returncode':p.returncode,'timed_out':timed_out,'finished_utc':datetime.now(timezone.utc).isoformat()})
                stderr=(folder/(stem+'.stderr.log')).read_text(encoding='utf-8')
                api_errors=[]
                for line in (folder/(stem+'.events.jsonl')).read_text(encoding='utf-8').splitlines():
                    try:
                        e=json.loads(line)
                        if e.get('type') in ['error','turn.failed','thread.error'] or e.get('item',{}).get('type')=='error':api_errors.append(json.dumps(e))
                    except Exception:pass
                if re.search(r'usage.limit|quota.exceed|insufficient.quota|not.authenticated|invalid.api.key',stderr+'\n'+'\n'.join(api_errors),re.I):
                    STOP.set();raise RuntimeError('Provider quota/authentication failure; new launches stopped')
                valid,errors=accept(folder,stem)
                assert not set(valid)&set(accepted),'Accepted annotation resubmitted'
                accepted.update(valid);write(path,accepted)
                write(folder/(stem+'.acceptance.json'),{'accepted_ids':list(valid),'rejected':errors,'missing':[r['id'] for r in selected if r['id'] not in valid]})
                if phase=='availability' and not valid:raise RuntimeError('Availability request returned no valid rows')
                consecutive=0
            except Exception as exc:
                failed=True;consecutive+=1
                write(folder/(stem+'.error.json'),{'error':str(exc),'type':type(exc).__name__,'consecutive_whole_request_failures':consecutive})
                if phase=='availability' or consecutive>=2:STOP.set()
            status={'reviewer':who,'accepted':len(accepted),'assigned':len(sources),'missing':len(sources)-len(accepted),'requests':requests(who),'phase':phase,'timestamp_utc':datetime.now(timezone.utc).isoformat()}
            write(folder/'status.json',status)
            with (folder/'events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(status)+'\n')
            print(json.dumps(status),flush=True)
            if STOP.is_set():raise RuntimeError('Recovery stopped; inspect retained request/stream/error evidence')
    write(OUT/'coverage'/f'{who}.json',{'assigned':len(sources),'accepted':len(accepted),'missing':sorted(set(sources)-set(accepted)),'requests':requests(who),'ceiling':200})

def main():
    with FileLock(str(PROGRAM/'worker.lock'),timeout=0),FileLock(str(OUT/'worker.lock'),timeout=0):
        manifest=verify();receipt=read(OUT/'preregistration-receipt.json')
        assert receipt['manifest_identity']==identity(manifest) and receipt['pages_verified']
        event('reviewing',new_numerical_jobs=0,reviews=aggregate())
        with ThreadPoolExecutor(max_workers=2) as pool:
            fs=[pool.submit(reviewer,w) for w in MODELS]
            while not all(f.done() for f in fs):
                wait(fs,timeout=15);event('reviewing',new_numerical_jobs=0,reviews=aggregate())
            for f in fs:f.result()
        from confirmreview.audit import audit
        from confirmreview.projection_v2 import publish
        result=audit()
        if not result['assessment_complete']:event('review_limits_reached',reviews=aggregate());return
        publish();event('local_complete_publication_pending',reviews=aggregate(),new_numerical_jobs=0)
