import hashlib,json,sqlite3
from datetime import datetime,timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'campaigns/steering-confirmation-20261129-v1'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def identity(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def write(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);t=p.with_suffix(p.suffix+'.tmp')
    t.write_text(json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8');t.replace(p)
def event(stage,**kw):
    v={'campaign':OUT.name,'stage':stage,'timestamp_utc':datetime.now(timezone.utc).isoformat(),**kw};write(OUT/'status.json',v)
    with (OUT/'events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(v,ensure_ascii=False)+'\n')
    print(json.dumps(v),flush=True)
def rows():
    result=[]
    for p in sorted(OUT.glob('*/jobs.sqlite')):
        with sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True) as c:
            result.extend({'id':i,'checkpoint':p.parent.name,'config':json.loads(cfg),'result':json.loads(r)} for i,cfg,r in c.execute("SELECT id,config,result FROM jobs WHERE status='complete'"))
    return result
def verify():
    m=read(OUT/'manifest.json')
    for p,h in {**m['sources'],**m['inputs']}.items():assert digest(ROOT/p)==h,'Frozen file changed: '+p
    assert identity(read(OUT/'plan.json'))==m['plan_identity']
    return m
