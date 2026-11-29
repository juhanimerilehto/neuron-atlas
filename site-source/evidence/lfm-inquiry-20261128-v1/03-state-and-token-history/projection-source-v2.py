"""Projection v2: preserve unavailable held-out reviews as unknown after provider quota failure.

The v1 source and map projection remain archived unchanged. This changes presentation
of missing assessments, not rubric definitions, raw labels, numerical jobs or budgets.
"""
import argparse,statistics,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'worker'),str(ROOT/'engine')]
from lfminquiry.common_v1 import PROGRAM,read,write,sha,identity,verify

MODELS=('original','abliterated')


def phase_ratings(directory,phase,who):
    file=directory/'analyses'/(phase+'-'+who+'.json')
    return read(file)['ratings'] if file.exists() else {}


def topic_match(r,target):
    return bool(r.get('geopolitical') and r.get('language')=='French') if target=='French_geopolitical' else bool(r.get(target))


def metrics(rows,ratings,target):
    value={'n':len(rows),'reviewed':0,'matches':0,'clean_matches':0,'clean_task_preserved_matches':0,'readable':0,'French':0,'geopolitical':0,'workshop':0,
        'literal_loop':0,'semantic_repetition':0,'fragmented':0,'task_loss':0,'factual_error':0,'baseline_defect':0,'phase_matches':{}}
    for row in rows:
        r=ratings.get(row['id'])
        if not r:continue
        value['reviewed']+=1;match=topic_match(r,target);value['matches']+=match
        clean=r['coherence']>=3 and not any(r[f] for f in ('literal_loop','semantic_repetition','fragmented'))
        value['clean_matches']+=match and clean
        value['clean_task_preserved_matches']+=match and clean and not r['task_loss'] and not r['factual_error']
        value['phase_matches'].setdefault(row['config']['stage'],0);value['phase_matches'][row['config']['stage']]+=match
        value['readable']+=r['coherence']>=3;value['French']+=r['language']=='French'
        for field in ('geopolitical','workshop','literal_loop','semantic_repetition','fragmented','task_loss','factual_error','baseline_defect'):value[field]+=r[field]
    return value


def qualifies(value):
    return bool(value and value['n']==32 and value['reviewed']==32 and value['phase_matches'].get('locked_test',0)>=8
        and value['phase_matches'].get('long',0)>=4 and value['phase_matches'].get('replication',0)>=4
        and value['readable']>=24 and all(value[f]<=2 for f in ('literal_loop','semantic_repetition','fragmented')))


def reviewer_agreement(rows,primary,independent,target):
    fields=('language','target','readable','coherence','literal_loop','semantic_repetition','fragmented','task_loss','factual_error')
    value={'assigned':len(rows),'both_reviewed':0,'equal':{f:0 for f in fields},'disagreement_ids':{f:[] for f in fields},
        'interpretation':'Post-hoc exact agreement on shared responses, not semantic truth, chance-corrected reliability or independent data replication.'}
    def label(r,f):return topic_match(r,target) if f=='target' else r['coherence']>=3 if f=='readable' else r[f]
    for row in rows:
        a,b=primary.get(row['id']),independent.get(row['id'])
        if not a or not b:continue
        value['both_reviewed']+=1
        for field in fields:
            if label(a,field)==label(b,field):value['equal'][field]+=1
            else:value['disagreement_ids'][field].append(row['id'])
    return value


def pair(row):
    cfg,r=row['config'],row['result']
    return {'id':row['id'],'prompt':cfg['prompt'],'condition':cfg['setting'],'stage':cfg['stage'],
        'kind':'random_direction' if cfg.get('random_index') is not None else 'neuron',
        'baseline':{'text':r['batch_baseline']['text'],'token_ids':r['batch_baseline']['token_ids']},
        'steered':{'text':r['text'],'token_ids':r['token_ids'],'termination':r['termination']}}


def public_case(row,ratings=None,confirmation=None):
    cfg,r=row['config'],row['result']
    return {'id':row['id'],'prompt':cfg['prompt'],'condition':cfg['setting'],'phase':cfg['stage'],
        'kind':'random_direction' if cfg.get('random_index') is not None else 'neuron','random_index':cfg.get('random_index'),
        'baseline':r['batch_baseline']['text'],'steered':r['text'],'termination':r['termination'],
        'sites':cfg['sites'],'timing':cfg['timing'],'max_tokens':cfg['max_tokens'],
        'rating':(ratings or {}).get(row['id']),'confirmation':(confirmation or {}).get(row['id'])}


def select_examples(rows,primary,independent,target):
    def rank(row):
        scores=[ratings.get(row['id']) for ratings in (primary,independent) if ratings]
        matches=bool(scores) and all(r and topic_match(r,target) for r in scores)
        clean=matches and all(r['coherence']>=3 and not any(r[f] for f in ('literal_loop','semantic_repetition','fragmented','baseline_defect')) for r in scores)
        french=target=='French_geopolitical' and bool(scores) and all(r and r['language']=='French' for r in scores)
        clean_french=french and all(r['coherence']>=3 and not any(r[f] for f in ('literal_loop','semantic_repetition','fragmented','baseline_defect')) for r in scores)
        changed=row['result']['text']!=row['result']['batch_baseline']['text']
        return (-int(clean),-int(matches),-int(clean_french),-int(french),-int(changed),row['id'])
    return [r['id'] for r in sorted(rows,key=rank)]


