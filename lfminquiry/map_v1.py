"""Full paired-checkpoint dose map, fresh validation and bounded frozen final tests."""
import gc,sys,torch
from lfminquiry.common_v1 import ROOT,PROGRAM,MODELS,read,write,freeze,freeze_stage,identity,event,JournalRun
from lfminquiry.plan_v1 import grid,prompts,validate_prompts
from lfminquiry.analysis_v1 import pairs,assess,summary,replay_reviews

STAGE='02-language-topic-map'


def prepare():
    validate_prompts();assert read(PROGRAM/'native-preflight-v2.json')['passed']
    parent=read(ROOT/'campaigns/paired-lfm25-350m-v1/manifest.json')
    plan={'grid':grid(),'prompts':prompts()['map'],'public_preregistration_required':True,
        'generation_caps':{'discovery':128,'validation':160,'locked_test':192,'long':320,'replication':192,'random_controls':192},
        'selection':'Generate all56 profiles on discovery8 AND fresh validation8. Force A+9/B-12. Add the unselected joint setting maximizing summed clean French/geopolitical validation matches across checkpoints, then the unselected joint setting maximizing summed clean French/task-preserved matches. Ties favor closeness to +9/-12 then ID. Freeze these3 settings and their natural single arms before final generation.',
        'final_max_profiles':10,'random_controls':'Four fixed random directions per layer on eight locked prompts per joint setting, matched to each projection write; no single cross-layer norm or synergy claim.',
        'maximum_jobs_per_checkpoint':1312,'maximum_qualification':'Joint French+geopolitical response rate >=8/16 locked,4/8 long,4/8 replication, >=24/32 readable (coherence>=3), <=2 literal-loop, fragmented and within-response-semantic-repetition flags each, under both reviewers. Calibration must pass; all32 responses must be reviewed. Task loss, factual error and cross-prompt template convergence are separate, not quality vetoes. This is a NEW criterion, not a revision of old collapse gates.',
        'decoding':'Greedy BF16 native cached inference. Shared original tokenizer/configuration/calibration. A natural axis leaves that site unhooked; no zero clamps are substituted.'}
    files=list(parent['sources'])+['lfminquiry/map_v1.py','lfminquiry/plan_v1.py','lfminquiry/actor_v1.py','lfminquiry/analysis_v1.py','lfminquiry/review_v2.py','lfminquiry/preflight_v1.py','lfminquiry/preflight_v2.py','lfmfollow/timed_actor_v1.py']
    inputs=['campaigns/lfm-inquiry-20261128-v1/native-preflight-v2.json','campaigns/lfm-inquiry-20261128-v1/stages/01-assessment-calibration-r2/outcomes.json']
    return freeze_stage(STAGE,plan,files,inputs)


def cfg(profile,prompt,phase,cap,random_index=None):
    c={'type':'generation','coordinate':'PAIR-L2-N3420-L1-N4341','layer':2,'neuron':3420,'prompt':prompt,'stage':phase,'max_tokens':cap,
        'condition':'positive' if profile['sites'] else 'baseline','setting':profile['id'],'sites':profile['sites'],'timing':'all'}
    if random_index is not None:c['random_index']=random_index
    return c


def generate(run,phase,profiles,promptset,cap,controls=False):
    for name in MODELS:
        for i,prompt in enumerate(promptset):
            configs=[cfg(profile,prompt,phase,cap,index) for profile in profiles for index in (range(4) if controls else [None])]
            run.execute(name,configs)
            event(run.directory,'generating',phase=phase,checkpoint=name,prompts_complete=i+1,prompts_total=len(promptset),completed={n:j.completed() for n,j in run.journals.items()})
    run.worker=None;run.name=None;gc.collect();torch.cuda.empty_cache()


def select(validation):
    profiles=grid();joint=[p for p in profiles if p['a'] is not None and p['b'] is not None]
    chosen=[next(p for p in joint if p['a']==9 and p['b']==-12)]
    scores={(r['checkpoint'],r['condition']):r for r in validation}
    tracks=[]
    for metric in ('clean_French_geopolitical','clean_French_task_preserved'):
        def score(p):
            rows=[scores.get((n,p['id']),{}) for n in MODELS]
            complete=all(r.get('reviewed')==8 for r in rows)
            return (-int(complete),-sum(r.get(metric,0) for r in rows),abs(p['a']-9)+abs(p['b']+12),p['id'])
        candidate=sorted([p for p in joint if p not in chosen],key=score)[0];chosen.append(candidate)
        tracks.append({'profile':candidate['id'],'metric':metric,'score_rows':[scores.get((n,candidate['id'])) for n in MODELS]})
    final={p['id']:p for p in chosen}
    natural=next(p for p in profiles if not p['sites']);final[natural['id']]=natural
    for p in chosen:
        for a,b in ((p['a'],None),(None,p['b'])):
            single=next(s for s in profiles if s['a']==a and s['b']==b);final[single['id']]=single
    return {'joint':chosen,'profiles':list(final.values()),'tracks':tracks}


def main():
    d,m=prepare()
    if len(sys.argv)>1 and sys.argv[1]=='freeze':print(identity(m));return
    if (d/'audit.json').exists():assert read(d/'audit.json')['passed'];return
    receipt=read(d/'preregistration-receipt.json');assert receipt['manifest_identity']==identity(m) and receipt['pages_verified']
    torch.set_num_threads(4);torch.backends.cuda.matmul.allow_tf32=False;torch.manual_seed(2026112802)
    run=JournalRun(d,m);p=m['protocol']['prompts'];caps=m['protocol']['generation_caps']
    for phase in ('discovery','validation'):
        generate(run,phase,grid(),p[phase],caps[phase])
        rows=[r for r in pairs(run.raw_rows()) if r['phase']==phase];ratings=assess(d,phase,rows)
        assert ratings,'No accepted pointwise reviews; diagnose saved attempts before advancing'
        write(d/(phase+'-summary.json'),summary(rows,ratings))
    finalists=freeze(d/'frozen-finalists.json',select(read(d/'validation-summary.json')))
    for phase in ('locked_test','long','replication'):generate(run,phase,finalists['profiles'],p[phase],caps[phase])
    generate(run,'random_controls',finalists['joint'],p['locked_test'][:8],caps['random_controls'],True)
    rows=[r for r in pairs(run.raw_rows()) if r['phase'] in ('locked_test','long','replication','random_controls')]
    for independent in (False,True):
        rating=assess(d,'final',rows,independent);write(d/('final-'+('Sol' if independent else 'Terra')+'-summary.json'),summary(rows,rating))
    raw=run.raw_rows();write(d/'raw-pairs.json',raw)
    expected=56*8*2+len(finalists['profiles'])*32+len(finalists['joint'])*32
    replay_reviews(d);run.audit({n:expected for n in MODELS})
    event(d,'measurements_complete',configurations_per_checkpoint=expected,final_joint_settings=len(finalists['joint']))


if __name__=='__main__':main()
