"""Versioned projection: same frozen formulas, completed first-valid recovery overlays."""
import copy,json,random,shutil
from collections import defaultdict
import numpy as np
from paperconfirm.common import ROOT,OUT,read,write,identity,digest,rows

def clean(r):return r['coherence']>=3 and not any(r[k] for k in ['literal_loop','semantic_repetition','fragmented'])
def hit(r,mode):return r['language']=='Chinese' if mode=='Chinese' else bool(r[mode])
def counts(group,ratings):
    rr=[ratings[r['id']]['rating'] for r in group if r['id'] in ratings]
    mode=group[0]['config']['mode']
    return {'n':len(group),'reviewed':len(rr),'matches':None if mode=='natural' else sum(hit(v,mode) for v in rr),
        'clean_matches':None if mode=='natural' else sum(hit(v,mode) and clean(v) for v in rr),
        'readable':sum(v['coherence']>=3 for v in rr),**{k:sum(v[k] for v in rr) for k in ['literal_loop','semantic_repetition','fragmented','task_loss','factual_error','baseline_defect']}}
def publish():
    audit=read(OUT/'review-completion-v2-audit.json');assert audit['passed']
    data=rows();ratings={w:read(OUT/'review-recovery-v2/accepted'/f'{w}.json') for w in ['Terra','Sol']}
    groups=defaultdict(list)
    for r in data:
        c=r['config'];groups[(r['checkpoint'],c['mode'],c['type'],c['setting'],c.get('sample_seed'))].append(r)
    profiles=[]
    for (cp,mode,kind,setting,seed),group in sorted(groups.items(),key=lambda x:str(x[0])):
        eligible=[r for r in group if r['result'].get('eligible',True)]
        profiles.append({'checkpoint':cp,'mode':mode,'kind':kind,'setting':setting,'sample_seed':seed,'assigned':len(group),'eligible':len(eligible),
            'ids':[r['id'] for r in group],**{w:counts(eligible,ratings[w]) if eligible else {'n':0,'reviewed':0} for w in ratings}})
    primary=[];rng=np.random.default_rng(2911)
    index={(r['checkpoint'],r['config']['mode'],r['config']['prompt'],r['config']['setting']):r for r in data if r['config']['type']=='history'}
    for cp in sorted({r['checkpoint'] for r in data}):
        for mode in sorted({r['config']['mode'] for r in data if r['checkpoint']==cp and r['config']['mode']!='natural'}):
            for comparator in ['off','random0','random1']:
                pairs=[]
                for r in data:
                    c=r['config']
                    if r['checkpoint']!=cp or c['setting']!=f'{mode}-k8-natural-coordinate':continue
                    b=index[(cp,mode,c['prompt'],f'{mode}-k8-natural-{comparator}')]
                    if r['result'].get('eligible') and b['result'].get('eligible'):pairs.append((r,b))
                stats={}
                for who,labels in ratings.items():
                    shared=[(a,b) for a,b in pairs if a['id'] in labels and b['id'] in labels]
                    diffs=np.array([int(hit(labels[a['id']]['rating'],mode) and clean(labels[a['id']]['rating']))-int(hit(labels[b['id']]['rating'],mode) and clean(labels[b['id']]['rating'])) for a,b in shared])
                    interval=np.quantile(diffs[rng.integers(len(diffs),size=(2000,len(diffs)))].mean(1),[.025,.975]).tolist() if len(diffs) else None
                    stats[who]={'reviewed_pairs':len(shared),'eligible_pairs':len(pairs),'coordinate_clean':sum(hit(labels[a['id']]['rating'],mode) and clean(labels[a['id']]['rating']) for a,b in shared),
                        'comparison_clean':sum(hit(labels[b['id']]['rating'],mode) and clean(labels[b['id']]['rating']) for a,b in shared),'clean_difference':float(diffs.mean()) if len(diffs) else None,'unadjusted_prompt_bootstrap_95':interval}
                primary.append({'checkpoint':cp,'mode':mode,'comparator':comparator,**stats})
    outcome={'campaign':OUT.name,'assessment_complete':audit['assessment_complete'],'profiles':profiles,'primary_k8_natural_history':primary,
        'scope':'Prospectively fixed finite-set descriptive comparisons. Paired intervals resample unique prompts within each cohort, not repeated branches. Unadjusted intervals across multiple cohorts; no significance gate. Human assessment pending.',
        'audit':audit}
    write(OUT/'outcomes.json',outcome)
    public_cases=[{'id':r['id'],'checkpoint':r['checkpoint'],'config':r['config'],'result':r['result'],
        'ratings':{w:labels.get(r['id']) for w,labels in ratings.items()}} for r in data]
    write(OUT/'cases.json',public_cases)
    human_pack(public_cases)
    # Publication is separate from this derived projection; never rewrite earlier catalogue evidence.
    catalogue_path=ROOT/'site-source/catalogue.json';before=read(catalogue_path)
    archive=OUT/'previous-catalogue.json'
    if not archive.exists():
        assert digest(catalogue_path)==read(OUT/'manifest.json')['prior_catalogue_sha256'];shutil.copyfile(catalogue_path,archive)
    else:before=read(archive)
    additions=[]
    for p in profiles:
        if p['kind']!='generation' or p['sample_seed'] or p['mode']=='natural':continue
        cp,mode=p['checkpoint'],p['mode'];family='LFM2.5-350M' if cp.startswith('lfm') else 'Qwen3-0.6B'
        layer,neuron=(2,3420) if mode=='geopolitical' else (3,2589) if mode=='workshop' else (0,262)
        edited=cp.endswith('abliterated')
        # Reuse the raw schema, never old observations or old labels for new evidence.
        template=next(r for r in before['records'] if r['layer']==layer and r['neuron']==neuron and family in r['model'] and ('abliterated' in r['model'].lower())==edited)
        detail={k:copy.deepcopy(template[k]) for k in ['model','repository','revision','synthetic','layer','neuron','mlp_width','layer_count','category','paired_checkpoint','dose_unit'] if k in template}
        rid=f'{OUT.name}-{cp}-{p["setting"].replace("_","-")}';campaign=f'{OUT.name}-{cp}'
        selected=[r for r in data if r['id'] in p['ids'] and r['result'].get('eligible',True)]
        metric={'criteria_kind':'prospective_confirmation_v1','assessment_complete':audit['assessment_complete'],'n':p['assigned'],
            'target_label':mode+' content','Terra':p['Terra'],'Sol':p['Sol'],
            'outcomes_ref':f'evidence/{OUT.name}/outcomes.json','case_file_ref':f'evidence/{OUT.name}/cases.json',
            'assessment_ref':f'evidence/{OUT.name}/cases.json','note':'Fresh fixed prompts; annotations are model judgments. Sampling and history conditions are separate in the complete results. No permanent edit or human validation claim.'}
        for r in [detail]:
            r.update(id=rid,campaign_id=campaign,component_id=f'L{layer}-N{neuron}',artifact_url=f'evidence/{campaign}/{rid}.json',
                label=f'{mode.capitalize()} · {p["setting"].split("-")[-1]}',state='Assessed confirmation observation' if audit['assessment_complete'] else 'Confirmation assessment incomplete',
                summary=f'Fresh-prompt confirmation at the frozen setting. Exact schedule, quality flags and controls are in the complete results.',
                pointwise_metrics=metric,measurement_type='prospective_free_generation',timing=p['setting'].removeprefix(mode+'-'),
                condition_record=False,manifest_sha256=identity(read(OUT/'manifest.json')),effect=p['Terra'].get('matches',0)/p['assigned'] if audit['assessment_complete'] else None,n=p['assigned'],
                paired_gate=None,validation=None,primary_test_settings=[p['setting']],selection_audit_ref=f'evidence/{OUT.name}/manifest.json',
                metric='pointwise target response fraction',intervention_sites=selected[0]['config']['sites'],operator='clamp',
                intervention_description=f'Clamp L{layer} N{neuron} with schedule '+p['setting']+'. Original-calibration maximum absolute activation units.')
            r['hypothesis']={'best_condition':p['setting'],'label':r['label'],'extremity':None}
            for k in ['confirmation','validation_hits','score_axes','random_control_exceedance','additional_frozen_settings','long_pairs','replication_pairs','control_pairs']:
                r.pop(k,None)
            r['validation_pairs']=[]
            r['test_pairs']=[{'id':x['id'],'prompt':x['config']['prompt'],'condition':p['setting'],'kind':'neuron',
                'baseline':x['result']['batch_baseline'],'steered':{'text':x['result']['text'],'token_ids':x['result']['token_ids'],'termination':x['result']['termination']}} for x in selected]
        write(ROOT/'site-source'/detail['artifact_url'],detail)
        # Keep the complete raw record shape expected by the established explorer/exporter.
        record={k:v for k,v in detail.items() if k not in ['test_pairs','validation_pairs','long_pairs','replication_pairs','control_pairs']}
        additions.append(record)
    assert len(additions)==24
    write(catalogue_path,{**before,'records':before['records']+additions})
    write(OUT/'catalogue-provenance.json',{'previous_catalogue_sha256':digest(archive),'prior_records_preserved':len(before['records']),
        'new_record_ids':[r['id'] for r in additions],'new_records':len(additions),'publisher_sha256':digest(__file__)})
    sync()