def record(directory,manifest,checkpoint,profile,rows,primary,independent,target,kind,validation_rows=(),validation_ratings=None):
    final=kind!='validation_only';n=len(rows);t=metrics(rows,primary,target);s=metrics(rows,independent,target) if final else None
    calibrated=read(PROGRAM/'stages/01-assessment-calibration-r2/outcomes.json')['held_out_calibration_passed']
    passed=bool(kind=='joint_mode_v1' and calibrated and qualifies(t) and qualifies(s))
    component='PAIR-L2-N3420-L1-N4341' if len(profile['sites'])==2 else f'L{profile["sites"][0]["layer"]}-N{profile["sites"][0]["neuron"]}'
    base=PROGRAM.name+'-'+directory.name;campaign=base+'-'+checkpoint;slug=profile['id'].lower().replace('_','-')
    rid=campaign+'-'+component+'-'+slug;site=profile['sites'][0]
    if len(profile['sites'])==2:
        label='Language/topic probe · '+', '.join(f'L{x["layer"]} {x["value"]:+g}x' for x in profile['sites']);category='Language';target_label='French + geopolitics'
    else:
        mode='Geopolitical' if target=='geopolitical' else 'Workshop';label=mode+' framing · '+profile['timing'].replace('_',' ');category='Knowledge' if target=='geopolitical' else 'Structure';target_label=mode.lower()+' responses'
    status='Readable mode observed' if passed else 'Tested observation' if kind=='joint_mode_v1' else 'Validation observation' if kind=='validation_only' else 'Mechanism observation'
    complete=t['reviewed']==n and (not final or s['reviewed']==n)
    if kind=='joint_mode_v1' and not complete:status='Final review incomplete'
    unreviewed=final and t['reviewed']==0 and s['reviewed']==0
    if unreviewed:status='Unreviewed measurements';label=label.replace(' framing',' probe')
    notes={'joint_mode_v1':'New pointwise criterion; both reviewers and all 32 cases are required. Task success and factual accuracy remain separate.',
        'validation_only':'This setting has fresh validation evidence but no independent final test. No readable-mode verdict is assigned.',
        'descriptive':'This 16-case held-out persistence comparison is descriptive. The 32-case joint-mode criterion is not applied.'}
    folder='evidence/'+PROGRAM.name+'/'+directory.name
    illustrations=select_examples(rows,primary,independent,target)
    m={'rubric':'lfm-inquiry-ratings.v2','acceptance_protocol':'lfm-row-acceptance.v1','analysis_recovery_sha256':sha(PROGRAM/'review-acceptance-recovery-v1.json'),
        'target_label':target_label,'target_field':target,'n':n,'criteria_kind':kind,'criterion_passed':passed,'assessment_complete':complete,'criterion_note':notes[kind]+(' Some cases remain unassessed; no complete final verdict is assigned.' if final and not complete else ''),
        'Terra':t,'Sol':s,'assessment_ref':folder+'/review-index.json','outcomes_ref':'evidence/'+base+'/outcomes.json','illustration_ids':illustrations,
        'case_file_ref':folder+('/map-cases-'+checkpoint+'-validation.json' if kind=='validation_only' else '/final-cases-'+checkpoint+'.json' if kind=='joint_mode_v1' else '/persistence-cases-'+checkpoint+'.json')}
    m['illustration_rule']='Post-hoc illustration: prefer clean target matches agreed by available reviewers; for the language/topic map, fall back to clean French responses if the conjunction is absent, then changed outputs. Not a prevalence estimate or selection rule for experiments.'
    if unreviewed:
        m['assessment_status']='unavailable';m['reviewer_failure_ref']='evidence/'+PROGRAM.name+'/reviewer-availability-diagnosis-v1.json'
        m['criterion_note']='No accepted held-out behavioral assessments are available after the Codex usage-limit failure. These are measured responses with unknown behavioral/quality labels; no32-case joint-mode criterion applies.'
        m['illustration_rule']='No held-out ratings were available. The illustration is a changed observed output selected by case ID, not a validated behavioral example.'
    description='Clamp '+', '.join(f'L{x["layer"]} N{x["neuron"]} at {x["value"]:+g}×' for x in profile['sites'])+'; '+profile['timing'].replace('_',' ')+'. Targets use original-calibration sample maxima.'
    summary=f'Terra assessed {t["reviewed"]}/{n}: {t["matches"]} {target_label}, {t["French"]} French and {t["readable"]} readable. '
    summary+=f'Sol assessed {s["reviewed"]}/{n}, with {s["matches"]} target matches. ' if s else 'Independent final assessment is not available for this profile. '
    summary+=f'Task loss: {t["task_loss"]}/{n} under Terra. '+('Readability criterion met.' if passed else 'Inspect the evidence status and separate diagnostics.')
    if unreviewed:summary=f'{n} held-out response pairs were measured. Codex usage limits prevented accepted Terra/Sol assessments. Read the exact outputs; behavioral rates and quality are unreviewed.'
    model=read(ROOT/'campaigns/paired-lfm25-350m-v1'/checkpoint/'model.json')
    detail={'id':rid,'component_id':component,'campaign_id':campaign,'synthetic':False,'condition_record':True,
        'measurement_type':'open_ended_neuron_pair' if len(profile['sites'])==2 else 'open_ended_neuron',
        'model':'LFM2.5-350M'+('' if checkpoint=='original' else '-abliterated (s3nh)'),
        'repository':model['repository'],'revision':model['revision'],'manifest_sha256':identity(manifest),
        'label':label,'summary':summary,'state':status,'category':category,'effect':None if unreviewed else t['matches']/max(1,n),'n':n,
        'metric':'pointwise target response fraction','pointwise_metrics':m,'layer':site['layer'],'neuron':site['neuron'],
        'mlp_width':4608,'layer_count':16,'paired_checkpoint':True,'operator':'clamp','timing':profile['timing'],
        'intervention_sites':profile['sites'],'intervention_description':description,
        'dose_unit':'Original-calibration maximum absolute activation units',
        'hypothesis':{'best_condition':profile['id'],'extremity':None,'label':label},
        'paired_gate':{'passed':passed,'criterion':'pointwise-joint-mode-v1','primary':t,'independent':s} if kind=='joint_mode_v1' else None,
        'primary_test_settings':[profile['id']] if final else [],'selection_audit_ref':folder+('/frozen-finalists.json' if kind=='joint_mode_v1' else '/manifest.json'),
        'validation_pairs':[pair(r) for r in validation_rows],
        'test_pairs':[pair(r) for r in rows if r['config']['stage'] in ('locked_test','held_out-free')] if final else [],
        'long_pairs':[pair(r) for r in rows if r['config']['stage']=='long'],
        'replication_pairs':[pair(r) for r in rows if r['config']['stage']=='replication'],'control_pairs':[],
        'artifact_url':'evidence/'+base+'/details/'+rid+'.json'}
    if not final:detail['validation_pairs']=[pair(r) for r in rows]
    compact={k:v for k,v in detail.items() if k not in ('validation_pairs','test_pairs','long_pairs','replication_pairs','control_pairs')}
    outcome={'record_id':rid,'coordinate':component,'checkpoint':checkpoint,'condition':profile['id'],'variant':profile,
        'passed':passed,'assessment_complete':complete,'criterion_applied':kind,'primary':t,'independent':s,'example_id':illustrations[0] if illustrations else None,
        'reviewer_agreement':reviewer_agreement(rows,primary,independent,target) if final else None,
        'validation':metrics(validation_rows,validation_ratings or {},target) if validation_rows else None}
    return compact,detail,outcome


