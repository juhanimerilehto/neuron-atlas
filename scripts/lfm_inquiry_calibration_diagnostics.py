"""Post-hoc origin-stratified calibration diagnostics; no requests or gate changes."""
import itertools,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lfminquiry.common_v1 import PROGRAM,read,write,identity,sha


def main():
    fields=('language','literal_loop','fragmented','semantic_repetition','task_loss','baseline_defect','coherence')
    result={'analysis':'Post-hoc descriptive stratification, not a new criterion or recalibration.',
        'source_sha256':sha(Path(__file__)),'rounds':{}}
    lines=['# Calibration diagnostics by evidence origin','',
        'This post-hoc breakdown separates eight author-written synthetic anchors from eight historical model outputs in each panel. The registered criterion used all sixteen targets together. No threshold, rubric, verdict or subsequent selection is changed. Context unanimity measures consistency, not semantic accuracy.','',
        '| Round | Held-out reviewer | Evidence origin | Targets | Language unanimous | Literal-loop unanimous | Fragmentation unanimous | Within-response repetition unanimous | Exact coherence unanimous |',
        '|---|---|---|---:|---:|---:|---:|---:|---:|']
    for stage in ('01-assessment-calibration','01-assessment-calibration-r2'):
        d=PROGRAM/'stages'/stage;data=read(d/'dataset.json');round_result={}
        for part,panel in data.items():
            contexts=[p['context'] for p in panel['panels']];by_who={}
            for who in ('Terra','Sol'):
                by_context={context:{r['id']:r for r in read(d/'reviews'/(part+'-'+who+'-'+context+'.json'))['analysis']['rows']} for context in contexts}
                summaries={};targets=[]
                for target in panel['targets']:
                    ratings=[by_context[context][identity({'partition':part,'context':context,'source_id':target['id']})] for context in contexts]
                    s=summaries.setdefault(target['origin'],{'targets':0,'unanimous':{f:0 for f in fields},
                        'pairwise_equal':{f:0 for f in fields},'pairwise_total':0})
                    s['targets']+=1;s['pairwise_total']+=3
                    for f in fields:
                        s['unanimous'][f]+=len({r[f] for r in ratings})==1
                        s['pairwise_equal'][f]+=sum(a[f]==b[f] for a,b in itertools.combinations(ratings,2))
                    targets.append({'source_id':target['id'],'origin':target['origin'],
                        'labels_by_context':{context:{f:r[f] for f in fields} for context,r in zip(contexts,ratings)}})
                by_who[who]={'by_origin':summaries,'targets':targets}
                if part=='held_out':
                    for origin,s in summaries.items():
                        u=s['unanimous'];n=s['targets'];lines.append(f'| {"1" if stage.endswith("calibration") else "2"} | {who} | {origin} | {n} | '+ ' | '.join(f'{u[f]}/{n}' for f in ('language','literal_loop','fragmented','semantic_repetition','coherence'))+' |')
            round_result[part]=by_who
            for who in by_who:
                registered=read(d/'outcomes.json')['summaries'][part][who]
                assert all(sum(s['unanimous'][f] for s in by_who[who]['by_origin'].values())==registered['unanimous_targets'][f] for f in fields)
        result['rounds'][stage]=round_result
    write(PROGRAM/'calibration-origin-diagnostics-v1.json',result)
    lines += ['', 'A combined panel can hide weaker consistency on model-generated examples. The small historical subset is selected from one earlier coordinate/mode, so it is not a representative sample of all forthcoming responses. The machine-readable diagnostic includes every target’s labels in all three contexts and exact pairwise agreement counts.',
        '', 'The synthetic anchors have author-defined language and literal-loop labels only. Agreement on coherence, repetition or task loss is not gold-label accuracy. A human review of disputed and representative outputs remains an appropriate further validity check. This analysis issues no new model requests and does not retroactively change the passed second-round criterion.']
    (ROOT/'docs/lfm-inquiry-calibration-diagnostics.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print('\n'.join(lines))


if __name__=='__main__':main()
