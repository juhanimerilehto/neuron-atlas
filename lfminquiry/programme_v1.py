"""Finite detached orchestration; recover only frozen process failures, never reset evidence."""
import ctypes,json,msvcrt,os,subprocess,sys,time
from datetime import datetime,timezone
from lfminquiry.common_v1 import ROOT,PROGRAM,LIMITS,read,write,freeze,event,sha,identity

STAGES=[('01-assessment-calibration','calibration_v1'),('01-assessment-calibration-r2','calibration_v2'),('02-language-topic-map','map_v1'),('03-state-and-token-history','persistence_v1')]


def freeze_programme():
    from lfminquiry import map_v1,persistence_v1
    assert read(PROGRAM/'stages/01-assessment-calibration/audit.json')['passed']
    assert read(PROGRAM/'stages/01-assessment-calibration-r2/audit.json')['passed']
    manifests={}
    for builder in (map_v1,persistence_v1):
        d,m=builder.prepare();manifests[d.name]=identity(m)
    calibration=read(PROGRAM/'stages/01-assessment-calibration/manifest.json')
    manifests['01-assessment-calibration']=identity(calibration)
    manifests['01-assessment-calibration-r2']=identity(read(PROGRAM/'stages/01-assessment-calibration-r2/manifest.json'))
    return freeze(PROGRAM/'programme.json',{'programme':PROGRAM.name,'finite_stages':[s for s,_ in STAGES],
        'limits':LIMITS,'stage_manifest_identities':manifests,'maximum_generation_assignments_per_checkpoint':2200,
        'maximum_generation_assignments_total':4400,'source_sha256':sha(__import__('pathlib').Path(__file__)),
        'recovery':'At most3 process invocations per unfinished stage. Two Codex attempts per immutable bundle. Never reset jobs or raw requests; stop on changed source/input identities or exhausted ceilings.',
        'publication':'Publish frozen GPU plans and verify Pages before stage02/03 jobs. Publish assessed results and audits without replacing old findings. No recurring automation is created.',
        'scope':'Assessment calibration, compositional language/topic mapping, and two-mode persistence only. Natural-activation resampling, weight-matrix exchanges and paper claims remain future work.'})


def invoke(module,stage):
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ');log=PROGRAM/'logs'/(stamp+'-'+stage+'.log');log.parent.mkdir(exist_ok=True)
    with log.open('ab') as stream:
        child=subprocess.Popen([sys.executable,str(ROOT/'scripts/run_lfm_inquiry.py'),module],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT,
            env={**os.environ,'PYTHONIOENCODING':'utf-8','PYTHONUNBUFFERED':'1'},creationflags=subprocess.CREATE_NO_WINDOW)
        event(PROGRAM,'running',current_stage=stage,worker_pid=child.pid,log=log.relative_to(ROOT).as_posix())
        return child.wait()


def main():
    PROGRAM.mkdir(parents=True,exist_ok=True)
    if len(sys.argv)>1 and sys.argv[1]=='freeze':print(json.dumps(freeze_programme()));return
    plan=freeze_programme()
    for stage in ('02-language-topic-map','03-state-and-token-history'):
        receipt=read(PROGRAM/'stages'/stage/'preregistration-receipt.json')
        assert receipt['pages_verified'] and receipt['manifest_identity']==plan['stage_manifest_identities'][stage]
    with (PROGRAM/'.programme.lock').open('a+b') as lock:
        lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        awake=ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
        try:
            for stage,module in STAGES:
                d=PROGRAM/'stages'/stage
                if (d/'audit.json').exists() and read(d/'audit.json')['passed']:continue
                for attempt in range(3):
                    code=invoke(module,stage)
                    if code==0 and (d/'audit.json').exists() and read(d/'audit.json')['passed']:break
                    event(PROGRAM,'recoverable_process_exit',current_stage=stage,attempt=attempt+1,returncode=code,evidence_preserved=True)
                    time.sleep(10)
                else:raise RuntimeError('Three stage process exits; retained evidence needs diagnosis')
            event(PROGRAM,'measurements_complete',next_action='Independent audit, catalogue export and verified publication remain required.')
        except BaseException as e:event(PROGRAM,'needs_attention',error_type=type(e).__name__,error=str(e));raise
        finally:
            if awake:ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
            lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)


if __name__=='__main__':main()