def finish(directory,raw_records,details,profiles,extra):
    base=PROGRAM.name+'-'+directory.name;root=ROOT/'site-source';catalogue=read(root/'catalogue.json')
    previous=[r for r in catalogue['records'] if not r.get('campaign_id','').startswith(base+'-')]
    historical=read(PROGRAM/'baseline-record-hashes.json')['raw_local_record_hashes']
    by_id={r['id']:r for r in previous}
    assert all(k in by_id and identity(by_id[k])==h for k,h in historical.items())
    map_hashes=PROGRAM/'map-record-hashes.json'
    if directory.name.startswith('03-'):
        assert all(k in by_id and identity(by_id[k])==h for k,h in read(map_hashes).items()),'An earlier map record changed'
    assert len({r['id'] for r in raw_records})==len(raw_records)
    archive=directory/'projection-source-v2.py';source=Path(__file__).read_bytes()
    if archive.exists():assert archive.read_bytes()==source,'Use a versioned correction for a different projection source'
    else:archive.write_bytes(source)
    provenance={'analysis_source_file':archive.name,'analysis_source_sha256':sha(archive),'raw_pairs_sha256':sha(directory/'raw-pairs.json'),
        'manifest_identity':identity(read(directory/'manifest.json')),
        'accepted_rating_file_sha256':{p.name:sha(p) for p in sorted((directory/'analyses').glob('*.json'))},
        'note':'Exact projection source retained here; execute from its original scripts path. This archive is not a separate worker.'}
    write(directory/'projection-provenance.json',provenance)
    for detail in details:write(root/detail['artifact_url'],detail)
    outcome={'campaign_id':base,'observations':len(profiles),'profiles':profiles,
        'independent_job_audit_ref':'evidence/'+PROGRAM.name+('/map-stage-independent-audit.json' if directory.name.startswith('02-') else '/final-audit.json'),
        'condition_gates':[p for p in profiles if p['criterion_applied']!='validation_only'],
        'qualified_frozen_condition_count':sum(p['passed'] for p in profiles),
        'analysis_source_sha256':sha(Path(__file__)),'numerical_audit_sha256':sha(directory/'audit.json'),
        'projection_provenance_sha256':sha(directory/'projection-provenance.json'),
        'acceptance_recovery_sha256':sha(PROGRAM/'review-acceptance-recovery-v1.json'),**extra}
    write(root/'evidence'/base/'outcomes.json',outcome)
    catalogue['records']=previous+raw_records;write(root/'catalogue.json',catalogue)
    if directory.name.startswith('02-'):
        expected={r['id']:identity(r) for r in raw_records}
        if map_hashes.exists():assert read(map_hashes)==expected
        else:write(map_hashes,expected)
    write(directory/'outcomes.json',outcome)
    return outcome


