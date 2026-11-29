"""Export allowlisted inquiry plans, assessments and audits; never raw CLI attempts."""
import hashlib,json,shutil,sqlite3
from datetime import datetime,timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PROGRAM=ROOT/'campaigns/lfm-inquiry-20261128-v1'


def export(target):
    if not PROGRAM.exists():return
    dest=target/'evidence'/PROGRAM.name;dest.mkdir(parents=True,exist_ok=True)
    review_pass=PROGRAM/'review-only-20261129-v1'
    if (review_pass/'manifest.json').exists():
        public_pass=dest/review_pass.name;public_pass.mkdir(exist_ok=True)
        for name in ('manifest.json','retained-input-hashes.json','status.json','coverage.json','audit.json','preregistration-receipt.json',
                     'projection-provenance.json','catalogue-record-hashes.json','projection-audit.json','projection-source-v1.py','semantic-summary.json','analysis-plan-v1.json','execution-audit.json','completion-audit.json','completion-execution-audit.json','coverage-completed.json'):
            if (review_pass/name).exists():shutil.copyfile(review_pass/name,public_pass/name)
        for stage in ('02-language-topic-map','03-state-and-token-history'):
            derived=review_pass/stage
            if derived.exists():
                public_stage=public_pass/stage;public_stage.mkdir(exist_ok=True)
                for file in derived.glob('*.json'):shutil.copyfile(file,public_stage/file.name)
        for recovery_name in ('format-recovery-v1','format-recovery-v2'):
            recovery=review_pass/recovery_name
            if (recovery/'manifest.json').exists():
                public_recovery=public_pass/recovery.name;public_recovery.mkdir(exist_ok=True)
                for name in ('manifest.json','citation-options.json','status.json','audit.json','preregistration-receipt.json','preserved-format-v1-hashes.json'):
                    if (recovery/name).exists():shutil.copyfile(recovery/name,public_recovery/name)
    calibration=ROOT/'campaigns/paired-lfm25-350m-v1/original/calibration.json'
    edited=ROOT/'campaigns/paired-lfm25-350m-v1/abliterated/calibration.json'
    assert calibration.read_bytes()==edited.read_bytes(),'Shared calibration assumption changed'
    expected=json.loads((PROGRAM/'stages/02-language-topic-map/manifest.json').read_text(encoding='utf-8'))['calibration_sha256']
    digest=hashlib.sha256(calibration.read_bytes()).hexdigest();assert all(h==digest for h in expected.values())
    shutil.copyfile(calibration,dest/'shared-calibration.json')
    for name in ('cache-anchor-conformance-v1.json','release-readiness.json','programme.json','premeasurement-orchestration-v2.json','review-acceptance-recovery-v1.json','review-recovery-preserved-jobs-v1.json','row-acceptance-invariants-v1.json','calibration-origin-diagnostics-v1.json','reviewer-availability-diagnosis-v1.json','projection-availability-amendment-v2.json','map-record-hashes.json','native-preflight-v1.json','native-preflight-v2.json','plan-invariants-v1.json','grid-preview-independent-audit.json','grid-preview-projection-audit.json','map-stage-independent-audit.json','projection-audit-map.json','projection-audit-final.json','final-audit.json','process-exit-verification.json'):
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
            'discovery-summary.json','validation-summary.json','final-Terra-summary.json','final-Sol-summary.json','public-results.json','review-index.json','projection-source-v1.py','projection-source-v2.py','projection-provenance.json'):
            if (d/name).exists():shutil.copyfile(d/name,out/name)
        for file in d.glob('map-cases-*.json'):shutil.copyfile(file,out/file.name)
        for pattern in ('final-cases-*.json','persistence-cases-*.json'):
            for file in d.glob(pattern):shutil.copyfile(file,out/file.name)
        if d.name.startswith('01-'):
            reviews=[]
            for file in sorted((d/'reviews').glob('*.json')):
                if file.name.endswith('.unavailable.json'):continue
                value=json.loads(file.read_text(encoding='utf-8'))
                reviews.append({'source_file':file.name,'source_record_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),
                    **{k:value[k] for k in ('input_sha256','requested_model','winning_attempt','analysis')}})
            assert len(reviews)==12
            (out/'review-index.json').write_text(json.dumps({'scope':'Accepted calibration annotations and quoted evidence only; CLI metadata and raw execution logs remain local. Synthetic anchors/backgrounds are identified in dataset.json and are never catalogue findings.',
                'reviews':reviews},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        coverage={}
        for file in sorted((d/'analyses').glob('*.json')):
            value=json.loads(file.read_text(encoding='utf-8'))
            if 'ratings' in value:coverage[file.stem]={'accepted':len(value['ratings']),'missing':sum(len(g['ids']) for g in value.get('gaps',[]))}
        if d.name.startswith('03-') and all(coverage.get('held_out-'+who,{}).get('accepted')==0 for who in ('Terra','Sol')):
            status={**status,'assessment_status':'held_out_review_unavailable'}
        elif any(v['missing'] for v in coverage.values()):status={**status,'assessment_status':'partial'}
        if (review_pass/'projection-audit.json').exists() and read_pass(review_pass/'projection-audit.json')['passed']:
            overlay=review_pass/('completed-analyses' if (review_pass/'completion-audit.json').exists() else 'analyses')/d.name
            if overlay.exists():
                coverage={}
                for file in sorted(overlay.glob('*.json')):
                    value=read_pass(file);coverage[file.stem]={'accepted':len(value['ratings']),'missing':sum(len(g['ids']) for g in value.get('gaps',[]))}
                status={**status,'assessment_status':'complete','stage':'assessments_complete','review_completion_pass':review_pass.name}
        stages.append({'id':d.name,'status':status,'counts':counts,'assessment_coverage':coverage})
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
    if (review_pass/'manifest.json').exists():
        base='evidence/'+PROGRAM.name+'/'+review_pass.name
        completion={'pass':review_pass.name,'status':read_pass(review_pass/'status.json'),
                    'manifest_ref':base+'/manifest.json','new_request_limits':read_pass(review_pass/'manifest.json')['limits'],
                    'report_url':'https://github.com/juhanimerilehto/neuron-atlas/blob/main/docs/campaign-lfm-inquiry-review-only-20261129-v1.md'}
        if (review_pass/'completion-audit.json').exists():
            recovery_name=read_pass(review_pass/'completion-audit.json').get('format_recovery','format-recovery-v1')
            completion['status']=read_pass(review_pass/recovery_name/'status.json')
            completion['original_three_round_status_ref']=base+'/status.json'
            completion['format_recovery_manifest_ref']=base+'/'+recovery_name+'/manifest.json'
        coverage_file=review_pass/('coverage-completed.json' if (review_pass/'coverage-completed.json').exists() else 'coverage.json')
        if coverage_file.exists():completion['coverage']=read_pass(coverage_file)
        if (review_pass/'projection-audit.json').exists() and read_pass(review_pass/'projection-audit.json')['passed']:
            audit_name='completion-audit.json' if (review_pass/'completion-audit.json').exists() else 'audit.json'
            completion.update(complete=True,audit_ref=base+'/'+audit_name,projection_audit_ref=base+'/projection-audit.json',
                map_results_ref=base+'/02-language-topic-map/public-results.json',persistence_results_ref=base+'/03-state-and-token-history/public-results.json')
        progress['review_completion']=completion
    (target/'campaign-progress-lfm-inquiry.json').write_text(json.dumps(progress,ensure_ascii=False)+'\n',encoding='utf-8')
    for doc in (ROOT/'docs').glob('*lfm-inquiry*.md'):
        (target.parent/'docs').mkdir(exist_ok=True);shutil.copyfile(doc,target.parent/'docs'/doc.name)
    for source in (ROOT/'site-source/evidence').glob(PROGRAM.name+'-*/*.json'):
        out=target/'evidence'/source.parent.name/source.name;out.parent.mkdir(exist_ok=True);shutil.copyfile(source,out)


def read_pass(path):
    return json.loads(path.read_text(encoding='utf-8'))
