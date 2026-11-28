"""Export allowlisted inquiry plans, assessments and audits; never raw CLI attempts."""
import json,shutil,sqlite3
from datetime import datetime,timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PROGRAM=ROOT/'campaigns/lfm-inquiry-20261128-v1'


def export(target):
    if not PROGRAM.exists():return
    dest=target/'evidence'/PROGRAM.name;dest.mkdir(parents=True,exist_ok=True)
    for name in ('programme.json','premeasurement-orchestration-v2.json','review-acceptance-recovery-v1.json','review-recovery-preserved-jobs-v1.json','row-acceptance-invariants-v1.json','calibration-origin-diagnostics-v1.json','native-preflight-v1.json','native-preflight-v2.json','plan-invariants-v1.json','final-audit.json','process-exit-verification.json'):
        if (PROGRAM/name).exists():shutil.copyfile(PROGRAM/name,dest/name)
    stages=[];totals={'original':0,'abliterated':0}
    for d in sorted((PROGRAM/'stages').iterdir()):
        if not d.is_dir():continue
        out=dest/d.name;out.mkdir(exist_ok=True)
        status=json.loads((d/'status.json').read_text(encoding='utf-8')) if (d/'status.json').exists() else {'stage':'plan_frozen'}
        counts={}
        for model in totals:
            db=d/model/'jobs.sqlite';count=0
            if db.exists():
                with sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True) as c:count=c.execute("SELECT count(*) FROM jobs WHERE status='complete'").fetchone()[0]
            counts[model]=count;totals[model]+=count
        for name in ('manifest.json','dataset.json','outcomes.json','audit.json','preregistration-receipt.json','frozen-finalists.json',
            'discovery-summary.json','validation-summary.json','final-Terra-summary.json','final-Sol-summary.json','public-results.json','review-index.json','projection-source-v1.py','projection-provenance.json'):
            if (d/name).exists():shutil.copyfile(d/name,out/name)
        for file in d.glob('map-cases-*.json'):shutil.copyfile(file,out/file.name)
        for pattern in ('final-cases-*.json','persistence-cases-*.json'):
            for file in d.glob(pattern):shutil.copyfile(file,out/file.name)
        stages.append({'id':d.name,'status':status,'counts':counts})
    diagnostic=PROGRAM/'diagnostics/premeasurement-preflight-01'
    if diagnostic.exists():
        out=dest/'diagnostics/premeasurement-preflight-01';out.mkdir(parents=True,exist_ok=True)
        for name in ('failure.json','recovery.json','actor_v1.py','preflight_v1.py'):shutil.copyfile(diagnostic/name,out/name)
    for name in ('review-granularity-diagnosis-v1.json','review-granularity-validation-v2.json','review-granularity-process-stop.json','review-granularity-interrupted-requests.json'):
        source=PROGRAM/'diagnostics'/name
        if source.exists():
            out=dest/'diagnostics';out.mkdir(exist_ok=True);shutil.copyfile(source,out/name)
    prototype=PROGRAM/'diagnostics/row-acceptance-prototype-source/row_acceptance_v1.py'
    if prototype.exists():
        out=dest/'diagnostics/row-acceptance-prototype-source';out.mkdir(exist_ok=True);shutil.copyfile(prototype,out/prototype.name)
    progress={'programme':PROGRAM.name,'timestamp_utc':datetime.now(timezone.utc).isoformat(),'stages':stages,'configurations':totals,
        'review_requests':{who:{'used':len(list((PROGRAM/folder).glob('*.attempt-*.request.json'))),'limit':limit}
            for who,folder,limit in [('Terra','codex',300),('Sol','codex-confirm',160)]},
        'programme_status':json.loads((PROGRAM/'status.json').read_text(encoding='utf-8')) if (PROGRAM/'status.json').exists() else {},
        'scope':'Three focused studies; calibration has two retained rounds. Synthetic examples are never catalogue findings. Counts include ineligible history assignments, which are not generated responses.'}
    (target/'campaign-progress-lfm-inquiry.json').write_text(json.dumps(progress,ensure_ascii=False)+'\n',encoding='utf-8')
    for doc in (ROOT/'docs').glob('*lfm-inquiry*.md'):
        (target.parent/'docs').mkdir(exist_ok=True);shutil.copyfile(doc,target.parent/'docs'/doc.name)
    for source in (ROOT/'site-source/evidence').glob(PROGRAM.name+'-*/*.json'):
        out=target/'evidence'/source.parent.name/source.name;out.parent.mkdir(exist_ok=True);shutil.copyfile(source,out)