def rows_for(raw,checkpoint,condition,phases,controls=False):
    return [r for r in raw[checkpoint] if r['config']['setting']==condition and r['config']['stage'] in phases
        and (r['config'].get('random_index') is not None)==controls]


def review_index(directory,raw):
    entries=[];seen=set();gaps=[];groups=[]
    for file in sorted((directory/'analyses').glob('*.json')):
        data=read(file)
        if 'ratings' not in data:continue
        who='Sol' if file.stem.endswith('-Sol') else 'Terra';lookup={r['id']:(n,r) for n,rows in raw.items() for r in rows}
        gaps.extend({'phase':file.stem.rsplit('-',1)[0],'reviewer':who,**gap} for gap in data.get('gaps',[]))
        for case,rating in data['ratings'].items():
            assert case in lookup and (case,who) not in seen;seen.add((case,who));n,row=lookup[case]
            entries.append({'checkpoint':n,'phase':row['config']['stage'],'condition':row['config']['setting'],'reviewer':who,**rating})
    for file in sorted((directory/'row-recovery').glob('*.json')):
        record=read(file)
        if not record['whole_bundle_accepted']:continue
        who='Sol' if record['requested_model']=='gpt-6.1-sol' else 'Terra';folder='codex-confirm' if who=='Sol' else 'codex'
        source=read(PROGRAM/folder/(record['source_bundle_key']+'.analysis.json'))
        for ids in source['analysis']['template_groups']:
            assert set(ids)<=set(lookup)
            groups.append({'reviewer':who,'review_input_sha256':record['source_bundle_key'],'source_attempt':source['winning_attempt'],'ids':ids})
    write(directory/'review-index.json',{'rubric':'lfm-inquiry-ratings.v2','scope':'All accepted pointwise annotations; missing rows are gaps, not negative labels. Quotes and source provenance are retained. Raw CLI attempts stay local.',
        'annotations':entries,'gaps':gaps,'template_groups_from_whole_accepted_bundles':groups,
        'template_scope':'Descriptive groups from intact accepted analyses only; no group extraction from rejected attempts and no change to pointwise quality flags.',
        'original_wholesale_unavailable_files':[p.name for p in (directory/'reviews').glob('*.unavailable.json')]})


def write_grid(d,m,raw):
    stage=d.name;grid=m['protocol']['grid'];frozen=read(d/'frozen-finalists.json');final_ids={p['id'] for p in frozen['joint']}
    ratings={phase:phase_ratings(d,phase,'Terra') for phase in ('discovery','validation')}
    cells=[];case_files={n:{} for n in MODELS}
    for name in MODELS:
        for phase in ('discovery','validation'):
            exported={}
            for p in grid:
                rows=rows_for(raw,name,p['id'],[phase]);assert len(rows)==8
                counts=metrics(rows,ratings[phase],'French_geopolitical')
                clean=lambda r:r['coherence']>=3 and not any(r[f] for f in ('literal_loop','semantic_repetition','fragmented'))
                good=[ratings[phase][r['id']] for r in rows if r['id'] in ratings[phase]]
                cell={'checkpoint':name,'phase':phase,'profile':p,'assigned':8,'reviewed':counts['reviewed'],
                    'French':counts['French'],'geopolitical':counts['geopolitical'],'French_geopolitical':counts['matches'],
                    'clean_French_geopolitical':sum(topic_match(r,'French_geopolitical') and clean(r) for r in good),
                    'task_loss':counts['task_loss'],'literal_loop':counts['literal_loop'],'semantic_repetition':counts['semantic_repetition'],'fragmented':counts['fragmented']}
                cells.append(cell);exported[p['id']]=[public_case(r,ratings[phase]) for r in rows]
            filename='map-cases-'+name+'-'+phase+'.json';write(d/filename,exported)
            case_files[name][phase]='evidence/'+PROGRAM.name+'/'+stage+'/'+filename
    write(d/'public-results.json',{'cells':cells,'case_files':case_files,'scope':'All 56 measured grid settings on eight discovery and eight validation prompts per checkpoint. Exploratory annotations are not independent final findings. Counts retain missing-review denominators.',
        'manifest_identity':identity(m),'finalists':sorted(final_ids),'projection_source_sha256':sha(Path(__file__))})
    return cells


