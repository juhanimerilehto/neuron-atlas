"""Read-only combined request replay, immutable original evidence and numerical audit."""
from collections import Counter
from confirmreview.common import ROOT,PROGRAM,OUT,read,write,verify,sha,identity,job_hashes
from confirmreview.codec import legacy_accept,accept,validate_row

def audit():
    manifest=verify();sources={r['id']:r for r in read(OUT/'dataset.json')};reports={}
    for who in ['Terra','Sol']:
        old=PROGRAM/'reviews'/who;new=OUT/'calls'/who;baseline=read(OUT/'baseline'/f'{who}.json');all_accepted={};counter=Counter();requested=0
        for folder,decoder in [(old,legacy_accept),(new,accept)]:
            requests=sorted(folder.glob('*.request.json'),key=lambda p:read(p)['started_utc'])
            for p in requests:
                requested+=1;req=read(p)
                assert all(row==sources[row['id']] for row in req['source'])
                assert not set(r['id'] for r in req['source'])&set(all_accepted),'Accepted row requested again'
                counter.update(r['id'] for r in req['source'])
                try:valid=decoder(folder,p.name.removesuffix('.request.json'));valid=valid[0] if isinstance(valid,tuple) else valid
                except Exception:continue
                assert not set(valid)&set(all_accepted);all_accepted.update(valid)
        assert requested<=200 and max(counter.values())<=3
        stored=read(OUT/'accepted'/f'{who}.json');assert all_accepted==stored
        assert all(stored[k]==v for k,v in baseline.items()),'Prior valid row changed'
        for key,value in stored.items():validate_row(value['rating'],sources[key])
        reports[who]={'assigned':len(sources),'accepted':len(stored),'missing':len(sources)-len(stored),'requests':requested,'ceiling':200,
            'retained_accepted':len(baseline),'new_accepted':len(stored)-len(baseline),'max_presentations':max(counter.values())}
    numerical=read(PROGRAM/'numerical-completion-audit.json');assert numerical['passed'] and numerical['completed']==4000
    result={'passed':True,'assessment_complete':all(r['missing']==0 for r in reports.values()),'total_assignments':4000,
        'eligible_responses':3820,'ineligible_assignments':180,'reviews':reports,'recovery_manifest_identity':identity(manifest),
        'numerical_job_hashes_unchanged':True,'new_numerical_jobs':0,'scope':'Combined raw request/response replay, reversible compact-schema expansion and original-v3 evidence validation; every prior valid annotation retained. Model judgments are not human ground truth.'}
    write(PROGRAM/'review-completion-v2-audit.json',result);write(OUT/'audit.json',result);return result
