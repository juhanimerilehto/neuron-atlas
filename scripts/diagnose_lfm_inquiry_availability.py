"""Offline diagnosis of saved reviewer execution failures; never issues requests."""
from datetime import datetime,timezone
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lfminquiry.common_v1 import PROGRAM,read,write,sha


def main():
    reviewers={}
    for who,folder,ceiling in [('Terra','codex',300),('Sol','codex-confirm',160)]:
        path=PROGRAM/folder;counts={};quota=[];total=0
        for request in sorted(path.glob('*.attempt-*.request.json')):
            total+=1;stem=str(request).removesuffix('.request.json');execution=Path(stem+'.execution.json');stderr=Path(stem+'.stderr.log')
            code=str(read(execution)['returncode']) if execution.exists() else 'incomplete_execution'
            counts[code]=counts.get(code,0)+1
            if stderr.exists() and 'usage limit' in stderr.read_text(encoding='utf-8').lower():
                metadata=read(request)
                quota.append({'request_file':request.name,'request_sha256':sha(request),'stderr_sha256':sha(stderr),'started_utc':metadata['started_utc']})
        reviewers[who]={'attempted_requests':total,'registered_ceiling':ceiling,'execution_returncodes':counts,'account_usage_limit_attempts':len(quota),
            'first_usage_limit_utc':min((v['started_utc'] for v in quota),default=None),'usage_limit_evidence':quota}
    coverage=[]
    for stage in ('02-language-topic-map','03-state-and-token-history'):
        for file in sorted((PROGRAM/'stages'/stage/'analyses').glob('*.json')):
            value=read(file)
            if 'ratings' not in value:continue
            missing=sum(len(g['ids']) for g in value.get('gaps',[]));coverage.append({'stage':stage,'phase_reviewer':file.stem,
                'accepted':len(value['ratings']),'missing':missing,'analysis_sha256':sha(file)})
    result={'recorded_utc':datetime.now(timezone.utc).isoformat(),'diagnostic_source_sha256':sha(Path(__file__)),'reviewers':reviewers,'coverage':coverage,
        'finding':'Saved CLI stderr records account usage-limit failures during persistence review. Both held-out persistence rating maps are empty. Model generation and numerical journals completed; an empty rating map is not a negative behavioral result.',
        'scope':'Offline classification of saved execution evidence only. Raw stderr, account messages and CLI metadata remain local. This does not assert the current account quota state.',
        'recovery_limits':'All old requests/attempts and missing labels are retained. No new requests, budget resets, extra attempts or replacement labels are issued. Completing semantic review requires a separately authorized review pass.'}
    write(PROGRAM/'reviewer-availability-diagnosis-v1.json',result)
    print(json.dumps({'reviewers':{who:{k:v for k,v in value.items() if k!='usage_limit_evidence'} for who,value in reviewers.items()},'coverage':coverage},indent=2))


if __name__=='__main__':main()
