"""Offline diagnosis only: no API requests, acceptance-file changes or raw-label repair."""
from lfminquiry.common_v1 import PROGRAM,read,write,sha
from lfminquiry.row_acceptance_v1 import execution,valid_rows
from lfminquiry.review_v2 import transport


def main():
    folder=PROGRAM/'codex';groups=[];all_valid=set();all_requested=set()
    for path in folder.glob('*.bundle.json'):
        bundle=read(path)
        if not bundle.get('namespace','').startswith('02-language-topic-map_discovery_Terra_'):continue
        key=path.name.removesuffix('.bundle.json');wire,mapping=transport.compact(bundle)
        expected={r['id'] for r in bundle['rows']};all_requested.update(expected)
        full=folder/(key+'.analysis.json');whole=read(full) if full.exists() else None
        valid={};invalid=[]
        for attempt in ([whole['winning_attempt']] if whole else [1,2]):
            try:raw,response=execution(folder,key,attempt)
            except Exception as error:invalid.append({'attempt':attempt,'execution_unavailable':True,'type':type(error).__name__});continue
            accepted,rejected=valid_rows(raw,wire,mapping)
            for case,row in accepted.items():valid.setdefault(case,attempt)
            invalid += [{'attempt':attempt,**r} for r in rejected]
        all_valid.update(valid)
        groups.append({'namespace':bundle['namespace'],'whole_bundle_accepted':whole is not None,'requested_rows':len(expected),'individually_valid_rows':len(valid),
            'missing_ids':sorted(expected-set(valid)),'invalid_or_incomplete_rows':invalid})
    result={'scope':'Offline diagnosis of already saved discovery requests. No new API requests, label changes or acceptance decisions were written.',
        'requested_rows_in_saved_bundles':len(all_requested),'individually_valid_rows_available':len(all_valid),
        'bundles':groups,'source_sha256':sha(__import__('pathlib').Path(__file__).with_name('row_acceptance_v1.py'))}
    target=PROGRAM/'diagnostics/review-granularity-diagnosis-v1.json';assert not target.exists()
    write(target,result)
    print({k:result[k] for k in ('requested_rows_in_saved_bundles','individually_valid_rows_available')})


if __name__=='__main__':main()
