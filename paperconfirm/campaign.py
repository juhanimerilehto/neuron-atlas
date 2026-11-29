import gc,json,os,shutil,sys,torch
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from filelock import FileLock
from batched import BatchJournal
from paperconfirm.common import ROOT,OUT,read,write,verify,identity,event,rows
from paperconfirm.plan import CHECKPOINTS,PROMPTS,modes,config
from paperconfirm.runtime import load

def configs_for(name,prompt):
    available=modes(name);mode,l,n,d=available[0]
    result=[config(prompt,'natural',l,n,d,'natural',condition='baseline')]
    for mode,l,n,d in available:
        result.extend(config(prompt,mode,l,n,d,mode+'-'+schedule,schedule) for schedule in ['all','prompt','until_8','until_32'])
    return result

def main():
    with FileLock(str(OUT/'worker.lock'),timeout=0):execute()

def execute():
    m=verify();receipt=read(OUT/'preregistration-receipt.json')
    assert receipt['manifest_identity']==identity(m) and receipt['pages_verified']
    assert read(OUT/'preflight.json')['passed']
    torch.set_num_threads(4);torch.backends.cuda.matmul.allow_tf32=False;torch.manual_seed(2911)
    journals={}
    for name in CHECKPOINTS:
        directory=OUT/name;directory.mkdir(exist_ok=True)
        journals[name]=BatchJournal(directory/'jobs.sqlite',identity({'manifest':identity(m),'checkpoint':name}),1600)
    for name in CHECKPOINTS:
        j=journals[name];w=None
        def action(cs):
            nonlocal w
            assert shutil.disk_usage(ROOT).free>=2*1024**3,'Disk reserve reached'
            if w is None:w=load(name)
            return w.history(cs) if cs[0]['type']=='history' else w.generate(cs)
        for pi,prompt in enumerate(PROMPTS):
            cfgs=configs_for(name,prompt);values=j.run(cfgs,action)
            bank={c['setting']:(c,v) for c,v in zip(cfgs,values)}
            for mode,l,n,d in modes(name):
                for source,branches in [('natural',[8,32]),('steered',[8])]:
                    origin=bank['natural' if source=='natural' else mode+'-all'];source_id=identity({'identity':j.identity,'config':origin[0]})
                    for k in branches:
                        conditions=['off','coordinate'] if source=='steered' else ['off','coordinate','random0','random1','restore_all']+(['restore_attention','restore_convolution'] if name.startswith('lfm') else [])
                        cs=[]
                        for condition in conditions:
                            c=config(prompt,mode,l,n,d,f'{mode}-k{k}-{source}-{condition}','until_'+str(k),cap=96,type='history',branch_tokens=k,
                                history_token_ids=origin[1]['token_ids'],history_source=source,history_source_job_id=source_id,cache_restore=None)
                            if condition=='off':c['condition']='baseline'
                            if condition.startswith('random'):c['random_index']=int(condition[-1])
                            if condition.startswith('restore_'):c['cache_restore']=condition[8:]
                            cs.append(c)
                        j.run(cs,action)
            if pi<8:
                for mode,l,n,d in modes(name):
                    for seed in (101,202):
                        for schedule in ('natural','all','until_8'):
                            c=config(prompt,mode,l,n,d,mode+'-sample-'+schedule,schedule if schedule!='natural' else 'all',cap=96,sample_seed=seed)
                            if schedule=='natural':c['condition']='baseline'
                            j.run([c],action)
            event('generating',checkpoint=name,prompts_complete=pi+1,prompts_total=32,completed={n:x.completed() for n,x in journals.items()})
        w=None;gc.collect();torch.cuda.empty_cache();verify()
    total=sum(j.completed() for j in journals.values());assert total==4000
    event('reviewing',completed_jobs=total)
    from paperconfirm.review import eligible_rows,run
    data=eligible_rows(rows())
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures={who:pool.submit(run,who,data) for who in ('Terra','Sol')}
        for who,future in futures.items():future.result()
    from paperconfirm.audit import audit
    from paperconfirm.publish import publish
    audit();publish();event('local_complete_publication_pending',completed_jobs=total)
