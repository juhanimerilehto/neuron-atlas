"""Stop-time and fixed-history contrasts in geopolitical and workshop modes."""
import gc,sys,torch
from lfminquiry.common_v1 import ROOT,PROGRAM,MODELS,read,write,freeze_stage,identity,event,JournalRun
from lfminquiry.plan_v1 import prompts,site,validate_prompts
from lfminquiry.analysis_v1 import pairs,assess,replay_reviews

STAGE='03-state-and-token-history'
MODES={'geopolitical':[site(2,3420,9.)],'workshop':[site(3,2589,15.)]}


def prepare():
    validate_prompts();assert read(PROGRAM/'native-preflight-v2.json')['passed']
    parent=read(ROOT/'campaigns/paired-lfm25-350m-v1/manifest.json')
    plan={'modes':MODES,'prompts':prompts()['persistence'],'public_preregistration_required':True,
        'free_schedules':['all','prompt','until_8','until_16','until_32','pulse_16'],
        'branches':[8,16,32],'history_sources':['natural','steered'],'history_intervention':[False,True],
        'free_cap':192,'release_continuation_cap':96,'maximum_jobs_per_checkpoint':888,
        'history_bank':'Within each checkpoint/prompt, use the recorded natural and mode-all free-generation histories. No cross-checkpoint shared-history equivalence is claimed.',
        'release_clock':'Prediction0 is the last prompt position. Force k saved assistant tokens. Intervene during prompt and predictions0..k-1, then turn the intervention off BEFORE predictionk. k>=8. Release predictions use a native cache built through the assigned history. An unmodified same-history execution is the paired anchor.',
        'short_histories':'Never force an EOS or fabricate tokens past it. Ineligible assignments remain counted. Four-cell comparisons use only prompts where both source histories are eligible; per-cell eligible denominators are also reported.',
        'primary_contrasts':'For each checkpoint/mode/k/history, compare on-versus-off cache construction with identical forced tokens. Separately compare natural/steered histories at each intervention state. Save release JS, top12 logprobs, free continuations and exact prefixes. These contrasts do not uniquely decompose direct/indirect causal effects.',
        'analysis':'Terra reads all eligible development/held cases; Sol independently reads held cases. Model annotations use the frozen pointwise rubric and explicit assistant-prefix context. Language/topic/readability/task loss remain separate. All stop-time and branch assignments are fixed, with no held-out selection.'}
    files=list(parent['sources'])+['lfminquiry/persistence_v1.py','lfminquiry/plan_v1.py','lfminquiry/actor_v1.py','lfminquiry/analysis_v1.py','lfminquiry/review_v2.py','lfminquiry/preflight_v1.py','lfminquiry/preflight_v2.py','lfmfollow/timed_actor_v1.py']
    inputs=['campaigns/lfm-inquiry-20261128-v1/native-preflight-v2.json','campaigns/lfm-inquiry-20261128-v1/stages/01-assessment-calibration-r2/outcomes.json']
    return freeze_stage(STAGE,plan,files,inputs)


def basecfg(prompt,stage,setting,sites,timing,cap):
    return {'type':'generation','coordinate':'LFM-persistence','layer':sites[0]['layer'] if sites else 2,
        'neuron':sites[0]['neuron'] if sites else 3420,'condition':'positive' if sites else 'baseline',
        'setting':setting,'sites':sites,'timing':timing,'prompt':prompt,'stage':stage,'max_tokens':cap}


def release_model(run):
    run.worker=None;run.name=None;gc.collect();torch.cuda.empty_cache()


def main():
    d,m=prepare()
    if len(sys.argv)>1 and sys.argv[1]=='freeze':print(identity(m));return
    if (d/'audit.json').exists():assert read(d/'audit.json')['passed'];return
    receipt=read(d/'preregistration-receipt.json');assert receipt['manifest_identity']==identity(m) and receipt['pages_verified']
    torch.set_num_threads(4);torch.backends.cuda.matmul.allow_tf32=False;torch.manual_seed(2026112803)
    run=JournalRun(d,m)
    for phase,promptset in m['protocol']['prompts'].items():
        for name in MODELS:
            for index,prompt in enumerate(promptset):
                configs=[basecfg(prompt,phase+'-free','natural',[],'all',192)]
                configs += [basecfg(prompt,phase+'-free',mode+'-'+schedule,sites,schedule,192)
                    for mode,sites in MODES.items() for schedule in m['protocol']['free_schedules']]
                run.execute(name,configs)
                event(d,'generating_free',partition=phase,checkpoint=name,prompts_complete=index+1,prompts_total=len(promptset),completed={n:j.completed() for n,j in run.journals.items()})
        release_model(run)
        raw=run.raw_rows()
        for name in MODELS:
            bank={(r['config']['prompt'],r['config']['setting']):r for r in raw[name] if r['config']['stage']==phase+'-free'}
            for index,prompt in enumerate(promptset):
                for mode,sites in MODES.items():
                    for branch in (8,16,32):
                        configs=[]
                        for source in ('natural','steered'):
                            origin=bank[(prompt,'natural' if source=='natural' else mode+'-all')]
                            for on in (False,True):
                                setting=f'{mode}-k{branch}-{source}-'+('on' if on else 'off')
                                c=basecfg(prompt,phase+'-history',setting,sites,'until_'+str(branch),96)
                                c.update(type='history',condition='positive' if on else 'baseline',branch_tokens=branch,
                                    history_token_ids=origin['result']['token_ids'],history_source_job_id=origin['id'],
                                    mode=mode,history_source=source,history_intervention=on)
                                configs.append(c)
                        run.execute(name,configs)
                event(d,'generating_history',partition=phase,checkpoint=name,prompts_complete=index+1,prompts_total=len(promptset),completed={n:j.completed() for n,j in run.journals.items()})
        release_model(run)
        rows=[r for r in pairs(run.raw_rows()) if r['phase'].startswith(phase+'-')]
        assess(d,phase,rows)
        if phase=='held_out':assess(d,phase,rows,True)
    write(d/'raw-pairs.json',run.raw_rows());replay_reviews(d);run.audit({n:888 for n in MODELS})
    event(d,'measurements_complete',configurations_per_checkpoint=888)


if __name__=='__main__':main()
