"""Register recovery only after stopping and independently preserving the original run."""
from datetime import datetime,timezone
from collections import Counter
from confirmreview.common import ROOT,PROGRAM,OUT,read,write,identity,sha,job_hashes,event
from confirmreview.codec import legacy_accept,INSTRUCTION,schema
from paperconfirm.review import eligible_rows
from paperconfirm.common import verify as verify_original

def main():
    assert not (OUT/'manifest.json').exists(),'Recovery already frozen'
    verify_original();OUT.mkdir(exist_ok=True)
    from confirmreview.common import raw_rows
    rows=eligible_rows(raw_rows());assert len(rows)==3820
    write(OUT/'dataset.json',rows)
    originals={};presentations={}
    for who in ['Terra','Sol']:
        folder=PROGRAM/'reviews'/who;stored=read(folder/'accepted.json');accepted={};counts=Counter()
        requests=sorted(folder.glob('*.request.json'),key=lambda p:read(p)['started_utc'])
        for request in requests:
            spec=read(request);counts.update(r['id'] for r in spec['source'])
            try:valid=legacy_accept(folder,request.name.removesuffix('.request.json'))
            except Exception:continue
            assert not set(valid)&set(accepted);accepted.update(valid)
        assert all(accepted[k]==v for k,v in stored.items()),'Original accepted row changed'
        originals[who]={'requests':len(requests),'stored_accepted':len(stored),'replayed_accepted':len(accepted)}
        presentations[who]=dict(counts)
        write(OUT/'baseline'/f'{who}.json',accepted)
    write(OUT/'original-presentations.json',presentations)
    write(OUT/'preserved-job-hashes.json',job_hashes())
    preserved={p.relative_to(ROOT).as_posix():sha(p) for p in (PROGRAM/'reviews').rglob('*') if p.is_file()}
    write(OUT/'preserved-artifacts.json',preserved)
    stopped=read(ROOT/'.cache/confirmation-review-recovery-stop-proof.json')
    write(OUT/'stop-proof.json',[{k:v for k,v in p.items() if k!='CommandLine'} for p in stopped])
    sources=list((ROOT/'confirmreview').glob('*.py'))+[ROOT/'scripts/run_confirmation_review_v2.py',ROOT/'scripts/launch_confirmation_review_v2.py',ROOT/'scripts/test_confirmation_review_v2.py']
    inputs=[OUT/'dataset.json',OUT/'original-presentations.json',OUT/'preserved-job-hashes.json',OUT/'preserved-artifacts.json',OUT/'stop-proof.json',OUT/'baseline/Terra.json',OUT/'baseline/Sol.json',PROGRAM/'numerical-completion-audit.json',ROOT/'.cache/confirmation-before-review-recovery-audit.json']
    plan={'recovery':OUT.name,'registered_utc':datetime.now(timezone.utc).isoformat(),'original_manifest_identity':identity(read(PROGRAM/'manifest.json')),
      'reason':'Three 720-second Sol timeouts among completed requests, interspersed with valid replies. Original captured-output transport loses timeout event streams. Stop proof and all earlier artifacts retained. No provider quota or auth error is inferred from timeout alone.',
      'models':{'Terra':'gpt-6.1-terra','Sol':'gpt-6.1-sol'},'reasoning_effort':'medium','backend_revision':None,
      'semantic_schema':'paper-confirmation-ratings.v1','transport_schema':'confirmation-compact.v2',
      'codec':'i/l/c/f/q/r/o/why expand deterministically to original id/language/coherence/nine explicit ordered booleans/evidence_quote/semantic_repetition_evidence/other_effect/reason. f has exactly9 required booleans; no omitted/defaulted axes. No semantic value or source quote is repaired. Same original v3 validator applies after expansion.',
      'batches':'First one availability batch of8 missing real cases per reviewer. Then24-row batches,8-row residuals and single cited residuals. Never request an already accepted row. At most3 presentations per case/reviewer across BOTH original and recovery versions.',
      'original_requests_and_labels':originals,'combined_request_ceilings':{'Terra':200,'Sol':200},'new_numerical_jobs':0,
      'transport':'Stream raw stdout/events and stderr to files while each request runs, preserving timeout evidence.720s request deadline. Stop further launches on quota/auth errors, failed availability, or2 consecutive whole-request failures. Row-level evidence failures remain missing and unrelated valid rows survive.',
      'preservation':'All4000 numerical assignments, sources/models/calibration, prompts, labels, case IDs and earlier raw attempts remain unchanged. Baseline overlays are read-only; old accepted files are never overwritten. Completed old replies with valid execution evidence are replayed without a new request.',
      'analysis':'Same prospective selections and descriptive statistics. Versioned projection uses merged first-valid annotations. Changed bundle size/wire representation can affect model judgments; disclose mixed assessment context and unresolved reviewer backend versions. Human review remains pending.',
      'preregistration_required':True,'projection_parent_sha256':sha(ROOT/'paperconfirm/publish.py'),'input_files':{p.relative_to(ROOT).as_posix():sha(p) for p in inputs}}
    write(OUT/'plan.json',plan)
    manifest={'recovery':OUT.name,'original_manifest_identity':plan['original_manifest_identity'],'plan_identity':identity(plan),
      'sources':{p.relative_to(ROOT).as_posix():sha(p) for p in sources},'inputs':{p.relative_to(ROOT).as_posix():sha(p) for p in inputs+[OUT/'plan.json']},
      'instruction_sha256':__import__('hashlib').sha256(INSTRUCTION.encode()).hexdigest(),'schemas':{str(cited):identity(schema(cited)) for cited in [False,True]}}
    write(OUT/'manifest.json',manifest);event('review_recovery_registered',preserved_accepted=originals,new_numerical_jobs=0)
    print(identity(manifest),flush=True)
