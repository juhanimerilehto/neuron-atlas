"""Allowlist the prospective plan and derived evidence; exclude raw CLI/human keys."""
from pathlib import Path
import json,shutil,sqlite3
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'campaigns/steering-confirmation-20261129-v1'
def export(release):
    if not (OUT/'manifest.json').exists():return
    (release/'scripts').mkdir(exist_ok=True);(release/'docs').mkdir(exist_ok=True)
    dest=release/'site-source/evidence'/OUT.name;dest.mkdir(parents=True,exist_ok=True)
    for name in ['manifest.json','plan.json','preflight.json','preregistration-receipt.json','status.json','audit.json','outcomes.json','cases.json','catalogue-provenance.json']:
        if (OUT/name).exists():shutil.copyfile(OUT/name,dest/name)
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
    for name in ['run_paper_confirmation.py','launch_paper_confirmation.py','test_paper_confirmation.py','export_confirmation_public.py','check_confirmation_evidence.py']:
        shutil.copyfile(ROOT/'scripts'/name,release/'scripts'/name)
    for p in [ROOT/'docs/paper-steering-carryover-draft.md',ROOT/'docs/steering-confirmation-20261129-v1.md',ROOT/'docs/campaign-steering-confirmation-20261129-v1.md',ROOT/'docs/confirmation-review-recovery-v2.md']:
        if p.exists():shutil.copyfile(p,release/'docs'/p.name)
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
        'human_assessment_status':'awaiting_actual_human_annotations','manifest_ref':f'evidence/{OUT.name}/manifest.json',
        'outcomes_ref':f'evidence/{OUT.name}/outcomes.json' if (OUT/'outcomes.json').exists() else None}
    (release/'site-source/campaign-progress-confirmation.json').write_text(json.dumps(progress,indent=2)+'\n',encoding='utf-8')
