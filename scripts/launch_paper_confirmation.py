"""Finite detached worker; exact jobs and all reviewer attempts resume from disk."""
import json,os,subprocess,sys
from pathlib import Path
from datetime import datetime,timezone
from launch_lfm_followup import alive
root=Path(__file__).resolve().parents[1];state=root/'.cache/paper-confirmation-service.json'
if state.exists() and alive(json.loads(state.read_text())['pid']):raise RuntimeError('Recorded confirmation worker is alive')
stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ');log=root/'.cache'/(stamp+'-paper-confirmation.log')
with log.open('ab') as stream:
    p=subprocess.Popen([sys.executable,str(root/'scripts/run_paper_confirmation.py'),'run'],cwd=root,stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT,
        env={**os.environ,'PYTHONIOENCODING':'utf-8','PYTHONUNBUFFERED':'1'},creationflags=subprocess.DETACHED_PROCESS|subprocess.CREATE_NEW_PROCESS_GROUP|subprocess.CREATE_BREAKAWAY_FROM_JOB)
value={'pid':p.pid,'log':log.relative_to(root).as_posix(),'campaign':'steering-confirmation-20261129-v1','started_utc':datetime.now(timezone.utc).isoformat()}
state.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8');print(json.dumps(value))
