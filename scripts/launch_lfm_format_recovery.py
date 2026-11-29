"""Detached launcher for the finite, source-bound literal-citation recovery."""
import json,os,subprocess,sys
from datetime import datetime,timezone
from pathlib import Path
from launch_lfm_followup import alive
root=Path(__file__).resolve().parents[1];state=root/'.cache/lfm-format-recovery-service.json'
if state.exists() and alive(json.loads(state.read_text(encoding='utf-8'))['pid']):raise RuntimeError('A recovery worker is already alive')
stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ');log=root/'.cache'/(stamp+'-lfm-format-recovery.log')
with log.open('ab') as stream:
 p=subprocess.Popen([sys.executable,str(root/'scripts/run_lfm_inquiry.py'),'format_recovery_v1','run'],cwd=root,stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT,env={**os.environ,'PYTHONIOENCODING':'utf-8','PYTHONUNBUFFERED':'1'},creationflags=subprocess.DETACHED_PROCESS|subprocess.CREATE_NEW_PROCESS_GROUP|subprocess.CREATE_BREAKAWAY_FROM_JOB)
value={'pid':p.pid,'log':log.relative_to(root).as_posix(),'started_utc':datetime.now(timezone.utc).isoformat(),'module':'format_recovery_v1'}
state.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8');print(json.dumps(value))
