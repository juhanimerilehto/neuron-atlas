"""Allowlist the prospective plan and derived evidence; exclude raw CLI/human keys."""
from pathlib import Path
import json,shutil,sqlite3,hashlib
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'campaigns/steering-confirmation-20261129-v1'
def export(release):
    if not (OUT/'manifest.json').exists():return
    (release/'scripts').mkdir(exist_ok=True);(release/'docs').mkdir(exist_ok=True)
    dest=release/'site-source/evidence'/OUT.name;dest.mkdir(parents=True,exist_ok=True)
    for name in ['manifest.json','plan.json','preflight.json','preregistration-receipt.json','status.json','audit.json','outcomes.json','catalogue-provenance.json','report-statistics.json','independent-completion-audit.json']:
        if (OUT/name).exists():shutil.copyfile(OUT/name,dest/name)
    selection_ref=None
    if (OUT/'cases.json').exists():
        # Public release scope is separate from the frozen scientific study.
        # Retain the complete corpus locally; publish the same first2 plan prompts
        # in every checkpoint/arm, independently of effects or reviewer labels.
        full=json.loads((OUT/'cases.json').read_text(encoding='utf-8'))
        plan=json.loads((OUT/'plan.json').read_text(encoding='utf-8'))
        prompts=[p['text'] for p in plan['prompts'][:2]]
        selected=[r for r in full if r['config']['prompt'] in prompts]
        (dest/'cases.json').write_text(json.dumps(selected,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        selection={'schema':'confirmation-public-selection.v1','campaign':OUT.name,
            'full_study_assignments':len(full),'published_cases':len(selected),'published_prompts':prompts,
            'case_ids':[r['id'] for r in selected],
            'canonical_private_cases_sha256':hashlib.sha256((OUT/'cases.json').read_bytes()).hexdigest(),
            'policy':'Post-study publication subset: first2 frozen plan prompts, all checkpoints and conditions for those prompts, with no selection by effects or labels. Aggregate results use the complete study. The full response corpus remains in the local audit archive.'}
        (dest/'public-selection-v1.json').write_text(json.dumps(selection,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        selection_ref=f'evidence/{OUT.name}/public-selection-v1.json'
    recovery=OUT/'review-recovery-v2'
    if (recovery/'manifest.json').exists():
        recovery_dest=dest/recovery.name;recovery_dest.mkdir(exist_ok=True)
        for name in ['manifest.json','plan.json','status.json','audit.json','preserved-artifacts.json','preserved-job-hashes.json','stop-proof.json','preregistration-receipt.json']:
            if (recovery/name).exists():shutil.copyfile(recovery/name,recovery_dest/name)
        for p in (ROOT/'confirmreview').glob('*.py'):
            (release/'confirmreview').mkdir(exist_ok=True);shutil.copyfile(p,release/'confirmreview'/p.name)
        for name in ['run_confirmation_review_v2.py','launch_confirmation_review_v2.py','test_confirmation_review_v2.py']:
            shutil.copyfile(ROOT/'scripts'/name,release/'scripts'/name)
        for name in ['review-completion-v2-audit.json','numerical-completion-audit.json']:
            if (OUT/name).exists():shutil.copyfile(OUT/name,dest/name)
    for p in (ROOT/'paperconfirm').glob('*.py'):
        (release/'paperconfirm').mkdir(exist_ok=True);shutil.copyfile(p,release/'paperconfirm'/p.name)
    for name in ['run_paper_confirmation.py','launch_paper_confirmation.py','test_paper_confirmation.py','export_confirmation_public.py','check_confirmation_evidence.py','check_confirmation_public_selection_v1.py','summarize_confirmation_results.py']:
        shutil.copyfile(ROOT/'scripts'/name,release/'scripts'/name)
    for p in [ROOT/'docs/paper-steering-carryover-draft.md',ROOT/'docs/steering-confirmation-20261129-v1.md',ROOT/'docs/campaign-steering-confirmation-20261129-v1.md',ROOT/'docs/confirmation-review-recovery-v2.md',ROOT/'docs/confirmation-statistics-20261130-v1.md']:
        if p.exists():shutil.copyfile(p,release/'docs'/p.name)
    analysis=ROOT/'analyses/confirmation-statistics-20261130-v1'
    if (analysis/'statistics.json').exists():
        statistics=json.loads((analysis/'statistics.json').read_text(encoding='utf-8'))
        validation=json.loads((analysis/'validation.json').read_text(encoding='utf-8'))
        assert validation['passed'] and validation['statistics_sha256']==hashlib.sha256((analysis/'statistics.json').read_bytes()).hexdigest()
        assert statistics['retrospective'] and statistics['family_size']==100
        public_analysis=release/'analyses'/analysis.name;public_analysis.mkdir(parents=True,exist_ok=True)
        for name in ['analysis-plan.md','statistics.json','numeric-summaries.json','numeric-reproduction.json','contrasts.csv','validation.json','figure-provenance.json','requirements.txt','preserved-study-audit.json']:
            shutil.copyfile(analysis/name,public_analysis/name)
        for name in ['analyze_confirmation_statistics_v1.py','check_confirmation_statistics_v1.py','reproduce_confirmation_statistics_v1.py','plot_confirmation_statistics_v1.py']:
            shutil.copyfile(ROOT/'scripts'/name,release/'scripts'/name)
        for figure in (analysis/'figures').glob('*.svg'):
            (public_analysis/'figures').mkdir(exist_ok=True)
            shutil.copyfile(figure,public_analysis/'figures'/figure.name)
            (dest/'statistics-v1').mkdir(exist_ok=True)
            shutil.copyfile(figure,dest/'statistics-v1'/figure.name)
    counts={};review={}
    for p in OUT.glob('*/jobs.sqlite'):
        with sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True) as c:counts[p.parent.name]=c.execute("SELECT count(*) FROM jobs WHERE status='complete'").fetchone()[0]
    for who in ['Terra','Sol']:
        f=OUT/'reviews'/who/'status.json'
        if f.exists():review[who]=json.loads(f.read_text(encoding='utf-8'))
        if (recovery/'manifest.json').exists():
            f=recovery/'accepted'/f'{who}.json'
            accepted=json.loads(f.read_text(encoding='utf-8')) if f.exists() else json.loads((recovery/'baseline'/f'{who}.json').read_text(encoding='utf-8'))
            requests=len(list((OUT/'reviews'/who).glob('*.request.json')))+len(list((recovery/'calls'/who).glob('*.request.json')))
            review[who]={'reviewer':who,'accepted':len(accepted),'assigned':3820,'missing':3820-len(accepted),'requests':requests,'ceiling':200,'recovery':'review-recovery-v2'}
    status=json.loads((OUT/'status.json').read_text(encoding='utf-8')) if (OUT/'status.json').exists() else {'stage':'registered'}
    progress={'campaign':OUT.name,'timestamp_utc':datetime.now(timezone.utc).isoformat(),'stage':status['stage'],
        'completed_jobs':sum(counts.values()),'assigned_jobs':4000,'checkpoints':counts,'reviews':review,
        'assessment_complete':json.loads((OUT/('review-completion-v2-audit.json' if (OUT/'review-completion-v2-audit.json').exists() else 'audit.json')).read_text(encoding='utf-8')).get('assessment_complete',False) if (OUT/'review-completion-v2-audit.json').exists() or (OUT/'audit.json').exists() else False,
        'public_selection_ref':selection_ref,'human_assessment_status':'awaiting_actual_human_annotations','manifest_ref':f'evidence/{OUT.name}/manifest.json',
        'outcomes_ref':f'evidence/{OUT.name}/outcomes.json' if (OUT/'outcomes.json').exists() else None}
    (release/'site-source/campaign-progress-confirmation.json').write_text(json.dumps(progress,indent=2)+'\n',encoding='utf-8')