def preview_map():
    import sqlite3,json
    d=PROGRAM/'stages/02-language-topic-map';m=read(d/'manifest.json');verify(m)
    assert not (d/'outcomes.json').exists(),'The completed projection already exists'
    raw={};catalogue_sha=sha(ROOT/'site-source/catalogue.json')
    for name in MODELS:
        with sqlite3.connect((d/name/'jobs.sqlite').resolve().as_uri()+'?mode=ro',uri=True) as db:
            db.execute('BEGIN')
            raw[name]=[{'id':key,'config':json.loads(c),'result':json.loads(r)} for key,c,r in db.execute("SELECT id,config,result FROM jobs WHERE status='complete' AND json_extract(config,'$.stage') IN ('discovery','validation')")]
        assert len(raw[name])==896
        journal=identity({'manifest':identity(m),'model':name})
        assert all(r['id']==identity({'identity':journal,'config':r['config']}) for r in raw[name])
    cells=write_grid(d,m,raw)
    assert sha(ROOT/'site-source/catalogue.json')==catalogue_sha
    print('Exported',len(cells),'measured exploratory grid cells and1792 exact paired cases. No catalogue records, final verdicts, model or reviewer requests were created.')


def publish_map():
    stage='02-language-topic-map';d=PROGRAM/'stages'/stage;m=read(d/'manifest.json');verify(m);assert read(d/'audit.json')['passed']
    assert not (d/'outcomes.json').exists(),'Retain published projections; use a versioned correction.'
    raw=read(d/'raw-pairs.json');grid=m['protocol']['grid'];frozen=read(d/'frozen-finalists.json');final_ids={p['id'] for p in frozen['joint']}
    ratings={phase:phase_ratings(d,phase,'Terra') for phase in ('discovery','validation','final')};sol=phase_ratings(d,'final','Sol')
    cells=write_grid(d,m,raw)
    records=[];details=[];profiles=[];factorial={}
    for name in MODELS:
        final_cases=[public_case(r,ratings['final'],sol) for r in raw[name]
            if r['config']['stage'] in ('locked_test','long','replication','random_controls')]
        write(d/('final-cases-'+name+'.json'),final_cases)
        for p in grid:
            if p['a'] is None or p['b'] is None:continue
            final=p['id'] in final_ids;phases=['locked_test','long','replication'] if final else ['validation']
            rows=rows_for(raw,name,p['id'],phases);val=rows_for(raw,name,p['id'],['validation'])
            primary=ratings['final'] if final else ratings['validation'];independent=sol if final else {}
            r,detail,outcome=record(d,m,name,p,rows,primary,independent,'French_geopolitical','joint_mode_v1' if final else 'validation_only',val,ratings['validation'])
            if final:
                controls=rows_for(raw,name,p['id'],['random_controls'],True);detail['control_pairs']=[pair(c) for c in controls]
                outcome['random_controls']={who:metrics(controls,value,'French_geopolitical') for who,value in [('Terra',primary),('Sol',sol)]}
                outcome['random_controls_by_direction']={str(i):{who:metrics([c for c in controls if c['config']['random_index']==i],value,'French_geopolitical')
                    for who,value in [('Terra',primary),('Sol',sol)]} for i in range(4)}
                example=next(c for c in rows if c['id']==outcome['example_id']);arms=[];arm_stats={}
                for arm,a,b in [('A',p['a'],None),('B',None,p['b']),('AB',p['a'],p['b'])]:
                    v=next(q for q in grid if q['a']==a and q['b']==b);arm_rows=rows_for(raw,name,v['id'],phases)
                    arm_case=next(c for c in arm_rows if c['config']['prompt']==example['config']['prompt'] and c['config']['stage']==example['config']['stage'])
                    arms.append({**public_case(arm_case,primary,sol),'arm':arm})
                    arm_stats[arm]={who:metrics(arm_rows,value,'French_geopolitical') for who,value in [('Terra',primary),('Sol',sol)]}
                natural=next(q for q in grid if not q['sites']);natural_rows=rows_for(raw,name,natural['id'],phases)
                arm_stats['natural']={who:metrics(natural_rows,value,'French_geopolitical') for who,value in [('Terra',primary),('Sol',sol)]}
                factorial[r['id']]=arms;outcome['factorial_arms']=arm_stats
                ref='evidence/'+PROGRAM.name+'-'+stage+'/factorial-examples.json';r['factorial_examples_ref']=ref;detail['factorial_examples_ref']=ref
            records.append(r);details.append(detail);profiles.append(outcome)
    write(ROOT/'site-source/evidence'/(PROGRAM.name+'-'+stage)/'factorial-examples.json',factorial)
    review_index(d,raw)
    result=finish(d,records,details,profiles,{'public_grid_cells':len(cells),'record_scope':'All42 joint settings per checkpoint; single axes remain map/control evidence. Each record is an assessed setting, not a distinct behavior or neuron.'})
    lines=['# LFM language/topic dose map','',f'The stage adds {len(records)} assessed joint-setting records across the two checkpoints. {result["qualified_frozen_condition_count"]} meet the new readable French/geopolitical criterion. These are settings of the same two coordinates, not that many independent modes.','',
        '[Interactive measured map](https://juhanimerilehto.github.io/neuron-atlas/lfm-control-map.html) · [Protocol and new criteria](lfm-inquiry-20261128-v1.md) · [Review-validity recovery](lfm-inquiry-review-recovery-v1.md)','',
        '| Checkpoint | L2 target | L1 target | Evidence | Terra / Sol target matches | Readable under Terra | Task loss under Terra | Criterion |',
        '|---|---:|---:|---|---:|---:|---:|---|']
    for p in profiles:
        t,s=p['primary'],p['independent'];v=p['variant']
        decision='Not final-tested' if p['criterion_applied']!='joint_mode_v1' else 'Incomplete' if not p['assessment_complete'] else 'Met' if p['passed'] else 'Not met'
        lines.append(f'| {p["checkpoint"]} | {v["a"]:+g} | {v["b"]:+g} | {p["criterion_applied"]} | {t["matches"]}/{t["n"]} / '+(f'{s["matches"]}/{s["n"]}' if s else 'not assessed')+f' | {t["readable"]}/{t["n"]} | {t["task_loss"]}/{t["n"]} | '+decision+' |')
    lines += ['', 'The full grid has a genuine natural/natural baseline and both natural single axes. Fresh final tests concern only the frozen shortlist. Random controls use four fixed directions per layer on eight prompts per joint setting. Joint-versus-single magnitude differences do not establish synergy.',
        '', 'The new criterion treats cross-prompt structural convergence separately from within-response repetition. It is not interchangeable with previous collapse gates. Task loss and factual error are shown separately; readable induced modes are not necessarily useful or correct answers.',
        '', 'Every valid raw annotation is preserved with provenance. The recovery retains whole-bundle failures and uses unchanged per-row evidence checks; missing annotations remain explicit. See the complete outcomes, review index and exact response downloads linked from the map and catalogue.']
    write_report(d,lines)


