"""Pre-measurement orchestration correction: durable invocation ceiling and worker locks."""
import msvcrt,os,subprocess,sys,time
from datetime import datetime,timezone
from lfminquiry import programme_v1 as base
from lfminquiry.common_v1 import ROOT,PROGRAM,read,event,sha


def busy(stage):
    with (PROGRAM/'stages'/stage/'.worker.lock').open('a+b') as lock:
        lock.seek(0)
        if not lock.read(1):lock.write(b'0');lock.flush()
        lock.seek(0)
        try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:return True
        lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1);return False


def invoke(module,stage):
    amendment=read(PROGRAM/'premeasurement-orchestration-v2.json')
    for file,h in amendment['source_sha256'].items():assert sha(ROOT/file)==h
    deadline=time.monotonic()+12*3600
    while busy(stage):
        audit=PROGRAM/'stages'/stage/'audit.json'
        if audit.exists() and read(audit)['passed']:return 0
        if time.monotonic()>deadline:raise RuntimeError('Existing frozen worker has not exited within12hours; retained evidence needs inspection')
        event(PROGRAM,'existing_stage_worker',current_stage=stage,action='Waiting without launching a duplicate or consuming an invocation')
        time.sleep(15)
    events=[__import__('json').loads(line) for line in (PROGRAM/'events.jsonl').read_text(encoding='utf-8').splitlines()] if (PROGRAM/'events.jsonl').exists() else []
    count=sum(e.get('stage')=='running' and e.get('current_stage')==stage for e in events)
    assert count<3,'Durable stage invocation ceiling reached'
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ');log=PROGRAM/'logs'/(stamp+'-'+stage+'.log');log.parent.mkdir(exist_ok=True)
    with log.open('ab') as stream:
        child=subprocess.Popen([sys.executable,str(ROOT/'scripts/run_lfm_inquiry.py'),'guard_v1',module],cwd=ROOT,
            stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT,
            env={**os.environ,'PYTHONIOENCODING':'utf-8','PYTHONUNBUFFERED':'1'},creationflags=subprocess.CREATE_NO_WINDOW)
        event(PROGRAM,'running',current_stage=stage,worker_pid=child.pid,invocation=count+1,log=log.relative_to(ROOT).as_posix(),orchestration='programme_v2')
        return child.wait()


base.invoke=invoke

if __name__=='__main__':base.main()
