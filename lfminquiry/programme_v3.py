"""Versioned recovery orchestration; numerical identities, job journals and ceilings persist."""
import os,subprocess,sys,time
from datetime import datetime,timezone
from lfminquiry import programme_v2 as previous
from lfminquiry.common_v1 import ROOT,PROGRAM,read,event,sha


def invoke(module,stage):
    amendment=read(PROGRAM/'review-acceptance-recovery-v1.json')
    for file,h in amendment['source_sha256'].items():assert sha(ROOT/file)==h
    deadline=time.monotonic()+12*3600
    while previous.busy(stage):
        audit=PROGRAM/'stages'/stage/'audit.json'
        if audit.exists() and read(audit)['passed']:return 0
        if time.monotonic()>deadline:raise RuntimeError('Existing worker remains locked; inspect retained evidence')
        event(PROGRAM,'existing_stage_worker',current_stage=stage);time.sleep(15)
    events=[__import__('json').loads(line) for line in (PROGRAM/'events.jsonl').read_text(encoding='utf-8').splitlines()] if (PROGRAM/'events.jsonl').exists() else []
    count=sum(e.get('stage')=='running' and e.get('current_stage')==stage for e in events);assert count<3,'Durable stage invocation ceiling reached'
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ');log=PROGRAM/'logs'/(stamp+'-'+stage+'-row-recovery.log')
    with log.open('ab') as stream:
        child=subprocess.Popen([sys.executable,str(ROOT/'scripts/run_lfm_inquiry.py'),'guard_v2',module],cwd=ROOT,stdin=subprocess.DEVNULL,
            stdout=stream,stderr=subprocess.STDOUT,env={**os.environ,'PYTHONIOENCODING':'utf-8','PYTHONUNBUFFERED':'1'},creationflags=subprocess.CREATE_NO_WINDOW)
        event(PROGRAM,'running',current_stage=stage,worker_pid=child.pid,invocation=count+1,log=log.relative_to(ROOT).as_posix(),orchestration='programme_v3',review_acceptance_recovery_sha256=sha(PROGRAM/'review-acceptance-recovery-v1.json'))
        return child.wait()


previous.base.STAGES=[('01-assessment-calibration','calibration_v1'),('01-assessment-calibration-r2','calibration_v2'),
    ('02-language-topic-map','map_recovery_v1'),('03-state-and-token-history','persistence_recovery_v1')]
previous.base.invoke=invoke
if __name__=='__main__':previous.base.main()
