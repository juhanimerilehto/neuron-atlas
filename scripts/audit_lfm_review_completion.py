"""Independent combined audit of original missing-label pass and literal-citation recovery."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'.cache/family-runtime'),str(ROOT)]
from lfminquiry.common_v1 import read,write,sha,identity
from lfminquiry.review_only_v1 import PASS,MODELS,LIMITS
from lfminquiry import format_recovery_v2 as recovery
from scripts.audit_lfm_review_only import check as check_original


def check():
    original=check_original(False,True)
    assert original['passed'] and not original['partial']
    manifest=recovery.verify();slots=read(recovery.RECOVERY/'dataset.json')
    assert manifest['original_review_manifest_sha256']==sha(PASS/'manifest.json')
    assert read(recovery.RECOVERY/'citation-options.json')==[{'reviewer':s['reviewer'],'case':s['row']['id'],'options':recovery.citation_map(s['row'])} for s in slots]
    unresolved=set()
    for p in read(PASS/'manifest.json')['partitions']:
        value=read(PASS/'analyses'/p['stage']/(p['phase']+'-'+p['reviewer']+'.json'))
        unresolved.update((p['reviewer'],case) for gap in value['gaps'] for case in gap['ids'])
    assert {(s['reviewer'],s['row']['id']) for s in slots}==unresolved
    assert len(slots)==len(unresolved)==original['remaining']
    new={};attempts={w:0 for w in MODELS}
    expected_keys={w:set() for w in MODELS}
    for slot in slots:
        who=slot['reviewer'];case=slot['row']['id'];valid=None
        source=next(r for r in read(PASS/'dataset.json')[slot['partition']] if r['id']==case)
        assert source==slot['row']
        for attempt in (1,2):
            key=recovery.specification(slot,attempt)[-1];folder=recovery.folder(who)
            if not (folder/(key+'.request.json')).exists():continue
            assert attempt>len(recovery.prior_keys(slot))
            attempts[who]+=1;expected_keys[who].add(key)
            assert valid is None,'Already accepted residual slot was requested again'
            try:value=recovery.replay(slot,attempt)
            except Exception:continue
            valid=value
        assert valid is not None,'Recovery has no strictly valid annotation'
        assert len(recovery.prior_keys(slot))+sum((recovery.folder(who)/(recovery.specification(slot,a)[-1]+'.request.json')).exists() for a in (1,2))<=2
        assert read(recovery.RECOVERY/'accepted'/(who+'-'+case+'.json'))==valid
        new[who,case]=valid
    combined_requests={who:original['new_requests'][who]+recovery.prior_used(who)+attempts[who] for who in MODELS}
    for who in MODELS:
        actual={f.name.removesuffix('.request.json') for f in recovery.folder(who).glob('*.request.json')}
        assert actual==expected_keys[who] and combined_requests[who]<=LIMITS[who]
        assert original['new_requests'][who]==manifest['original_requests'][who] and recovery.prior_used(who)==manifest['failed_literal_requests'][who]
    partitions=[]
    for p in read(PASS/'manifest.json')['partitions']:
        before=read(PASS/'analyses'/p['stage']/(p['phase']+'-'+p['reviewer']+'.json'))
        after=read(PASS/'completed-analyses'/p['stage']/(p['phase']+'-'+p['reviewer']+'.json'))
        additions={case:{**v['annotation'],**{k:x for k,x in v.items() if k!='annotation'}} for (who,case),v in new.items() if who==p['reviewer'] and case in p['missing_ids']}
        assert not set(before['ratings'])&set(additions)
        assert after['ratings']=={**before['ratings'],**additions} and not after['gaps']
        assert len(after['ratings'])==p['assigned']
        partitions.append({'partition':p['id'],'retained':p['retained'],'new':p['missing'],'reviewed':p['assigned']})
    completion=read(PASS/'completion-audit.json')
    assert completion['passed'] and completion['assessment_complete'] and completion['missing']==0
    assert completion['new_requests']==combined_requests and completion['new_accepted']==original['accepted_missing_slots']+len(new)==2322
    return {'passed':True,'partial':False,'assessment_complete':True,'remaining':0,'new_requests':combined_requests,
        'new_accepted':2322,'retained_prior_pass':original['accepted_missing_slots'],'literal_citation_recoveries':len(new),
        'original_manifest_sha256':sha(PASS/'manifest.json'),'format_recovery_manifest_sha256':sha(recovery.RECOVERY/'manifest.json'),
        'completion_audit_sha256':sha(PASS/'completion-audit.json'),'generation_jobs':0,'partitions':partitions,
        'checker_sha256':sha(Path(__file__)),
        'scope':'Independent raw-request replay, declared citation-ID expansion and unchanged v2 semantic validation, no accepted-label rerating, exact overlay unions and unchanged 180/170 total request ceilings including the failed literal-enum attempt. No quote repair or new target-model inference.'}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path);args=p.parse_args();value=check()
    if args.output:write(args.output,value)
    print(json.dumps(value,indent=2))
