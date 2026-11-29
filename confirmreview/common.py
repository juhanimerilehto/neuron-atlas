import hashlib,json,sqlite3
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
PROGRAM=ROOT/'campaigns/steering-confirmation-20261129-v1'
OUT=PROGRAM/'review-recovery-v2'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def identity(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def write(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);t=p.with_suffix(p.suffix+'.tmp');t.write_text(json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8');t.replace(p)
def event(stage,**kw):
    v={'campaign':PROGRAM.name,'recovery':OUT.name,'stage':stage,'timestamp_utc':datetime.now(timezone.utc).isoformat(),**kw}
    write(OUT/'status.json',v);write(PROGRAM/'status.json',v)
    with (OUT/'events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(v)+'\n')
    print(json.dumps(v),flush=True)
def raw_rows():
    rows=[]
    for p in sorted(PROGRAM.glob('*/jobs.sqlite')):
        with sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True) as c:rows.extend({'id':i,'checkpoint':p.parent.name,'config':json.loads(cfg),'result':json.loads(r)} for i,cfg,r in c.execute("SELECT id,config,result FROM jobs WHERE status='complete'"))
    assert len(rows)==4000;return rows
def job_hashes():return {r['id']:identity(r) for r in raw_rows()}
def verify():
    m=read(OUT/'manifest.json');old=read(PROGRAM/'manifest.json')
    assert identity(old)==m['original_manifest_identity']
    for p,h in {**old['sources'],**old['inputs'],**m['sources'],**m['inputs']}.items():assert sha(ROOT/p)==h,'Frozen file changed: '+p
    for p,h in read(OUT/'preserved-artifacts.json').items():assert sha(ROOT/p)==h,'Retained evidence changed: '+p
    assert job_hashes()==read(OUT/'preserved-job-hashes.json')
    return m
