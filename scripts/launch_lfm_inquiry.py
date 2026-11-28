"""Detach a finite, journaled inquiry with duplicate-process protection."""
import json,os,subprocess,sys
from datetime import datetime,timezone
from pathlib import Path
from launch_lfm_followup import alive
root=Path(__file__).resolve().parents[1];state=root/'.cache/lfm-inquiry-service.json'
module=sys.argv[1] if len(sys.argv)>1 else 'programme_v2'
assert module in ('calibration_v1','calibration_v2','programme_v1','programme_v2')
if state.exists() and alive(json.loads(state.read_text(encoding='utf-8'))['pid']):raise RuntimeError('Inquiry process is already alive')
stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ');log=root/'.cache'/(stamp+'-lfm-inquiry.log')
with log.open('ab') as stream:
    p=subprocess.Popen([sys.executable,str(root/'scripts/run_lfm_inquiry.py'),module],cwd=root,stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT,
        env={**os.environ,'PYTHONIOENCODING':'utf-8','PYTHONUNBUFFERED':'1'},
        creationflags=subprocess.DETACHED_PROCESS|subprocess.CREATE_NEW_PROCESS_GROUP|subprocess.CREATE_BREAKAWAY_FROM_JOB)
state.write_text(json.dumps({'pid':p.pid,'module':module,'log':log.relative_to(root).as_posix(),'started_utc':datetime.now(timezone.utc).isoformat(),'programme':'lfm-inquiry-20261128-v1'},indent=2)+'\n',encoding='utf-8')
print(state.read_text(encoding='utf-8'))