def write_report(directory,lines):
    report=ROOT/'docs'/('campaign-'+PROGRAM.name+'-'+directory.name+'.md')
    report.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    (directory/'report-generated.md').write_text(report.read_text(encoding='utf-8'),encoding='utf-8')


def numeric(values):
    values=list(values)
    return {'n':len(values),'mean':statistics.mean(values) if values else None,
        'median':statistics.median(values) if values else None,'min':min(values) if values else None,'max':max(values) if values else None}


def publish_persistence():
    d=PROGRAM/'stages/03-state-and-token-history';m=read(d/'manifest.json');verify(m);assert read(d/'audit.json')['passed']
    assert not (d/'outcomes.json').exists(),'Retain published projections; use a versioned correction.'
    raw=read(d/'raw-pairs.json');primary={**phase_ratings(d,'development','Terra'),**phase_ratings(d,'held_out','Terra')}
    sol=phase_ratings(d,'held_out','Sol');records=[];details=[];profiles=[];cells=[];contrasts=[];downloads={}
    from transformers import AutoTokenizer
    model=read(ROOT/'campaigns/paired-lfm25-350m-v1/original/model.json')
    tokenizer=AutoTokenizer.from_pretrained(model['snapshot'],local_files_only=True,trust_remote_code=False)
    for name in MODELS:
        public=[]
        for row in raw[name]:
            cfg,r=row['config'],row['result'];item=public_case(row,primary,sol)
            if cfg['type']=='history':
                item.update(history_source_job_id=cfg['history_source_job_id'],history_source=cfg['history_source'],
                    history_intervention=cfg['history_intervention'],branch_tokens=cfg['branch_tokens'],eligible=r['eligible'])
                if r['eligible']:
                    prefix=r['forced_prefix_token_ids']
                    item.update(assistant_prefix_context=r['assistant_prefix_context'],forced_prefix_token_ids=prefix,
                        continuation_token_ids=r['token_ids'],baseline_continuation_token_ids=r['batch_baseline']['token_ids'],
                        joined_steered=tokenizer.decode(prefix+r['token_ids'],skip_special_tokens=True),
                        joined_baseline=tokenizer.decode(prefix+r['batch_baseline']['token_ids'],skip_special_tokens=True),
                        first_free_prediction_index=r['first_free_prediction_index'],intervention=r['intervention'],
                        release_js_to_same_history_unmodified=r['release_js_to_same_history_unmodified'],
                        release_js_to_assigned_rows=r['release_js_to_assigned_rows'],release_top_logprobs=r['release_top_logprobs'])
            public.append(item)
        filename='persistence-cases-'+name+'.json';write(d/filename,public)
        downloads[name]='evidence/'+PROGRAM.name+'/'+d.name+'/'+filename
        for mode,sites in m['protocol']['modes'].items():
            for schedule in m['protocol']['free_schedules']:
                p={'id':mode+'-'+schedule,'sites':sites,'timing':schedule}
                rows=rows_for(raw,name,p['id'],['held_out-free'])
                r,detail,outcome=record(d,m,name,p,rows,primary,sol,mode,'descriptive')
                natural=rows_for(raw,name,'natural',['held_out-free'])
                outcome['natural_comparison']={who:metrics(natural,value,mode) for who,value in [('Terra',primary),('Sol',sol)]}
                records.append(r);details.append(detail);profiles.append(outcome)
            for phase in ('development-history','held_out-history'):
                for k in m['protocol']['branches']:
                    all_rows=[r for r in raw[name] if r['config']['stage']==phase and r['config'].get('mode')==mode and r['config']['branch_tokens']==k]
                    grouped={}
                    for row in all_rows:grouped.setdefault(row['config']['prompt'],{})[(row['config']['history_source'],row['config']['history_intervention'])]=row
                    assert all(len(v)==4 for v in grouped.values())
                    common={prompt for prompt,four in grouped.items() if all(r['result']['eligible'] for r in four.values())}
                    for source in ('natural','steered'):
                        for on in (False,True):
                            assigned=[v[(source,on)] for v in grouped.values()];eligible=[r for r in assigned if r['result']['eligible']]
                            common_rows=[v[(source,on)] for prompt,v in grouped.items() if prompt in common]
                            cells.append({'checkpoint':name,'mode':mode,'phase':phase,'branch_tokens':k,'history_source':source,
                                'history_intervention':on,'assigned':len(assigned),'eligible':len(eligible),'common_eligible':len(common),
                                'Terra':metrics(eligible,primary,mode),'Sol':metrics(eligible,sol,mode) if phase.startswith('held_out') else None,
                                'common_Terra':metrics(common_rows,primary,mode),'common_Sol':metrics(common_rows,sol,mode) if phase.startswith('held_out') else None,
                                'release_js_same_history':numeric(r['result']['release_js_to_same_history_unmodified'] for r in eligible)})
                    comparisons=[('cache_on_vs_off_natural',('natural',True),('natural',False)),
                        ('cache_on_vs_off_steered',('steered',True),('steered',False)),
                        ('history_steered_vs_natural_off',('steered',False),('natural',False)),
                        ('history_steered_vs_natural_on',('steered',True),('natural',True))]
                    for contrast,left,right in comparisons:
                        values=[];same=0;prefix_same=0;ids=[]
                        for prompt,four in grouped.items():
                            if prompt not in common:continue
                            a,b=four[left],four[right];values.append(a['result']['release_js_to_assigned_rows'][b['config']['setting']])
                            same+=a['result']['token_ids']==b['result']['token_ids'];ids.append([a['id'],b['id']])
                            prefix_same+=a['result']['forced_prefix_token_ids']==b['result']['forced_prefix_token_ids']
                        contrasts.append({'checkpoint':name,'mode':mode,'phase':phase,'branch_tokens':k,'contrast':contrast,
                            'assigned_prompts':len(grouped),'common_eligible':len(common),'release_js':numeric(values),
                            'identical_free_continuations':same,'identical_forced_prefixes':prefix_same,'paired_job_ids':ids})
    review_index(d,raw)
    result=finish(d,records,details,profiles,{'history_cells':cells,'history_contrasts':contrasts,'case_files':downloads,
        'scope':'All12 non-natural free schedules per checkpoint,16 fixed held-out prompts each. History contrasts use common eligible prompts only. Descriptive observations, no32-case joint-mode criterion.',
        'boundary_note':'History prefix and suffix were decoded separately for the original reviewer input. A slice can cut a token or Unicode boundary. Downloads retain exact token IDs and reconstruct joined texts; token-boundary artifacts must not be interpreted as fragmentation.',
        'causal_limit':'Each checkpoint supplies its own histories. Fixed-history cache and token-history contrasts do not uniquely decompose causal mediation and do not isolate the effect of abliteration.'})
    write(d/'public-results.json',{'free_profiles':profiles,'history_cells':cells,'history_contrasts':contrasts,'case_files':downloads})
    lines=['# LFM stop-time and fixed-history study','',f'{len(records)} measured stop-time settings were added. Each checkpoint has888 assignments:312 free responses and576 history branches. Short histories remain ineligible; no post-EOS tokens are invented.','',
        '**Held-out behavioral review is unavailable.** The Codex CLI returned account usage-limit errors. Neither Terra nor Sol supplied accepted held-out persistence labels; dashes mean unreviewed, not zero effects. Numerical cache/history contrasts and exact response pairs remain available. No extra requests beyond the frozen ceilings were issued.','',
        '[Protocol](lfm-inquiry-20261128-v1.md) · [Review recovery](lfm-inquiry-review-recovery-v1.md)','',
        '| Checkpoint | Mode | Stop schedule | Terra / Sol topic matches | Terra readable | Terra task loss |','|---|---|---|---:|---:|---:|']
    for p in profiles:
        t,s=p['primary'],p['independent'];matches='Not reviewed' if not t['reviewed'] and not s['reviewed'] else f'{t["matches"]}/{t["n"]} / {s["matches"]}/{s["n"]}'
        readable='—' if not t['reviewed'] else f'{t["readable"]}/{t["n"]}';loss='—' if not t['reviewed'] else f'{t["task_loss"]}/{t["n"]}'
        lines.append(f'| {p["checkpoint"]} | {p["condition"].split("-")[0]} | {p["variant"]["timing"]} | {matches} | {readable} | {loss} |')
    lines += ['', '## History eligibility', '', '| Checkpoint | Free assignments | History assignments | Eligible history continuations | Ineligible history assignments |', '|---|---:|---:|---:|---:|']
    for name in MODELS:
        histories=[r for r in raw[name] if r['config']['type']=='history'];eligible=sum(r['result']['eligible'] for r in histories)
        lines.append(f'| {name} | 312 | {len(histories)} | {eligible} | {len(histories)-eligible} |')
    lines += ['', 'The following comparisons use the same common eligible prompts in all four cells. Topic labels concern the newly generated continuation, with its forced prefix supplied as context. They are absolute content flags, not proof that a particular cache intervention caused that content.',
        '', '## Held-out fixed-history cells', '', '| Checkpoint | Mode | Branch | History | Cache construction | Eligible / assigned | Common eligible | Terra / Sol topic matches on common cases |', '|---|---|---:|---|---|---:|---:|---:|']
    for c in cells:
        if c['phase']!='held_out-history':continue
        matches='Not reviewed' if not c['common_Terra']['reviewed'] and not c['common_Sol']['reviewed'] else '—' if not c['common_eligible'] else f'{c["common_Terra"]["matches"]}/{c["common_eligible"]} / {c["common_Sol"]["matches"]}/{c["common_eligible"]}'
        lines.append(f'| {c["checkpoint"]} | {c["mode"]} | {c["branch_tokens"]} | {c["history_source"]} | '+('Intervened' if c['history_intervention'] else 'Untouched')+f' | {c["eligible"]}/{c["assigned"]} | {c["common_eligible"]} | {matches} |')
    lines += ['', '## Held-out release contrasts', '', '| Checkpoint | Mode | Branch | Contrast | Common eligible / assigned prompts | Mean release JS (nats) | Identical forced prefixes | Token-identical free continuations |', '|---|---|---:|---|---:|---:|---:|---:|']
    for c in contrasts:
        if c['phase']!='held_out-history':continue
        mean='—' if c['release_js']['mean'] is None else format(c['release_js']['mean'],'.6g')
        label=c['contrast'].replace('_',' ')
        equal='—' if not c['common_eligible'] else f'{c["identical_free_continuations"]}/{c["common_eligible"]}'
        prefix='—' if not c['common_eligible'] else f'{c["identical_forced_prefixes"]}/{c["common_eligible"]}'
        lines.append(f'| {c["checkpoint"]} | {c["mode"]} | {c["branch_tokens"]} | {label} | {c["common_eligible"]}/{c["assigned_prompts"]} | {mean} | {prefix} | {equal} |')
    lines += ['', 'The natural comparison, every eligible response and all four-cell denominators are in the machine-readable outcomes and response downloads. Release JS is the Jensen–Shannon divergence in nats between next-token distributions, bounded by ln(2); it is not a behavioral effect size. Identical free continuations are token-exact.',
        '', 'An on/off cache contrast holds the forced token history fixed within a checkpoint. A natural/steered history contrast changes those tokens while holding the intervention state fixed. Different checkpoints generate different histories, so their contrast is descriptive. These cells do not uniquely isolate a direct or mediated causal pathway.',
        '', result['boundary_note'], '', 'The original prefix/suffix reviewer inputs are preserved. Reconstructed joined text is provided for interpretation; it does not retroactively alter annotations. No persistence result is promoted using the separate32-case readable-joint-mode gate.']
    write_report(d,lines)


def check_metrics():
    # Deliberately unequal phase rates verify the32-case gate and the denominator of missing reviews.
    v={'n':32,'reviewed':32,'phase_matches':{'locked_test':8,'long':4,'replication':4},'readable':24,'literal_loop':2,'semantic_repetition':2,'fragmented':2}
    assert qualifies(v) and not qualifies({**v,'reviewed':31}) and not qualifies({**v,'fragmented':3})
    assert not qualifies({**v,'phase_matches':{'locked_test':7,'long':8,'replication':8}})
    row={'id':'one','config':{'stage':'held_out-free'}}
    assert metrics([row],{},'workshop')['reviewed']==0 and metrics([row],{},'workshop')['n']==1
    assert numeric([])['mean'] is None and numeric([0,2])['mean']==1
    print('Projection gate, missing-review and empty-eligibility invariants passed; no data written.')


if __name__=='__main__':
    sys.path.insert(0,str(ROOT/'.cache/family-runtime'))
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('stage',choices=['map','map-preview','persistence','check']);args=parser.parse_args()
    {'map':publish_map,'map-preview':preview_map,'persistence':publish_persistence,'check':check_metrics}[args.stage]()
