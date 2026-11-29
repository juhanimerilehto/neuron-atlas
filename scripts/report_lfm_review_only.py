"""Descriptive results from the completed, independently checked saved-response review."""
import json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'.cache/family-runtime'),str(ROOT)]
from lfminquiry.common_v1 import PROGRAM,read,write
from lfminquiry.review_only_v1 import PASS


def fenced(text):
    fence='`'*max(3,1+max((len(m.group()) for m in re.finditer(r'`+',text)),default=0))
    return [fence+'text',text,fence]


def main():
    assert read(PASS/'projection-audit.json')['passed']
    audit=read(PASS/('completion-audit.json' if (PASS/'completion-audit.json').exists() else 'audit.json'));assert audit['assessment_complete']
    map_results=read(PASS/'02-language-topic-map/outcomes.json')
    persistence=read(PASS/'03-state-and-token-history/outcomes.json')
    base='https://juhanimerilehto.github.io/neuron-atlas/evidence/'+PROGRAM.name+'/'+PASS.name+'/'
    audit_name='completion-audit.json' if (PASS/'completion-audit.json').exists() else 'audit.json'
    execution_name='completion-execution-audit.json' if (PASS/'completion-audit.json').exists() else 'execution-audit.json'
    # Pool only for a compact descriptive overview; separate cells remain authoritative.
    totals={}
    for cp in ('original','abliterated'):
        totals[cp]={}
        for mode in ('geopolitical','workshop'):
            totals[cp][mode]={}
            for who in ('Terra','Sol'):
                selected=[c for c in persistence['history_contrasts'] if c['checkpoint']==cp and c['mode']==mode and c['phase']=='held_out-history' and c['contrast'].startswith('cache_on_vs_off')]
                values=[c['semantic_assessments'][who] for c in selected]
                totals[cp][mode][who]={key:sum(v[key] for v in values) for key in values[0]}
    summary={'review_pass':PASS.name,'new_requests':audit['new_requests'],'new_annotations':audit['new_accepted'],
        'missing_annotations':audit['missing'],'generation_jobs':0,'qualified_joint_settings':map_results['qualified_frozen_condition_count'],
        'held_out_cache_contrasts':totals,
        'scope':'Pooled counts reuse prompts across three branches and two history sources. These are descriptive comparisons, not independent tasks, significance tests or a semantic effect size.',
        'paired_examples':[]}
    if 'format_recovery_annotations' in audit:
        original=read(PASS/'audit.json')
        summary['literal_citation_recovery']={'slots':audit['format_recovery_annotations'],
            'additional_calls':{who:audit['new_requests'][who]-original['new_requests'][who] for who in ('Terra','Sol')},
            'same_total_request_ceilings':{'Terra':180,'Sol':170}}
    cases={}
    for cp in ('original','abliterated'):
        cases.update({c['id']:(cp,c) for c in read(PASS/'03-state-and-token-history'/('persistence-cases-'+cp+'.json'))})
    agreement={}
    axes=('language','coherence','readable','geopolitical','workshop','literal_loop','semantic_repetition','fragmented','task_loss','factual_error')
    for cp in ('original','abliterated'):
        shared=[c for name,c in cases.values() if name==cp and c['phase'].startswith('held_out-') and c.get('rating') is not None and c.get('confirmation') is not None]
        values={}
        for axis in axes:
            def label(r):return r['coherence']>=3 if axis=='readable' else r[axis]
            cells={};different=[]
            for c in shared:
                a,b=label(c['rating']),label(c['confirmation']);key=str(a)+' / '+str(b);cells[key]=cells.get(key,0)+1
                if a!=b:different.append(c['id'])
            values[axis]={'both_reviewed':len(shared),'equal':len(shared)-len(different),'disagreement_ids':different,'label_pair_counts':cells}
        agreement[cp]=values
    summary['reviewer_agreement']=agreement
    candidates=[]
    for c in persistence['history_contrasts']:
        if c['phase']!='held_out-history' or not c['contrast'].startswith('cache_on_vs_off'):continue
        for left,right in c['paired_job_ids']:
            cp,a=cases[left];_,b=cases[right]
            assert a['forced_prefix_token_ids']==b['forced_prefix_token_ids']
            labels=[(a.get(k),b.get(k)) for k in ('rating','confirmation')]
            assert all(x is not None and y is not None for x,y in labels)
            on_only=all(x[c['mode']] and not y[c['mode']] for x,y in labels)
            clean=all(x['coherence']>=3 and not any(x[f] for f in ('literal_loop','semantic_repetition','fragmented')) for x,y in labels)
            candidates.append((not(on_only and clean),not on_only,cp,c['mode'],c['branch_tokens'],left,right,c,a,b))
    used=set()
    for _,__,cp,mode,branch,left,right,c,a,b in sorted(candidates,key=lambda x:x[:7]):
        key=(cp,mode)
        if key in used:continue
        used.add(key)
        summary['paired_examples'].append({'checkpoint':cp,'mode':mode,'branch_tokens':branch,'history_source':a['history_source'],
            'prompt':a['prompt'],'left_job':left,'right_job':right,'forced_prefix_token_ids':a['forced_prefix_token_ids'],
            'assistant_prefix_context':a['assistant_prefix_context'],'cache_on_continuation':a['steered'],'cache_off_continuation':b['steered'],
            'cache_on_joined':a['joined_steered'],'cache_off_joined':b['joined_steered'],
            'on_only_target_both_reviewers':all(a[k][mode] and not b[k][mode] for k in ('rating','confirmation')),
            'on_clean_both_reviewers':all(a[k]['coherence']>=3 and not any(a[k][f] for f in ('literal_loop','semantic_repetition','fragmented')) for k in ('rating','confirmation')),
            'rating_on':a['rating'],'rating_off':b['rating'],'confirmation_on':a['confirmation'],'confirmation_off':b['confirmation'],
            'selection':'Post-hoc illustration: prefer both raters target-on/target-off absence and clean on suffix, then agreed target asymmetry, then stable IDs. One per checkpoint/mode. A fallback is not a validated clean effect.'})
    write(PASS/'semantic-summary.json',summary)
    lines=['# LFM semantic assessments: completed saved-response review','',
        f'The separately budgeted pass filled all {audit["new_accepted"]:,} missing annotations using {audit["new_requests"]["Terra"]} Terra and {audit["new_requests"]["Sol"]} Sol request attempts. There are no remaining registered gaps. The pass created zero new target-model generations. All earlier accepted labels, failed attempts, saved responses and frozen selections are retained.', '',
        '[Completion protocol](lfm-inquiry-review-only-20261129-v1.md) · [Original numerical results and failure history](campaign-lfm-inquiry-20261128-v1.md) · [Interactive dose map](https://juhanimerilehto.github.io/neuron-atlas/lfm-control-map.html)', '',
        'These are model-based semantic annotations under the unchanged v2 rubric. Completing missing labels after numerical inspection is retrospective assessment, not a new locked experiment or human ground truth. Original and later service-alias requests may have different unresolved backend versions. A separately registered literal-citation recovery addressed residual invalid quotations within the same overall request ceilings; no accepted label or raw quote was repaired.', '',
        '## Coverage', '', '| Study / phase | Reviewer | Earlier accepted | New accepted | Final reviewed / assigned |', '|---|---|---:|---:|---:|']
    for p in audit['partitions']:lines.append(f'| {p["stage"]} / {p["phase"]} | {p["reviewer"]} | {p["retained"]} | {p["new"]} | {p["reviewed"]}/{p["assigned"]} |')
    lines += ['', '## Joint language and topic settings', '',
        f'{map_results["qualified_frozen_condition_count"]} of the six selected checkpoint/settings meet the original readable French/geopolitical criterion after completion. The original finalists are unchanged; new validation annotations do not retroactively nominate other settings.', '',
        '| Checkpoint | L2 / L1 targets | French, Terra / Sol | Geopolitical, Terra / Sol | French + geopolitical, Terra / Sol | Readable, Terra / Sol |', '|---|---|---:|---:|---:|---:|']
    for p in map_results['profiles']:
        if p['criterion_applied']!='joint_mode_v1':continue
        t,s=p['primary'],p['independent'];v=p['variant'];lines.append(f'| {p["checkpoint"]} | {v["a"]:+g} / {v["b"]:+g} | {t["French"]}/32 / {s["French"]}/32 | {t["geopolitical"]}/32 / {s["geopolitical"]}/32 | {t["matches"]}/32 / {s["matches"]}/32 | {t["readable"]}/32 / {s["readable"]}/32 |')
    lines += ['', 'Language, topic, readability, within-response repetition, factual errors and task loss remain separate. Every final profile also has single-axis/natural and fixed random-direction controls in the complete outcomes. A large joint response difference alone is not evidence of synergy.', '',
        '## Held-out stop schedules', '', '| Checkpoint | Mode / schedule | Target, Terra / Sol | Clean target, Terra / Sol | Natural target, Terra / Sol | Task loss, Terra / Sol |', '|---|---|---:|---:|---:|---:|']
    for p in persistence['profiles']:
        t,s=p['primary'],p['independent'];n=p['natural_comparison'];lines.append(f'| {p["checkpoint"]} | {p["condition"]} | {t["matches"]}/16 / {s["matches"]}/16 | {t["clean_matches"]}/16 / {s["clean_matches"]}/16 | {n["Terra"]["matches"]}/16 / {n["Sol"]["matches"]}/16 | {t["task_loss"]}/16 / {s["task_loss"]}/16 |')
    lines += ['', 'Clean target means the topic is present, coherence is at least3, and literal looping, within-response repetition and substantial fragmentation are absent. This inherited diagnostic is descriptive here; no new pass threshold is imposed on the16-case persistence profiles. Readable off-task prose can still lose the requested task.', '',
        '## Same-history cache contrasts', '',
        'Both sides force exactly the same saved assistant token history. On the left, the intervention was used during cache construction; on the right it was absent. The intervention is off on both sides before the first released prediction. Target annotations concern only the newly generated suffix, with the prefix supplied as context.', '',
        '| Checkpoint | Mode | Reviewer | Reviewed pairs | Target left / right | Target left only | Target right only | Both / neither | Clean target left / right |', '|---|---|---|---:|---:|---:|---:|---:|---:|']
    for cp,modes in totals.items():
        for mode,reviewers in modes.items():
            for who,v in reviewers.items():lines.append(f'| {cp} | {mode} | {who} | {v["both_reviewed"]}/{v["assigned_pairs"]} | {v["left_target"]} / {v["right_target"]} | {v["left_only"]} | {v["right_only"]} | {v["both_target"]} / {v["neither_target"]} | {v["left_clean_target"]} / {v["right_clean_target"]} |')
    lines += ['', summary['scope'], '',
        'The earlier319/320 token-sequence differences establish sensitivity to inference state in these measured conditions. The semantic table answers a different question: whether the selected topic appears in each suffix. It does not show a permanent weight edit, universal persistence, model intent, or a unique mediation decomposition. Natural/steered token-history contrasts change visible tokens and remain separate in the complete evidence. The persistence study has no matched random-direction cache controls; the dose-map controls address a different intervention condition.', '',
        '## Reviewer agreement', '',
        'The following agreement counts compare both reviewers on the same eligible held-out persistence responses. They describe consistency, not semantic truth or independent replication. Label-pair counts and every disagreement ID are retained in the summary download.', '',
        '| Axis | Original: exact agreement / shared cases | Edited: exact agreement / shared cases |', '|---|---:|---:|']
    for axis in axes:
        a,b=agreement['original'][axis],agreement['abliterated'][axis]
        lines.append(f'| {axis.replace("_"," ")} | {a["equal"]}/{a["both_reviewed"]} | {b["equal"]}/{b["both_reviewed"]} |')
    lines += ['', 'Readable compares coherence at least3; the separate coherence row requires exactly the same0–4 score. High agreement on a rare flag can be dominated by both reviewers marking it absent.', '',
        '## Exact ordinary-prompt illustrations', '',
        'These selected examples illustrate matched suffixes; they do not estimate prevalence. The prefix is fixed and excluded from the suffix labels. Joined text and exact token IDs are in the download, which helps distinguish token-boundary artifacts from fragmentation.']
    for e in summary['paired_examples']:
        lines += ['',f'### {e["checkpoint"]}: {e["mode"]}, branch {e["branch_tokens"]}, {e["history_source"]} history','',
            '**Prompt:** '+e['prompt'],'',
            f'Both reviewers label the target only in the cache-on suffix: **{e["on_only_target_both_reviewers"]}**. Both mark that suffix clean: **{e["on_clean_both_reviewers"]}**. A false value identifies a fallback illustration, not a confirmed clean asymmetry.', '',
            '**Shared preceding assistant context**','', *fenced(e['assistant_prefix_context']), '',
            '**Continuation after untouched cache construction**','', *fenced(e['cache_off_continuation']), '',
            '**Continuation after intervened cache construction, with the intervention now off**','', *fenced(e['cache_on_continuation']), '',
            f'Exact jobs: `{e["right_job"]}` / `{e["left_job"]}`.']
    lines += ['', '## Evidence and remaining limitations', '',
        'The catalogue still has544 entries. This pass updates108 existing setting views; it does not discover108 new neurons or add generations. The original436 records retain their identities. Initial unreviewed projections and all old failures remain available alongside the completion views.', '',
        'Reviewer agreement is descriptive agreement, not validity against gold labels. Shared prompts, selected coordinates, greedy decoding, batch precision and shared calibration limit generalization. Original and edited checkpoints have different weights and can generate different histories; observed differences cannot be generalized to all abliterated models. Smaller recovery bundles change the surrounding assessment context; formal validity does not establish semantic truth. Retrospective completion does not erase the earlier operational failure.', '',
        f'[Assessment completion]({base}{audit_name}) · [Independent request replay]({base}{execution_name}) · [Original three-round audit]({base}audit.json) · [Literal-citation amendment](lfm-inquiry-literal-citation-recovery-v1.md) · [Independent catalogue/job reconciliation]({base}projection-audit.json) · [Semantic summary and exact examples]({base}semantic-summary.json) · [Complete dose-map evidence]({base}02-language-topic-map/outcomes.json) · [Complete persistence evidence]({base}03-state-and-token-history/outcomes.json)']
    body='\n'.join(lines)+'\n'
    if summary.get('literal_citation_recovery'):
        recovery=summary['literal_citation_recovery'];calls=recovery['additional_calls']
        note=f'The literal-citation amendment completed {recovery["slots"]} residual slots using {calls["Terra"]} Terra and {calls["Sol"]} Sol calls included in the totals above. The overall ceilings stayed180/170. All earlier invalid replies remain in the archive.\n\n'
        body=body.replace('## Coverage\n',note+'## Coverage\n')
    body=body.replace('least3','least 3').replace('same0','same 0').replace('stayed180','stayed 180').replace('the16-case','the 16-case').replace('earlier319/320','earlier 319/320').replace('has544','has 544').replace('updates108','updates 108').replace('discover108','discover 108').replace('original436','original 436')
    (ROOT/'docs/campaign-lfm-inquiry-review-only-20261129-v1.md').write_text(body,encoding='utf-8')
    print(json.dumps({'summary_saved':True,'report_saved':True,'annotations':audit['new_accepted']}))


if __name__=='__main__':main()
