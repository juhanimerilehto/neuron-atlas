"""Launch only the separately budgeted saved-response semantic review."""
import json, os, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path
from launch_lfm_followup import alive

root = Path(__file__).resolve().parents[1]
state = root / '.cache/lfm-review-only-service.json'
if state.exists() and alive(json.loads(state.read_text(encoding='utf-8'))['pid']):
    raise RuntimeError('A recorded review-only worker is alive; inspect before recovery')
stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
log = root / '.cache' / (stamp + '-lfm-review-only-v1.log')
with log.open('ab') as stream:
    process = subprocess.Popen([sys.executable, str(root / 'scripts/run_lfm_inquiry.py'), 'review_only_v1', 'run'],
        cwd=root, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT,
        env={**os.environ, 'PYTHONIOENCODING':'utf-8', 'PYTHONUNBUFFERED':'1'},
        creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_BREAKAWAY_FROM_JOB)
value = {'pid':process.pid, 'log':log.relative_to(root).as_posix(), 'module':'review_only_v1',
         'pass':'review-only-20261129-v1', 'started_utc':datetime.now(timezone.utc).isoformat()}
state.write_text(json.dumps(value, indent=2)+'\n', encoding='utf-8')
print(json.dumps(value), flush=True)
