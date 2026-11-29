"""Read-only request replay independent of the completion worker's mutable acceptance writer."""
import argparse,hashlib,json,sys
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'.cache/family-runtime'),str(ROOT)]
from lfminquiry.common_v1 import read,write,sha,identity,PROGRAM
from lfminquiry.review_only_v1 import PASS,MODELS,LIMITS,verify_inputs
from lfminquiry import row_acceptance_v1 as strict,review_v2


def check(partial=False,allow_unresolved=False):
    m=verify_inputs(catalogue=False);dataset=read(PASS/'dataset.json')
    sources={};expected={}
    for p in m['partitions']:
        assert identity(dataset[p['id']])==p['input_rows_sha256']
        for row in dataset[p['id']]:
            slot=(p['reviewer'],row['id']);assert slot not in sources
            sources[slot]=row;expected[slot]=p
    accepted={};attempts=Counter();requests={};pending=[];rejections=[]
    for who,model in MODELS.items():
        folder=PASS/('codex' if who=='Terra' else 'codex-confirm')
        files=list(folder.glob('*.attempt-*.request.json'));requests[who]=len(files)
        assert requests[who]<=LIMITS[who]
        files.sort(key=lambda f:(read(f)['started_utc'],f.name))
        for file in files:
            assert file.name.endswith('.attempt-1.request.json')
            key=file.name.removesuffix('.attempt-1.request.json');request=read(file)
            bundle=read(folder/(key+'.bundle.json'));wire,mapping=review_v2.transport.compact(bundle)
            assert strict.key_for(bundle,model)==key
            assert request['requested_model']==model and request['reasoning_effort']=='medium'
            assert request['pass_manifest_sha256']==sha(PASS/'manifest.json')
            prompt=review_v2.INSTRUCTION+'\nEVIDENCE:\n'+json.dumps(wire,ensure_ascii=False)
            assert request['prompt_sha256']==hashlib.sha256(prompt.encode()).hexdigest()
            assert read(folder/(key+'.schema.json'))==review_v2.schema()
            assert read(folder/(key+'.wire.json'))==wire and read(folder/(key+'.reference-map.json'))==mapping
            assert '--ignore-user-config' in request['command'] and '--ephemeral' in request['command']
            assert request['command'][request['command'].index('--sandbox')+1]=='read-only'
            assert request['command'][request['command'].index('--model')+1]==model
            assert len({r['id'] for r in bundle['rows']})==len(bundle['rows'])
            for row in bundle['rows']:
                slot=(who,row['id']);assert slot in expected and row==sources[slot]
                assert slot not in accepted,'An accepted label was submitted for another judgment'
                attempts[slot]+=1;assert attempts[slot]<=3
            recordfile=PASS/'accepted-bundles'/(key+'.json')
            if not recordfile.exists():
                assert partial,'Request has no completed acceptance record';pending.append({'reviewer':who,'key':key});continue
            record=read(recordfile);valid={};response_hash=None
            event_file=folder/(key+'.attempt-1.events.jsonl')
            if event_file.exists():
                events=[json.loads(line) for line in event_file.read_text(encoding='utf-8').splitlines() if line.startswith('{')]
                item_types={e['item']['type'] for e in events if isinstance(e.get('item'),dict)}
                assert item_types<={'agent_message','reasoning'},'Unrecognized or tool-bearing execution item: '+str(item_types)
            try:
                raw,response=strict.execution(folder,key,1)
            except Exception as error:
                assert not record['accepted_rows']
                rejections.append({'reviewer':who,'key':key,'kind':'execution_or_envelope_unavailable','error_type':type(error).__name__})
            else:
                valid,rejected=strict.valid_rows(raw,wire,mapping);response_hash=sha(response)
                if rejected or len(valid)<len(bundle['rows']):
                    rejections.append({'reviewer':who,'key':key,'kind':'incomplete_or_invalid_rows','invalid_rows':len(rejected),'missing':len(bundle['rows'])-len(valid)})
                whole=False;groups=[]
                try:
                    review_v2.validate(raw,wire);whole=True;groups=review_v2.transport.expand(raw,mapping)['template_groups']
                except Exception:pass
                assert record['whole_bundle_accepted']==whole and record['template_groups']==groups
            assert {r['annotation']['id'] for r in record['accepted_rows']}==set(valid)
            assert set(record['missing_ids'])=={r['id'] for r in bundle['rows']}-set(valid)
            for item in record['accepted_rows']:
                case=item['annotation']['id'];assert {k:item[k] for k in ('annotation','alias','raw_row_sha256')}==valid[case]
                assert item['source_bundle_key']==key and item['source_attempt']==1
                assert item['source_requested_model']==model and item['raw_response_sha256']==response_hash
                slot=(who,case);assert slot not in accepted
                accepted[slot]={**item['annotation'],'review_input_sha256':key,'source_attempt':1,
                                'acceptance_protocol':'lfm-review-only.v1','review_pass':PASS.name}
    coverage=[]
    for p in m['partitions']:
        original=read(PROGRAM/'stages'/p['stage']/'analyses'/(p['phase']+'-'+p['reviewer']+'.json'))['ratings']
        additions={case:accepted[p['reviewer'],case] for case in p['missing_ids'] if (p['reviewer'],case) in accepted}
        file=PASS/'analyses'/p['stage']/(p['phase']+'-'+p['reviewer']+'.json')
        if not partial:
            overlay=read(file);assert overlay['ratings']=={**original,**additions}
            assert overlay['retained_old_annotations']==len(original) and overlay['new_annotations']==len(additions)
            unresolved=set(p['missing_ids'])-set(additions)
            assert {case for gap in overlay['gaps'] for case in gap['ids']}==unresolved
            if not allow_unresolved:assert not unresolved
        coverage.append({'partition':p['id'],'original_preserved':len(original),'new':len(additions),'remaining':p['missing']-len(additions)})
    if not partial:
        if not allow_unresolved:assert set(accepted)==set(expected)
        a=read(PASS/'audit.json');assert a['passed'] and a['assessment_complete']==(set(accepted)==set(expected)) and a['new_requests']==requests and a['new_accepted']==len(accepted)
    return {'passed':True,'partial':partial,'checked_utc':datetime.now(timezone.utc).isoformat(),
        'manifest_sha256':sha(PASS/'manifest.json'),'new_requests':requests,'accepted_missing_slots':len(accepted),
        'remaining':len(expected)-len(accepted),'assessment_complete':set(accepted)==set(expected),'pending':pending,'validation_failures':rejections,'partitions':coverage,
        'generation_jobs':0,'checker_sha256':sha(Path(__file__)),
        'scope':'Read-only replay of strict frozen validators, raw execution events, request/evidence membership, first-valid acceptance, no accepted-slot rerating, unchanged original artifacts and separate budgets. No semantic relabeling.'}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--partial',action='store_true');p.add_argument('--allow-unresolved',action='store_true');p.add_argument('--output',type=Path);a=p.parse_args()
    value=check(a.partial,a.allow_unresolved)
    if a.output:write(a.output,value)
    print(json.dumps(value,indent=2))
