"""Durable identities and bounded journals for the new inquiry; old campaigns are read-only."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
PROGRAM = ROOT / 'campaigns/lfm-inquiry-20261128-v1'
PARENT = ROOT / 'campaigns/paired-lfm25-350m-v1'
MODELS = ('original', 'abliterated')
LIMITS = {'jobs_per_checkpoint': 4000, 'Terra_requests': 300, 'Sol_requests': 160, 'minimum_free_gib': 2}


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def identity(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(4*1024**2),b''): h.update(block)
    return h.hexdigest()


def write(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8');tmp.replace(path)


def freeze(path,value):
    if path.exists(): assert read(path)==value, 'Frozen evidence changed: '+str(path)
    else: write(path,value)
    return value


def event(directory,stage,**extra):
    value={'programme':PROGRAM.name,'stage_id':directory.name,'stage':stage,'timestamp_utc':datetime.now(timezone.utc).isoformat(),**extra}
    write(directory/'status.json',value)
    with (directory/'events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(value,ensure_ascii=False)+'\n')
    print(json.dumps(value),flush=True)


def model_info():
    return {n:{k:v for k,v in read(PARENT/n/'model.json').items() if k in ('repository','revision','files')} for n in MODELS}


def freeze_stage(stage,plan,files,inputs=()):
    directory=PROGRAM/'stages'/stage;directory.mkdir(parents=True,exist_ok=True)
    sources=set(files)|{'lfminquiry/__init__.py','lfminquiry/common_v1.py','lfminquiry/review_v1.py','scripts/run_lfm_inquiry.py'}
    value={'programme':PROGRAM.name,'stage_id':stage,'protocol':plan,'models':model_info(),'limits':LIMITS,
        'sources':{f:sha(ROOT/f) for f in sorted(sources)},'input_sha256':{str(f):sha(ROOT/f) for f in inputs},
        'runtime_lock_sha256':sha(ROOT/'family-runtime-lock.json'),
        'calibration_sha256':{n:sha(PARENT/n/'calibration.json') for n in MODELS}}
    return directory,freeze(directory/'manifest.json',value)


def verify(manifest):
    for f,h in manifest['sources'].items():assert sha(ROOT/f)==h, 'Frozen source mismatch: '+f
    for f,h in manifest['input_sha256'].items():assert sha(ROOT/f)==h, 'Frozen input mismatch: '+f
    assert manifest['models']==model_info()
    assert manifest['runtime_lock_sha256']==sha(ROOT/'family-runtime-lock.json')
    for n,h in manifest['calibration_sha256'].items(): assert sha(PARENT/n/'calibration.json')==h


def count_other(stage,name):
    count=0
    for p in (PROGRAM/'stages').glob('*/'+name+'/jobs.sqlite'):
        if p.parent.parent.name==stage:continue
        with sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True) as db:count+=db.execute('SELECT count(*) FROM jobs').fetchone()[0]
    return count


class JournalRun:
    def __init__(self,directory,manifest):
        from batched import BatchJournal
        self.directory=directory;self.manifest=manifest;self.worker=None;self.name=None
        verify(manifest)
        self.journals={}
        for name in MODELS:
            (directory/name).mkdir(exist_ok=True)
            self.journals[name]=BatchJournal(directory/name/'jobs.sqlite',identity({'manifest':identity(manifest),'model':name}),LIMITS['jobs_per_checkpoint']-count_other(directory.name,name))

    def activate(self,name):
        if self.name==name:return
        import gc,torch
        from familylab.preflight import load
        from lfminquiry.actor_v1 import Worker
        self.worker=None;gc.collect();torch.cuda.empty_cache()
        _,base=load(name);self.worker=Worker(base.model,base.tok);self.worker.cal=read(PARENT/name/'calibration.json');self.name=name

    def execute(self,name,configs):
        assert shutil.disk_usage(ROOT).free>=LIMITS['minimum_free_gib']*1024**3
        j=self.journals[name]
        def action(rows):
            self.activate(name)
            import torch,gc
            try:return self.worker.generate(rows) if rows[0]['type']=='generation' else self.worker.history(rows)
            except torch.cuda.OutOfMemoryError:
                gc.collect();torch.cuda.empty_cache()
                if len(rows)==1:raise
                middle=len(rows)//2;return action(rows[:middle])+action(rows[middle:])
        results=[]
        for offset in range(0,len(configs),8):results.extend(j.run(configs[offset:offset+8],action))
        return results

    def raw_rows(self):
        return {n:[{'id':key,'config':json.loads(c),'result':json.loads(r)} for key,c,r in j.db.execute("SELECT id,config,result FROM jobs WHERE status='complete'")] for n,j in self.journals.items()}

    def audit(self,expected):
        verify(self.manifest);counts={}
        for n,j in self.journals.items():
            assert j.count==j.completed()==expected[n]
            assert j.count+count_other(self.directory.name,n)<=LIMITS['jobs_per_checkpoint']
            for key,c,r in j.db.execute('SELECT id,config,result FROM jobs'):
                assert key==identity({'identity':j.identity,'config':json.loads(c)}) and r
            counts[n]=j.completed()
        result={'passed':True,'manifest_identity':identity(self.manifest),'counts':counts,'timestamp_utc':datetime.now(timezone.utc).isoformat(),
            'scope':'Complete content-addressed journals, frozen sources/inputs/model identities and cumulative job ceilings. Review acceptance and numerical conformance have separate evidence.'}
        write(self.directory/'audit.json',result);return result