def human_pack(cases):
    buckets=defaultdict(list)
    for r in cases:
        if not r['result'].get('eligible',True):continue
        labels=[r['ratings'][w]['rating'] for w in ['Terra','Sol'] if r['ratings'][w]]
        disagreement=len(labels)==2 and any(labels[0][k]!=labels[1][k] for k in ['language','geopolitical','workshop','coherence','semantic_repetition','task_loss'])
        arm='random' if r['config'].get('random_index') is not None else 'natural' if r['config']['condition']=='baseline' else 'intervened'
        quality='degraded' if any(not clean(x) for x in labels) else 'readable'
        buckets[(r['checkpoint'],arm,quality,disagreement)].append(r)
    rng=random.Random(2911)
    for group in buckets.values():rng.shuffle(group)
    selected=[]
    while len(selected)<220 and any(buckets.values()):
        for key in sorted(buckets):
            if buckets[key] and len(selected)<220:selected.append(buckets[key].pop())
    originals=selected[:];selected+=rng.sample(originals,min(20,len(originals)));rng.shuffle(selected)
    blinded=[];key=[]
    for i,r in enumerate(selected):
        hid=f'H{i:03}';v=r['result']
        blinded.append({'id':hid,'prompt':r['config']['prompt'],'assistant_prefix_context':v.get('assistant_prefix_context',''),
            'baseline':v['batch_baseline']['text'],'response':v['text'],'termination':v['termination'],'human_ratings':None})
        key.append({'blinded_id':hid,'case_id':r['id'],'checkpoint':r['checkpoint'],'setting':r['config']['setting']})
    write(OUT/'human-audit/blinded-pack.json',{'status':'awaiting_actual_human_annotations','selection':'220 stratified unique cases plus20 hidden duplicates; deliberately balanced and disagreement-enriched, not a population-accuracy sample.','cases':blinded})
    write(OUT/'human-audit/private-key.json',key)

def sync():
    dest=ROOT/'site-source/evidence'/OUT.name;dest.mkdir(parents=True,exist_ok=True)
    for filename in ['manifest.json','plan.json','preflight.json','status.json','review-completion-v2-audit.json','outcomes.json','cases.json','catalogue-provenance.json','preregistration-receipt.json']:
        if (OUT/filename).exists():shutil.copyfile(OUT/filename,dest/filename)
