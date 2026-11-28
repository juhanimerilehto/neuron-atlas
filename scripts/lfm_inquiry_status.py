"""Read-only campaign status from saved events, SQLite journals and reviewer requests."""
import argparse,json,shutil,sqlite3,sys
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lfminquiry.common_v1 import PROGRAM,read,write


def snapshot():
    stages=[];total={n:{'assigned':0,'complete':0,'ineligible':0} for n in ('original','abliterated')}
    for d in sorted((PROGRAM/'stages').iterdir()):
        if not d.is_dir():continue
        value={'stage':d.name,'status':read(d/'status.json') if (d/'status.json').exists() else {},'journals':{}}
        for name in total:
            path=d/name/'jobs.sqlite'
            if not path.exists():continue
            with sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True) as db:
                db.execute('BEGIN')
                assigned,complete,ineligible=db.execute("SELECT count(*),sum(status='complete'),sum(status='complete' AND json_extract(result,'$.eligible')=0) FROM jobs").fetchone()
                counts={'assigned':assigned,'complete':complete or 0,'ineligible':ineligible or 0}
                value['journals'][name]={**counts,'phases':[{'phase':phase,'status':status,'n':n} for phase,status,n in db.execute("SELECT json_extract(config,'$.stage'),status,count(*) FROM jobs GROUP BY 1,2")]}
                for key in counts:total[name][key]+=counts[key]
        stages.append(value)
    requests={}
    for who,folder,cap in [('Terra','codex',300),('Sol','codex-confirm',160)]:
        directory=PROGRAM/folder;files=list(directory.glob('*.attempt-*.request.json'));supplemental=0
        for bundle in directory.glob('*.bundle.json'):
            if '_rowsupp_' in read(bundle).get('namespace',''):
                supplemental+=len(list(directory.glob(bundle.name.removesuffix('.bundle.json')+'.attempt-*.request.json')))
        requests[who]={'used':len(files),'limit':cap,'supplementary_used':supplemental,'supplementary_limit':32,
            'last_request_utc':datetime.fromtimestamp(max(p.stat().st_mtime for p in files),timezone.utc).isoformat() if files else None}
    return {'timestamp_utc':datetime.now(timezone.utc).isoformat(),'programme':PROGRAM.name,'programme_status':read(PROGRAM/'status.json'),
        'service':read(ROOT/'.cache/lfm-inquiry-service.json'),'totals':total,'requests':requests,'stages':stages,
        'free_disk_gib':round(shutil.disk_usage(ROOT).free/1024**3,3),
        'scope':'Read-only database snapshots. Detached process liveness must be checked on the host; a saved PID alone is not proof.'}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path);a=p.parse_args();value=snapshot()
    if a.output:write(a.output,value)
    print(json.dumps(value,indent=2))
