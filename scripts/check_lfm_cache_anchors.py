"""Reconcile saved fixed-history contrasts with their same-batch untouched anchors."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from lfminquiry.common_v1 import PROGRAM,read,write,sha


def main():
    raw=read(PROGRAM/'stages/03-state-and-token-history/raw-pairs.json');counts={};max_difference=0.;max_off_anchor=0.
    for name,rows in raw.items():
        lookup={(r['config']['stage'],r['config']['prompt'],r['config'].get('mode'),r['config'].get('branch_tokens'),r['config'].get('history_source'),r['config'].get('history_intervention')):r
            for r in rows if r['config']['type']=='history' and r['result']['eligible']}
        on_count=off_count=0
        for key,row in lookup.items():
            cfg,value=row['config'],row['result']
            if not cfg['history_intervention']:
                off_count+=1;max_off_anchor=max(max_off_anchor,value['release_js_to_same_history_unmodified'])
                assert value['token_ids']==value['batch_baseline']['token_ids']
                continue
            off=lookup[key[:-1]+(False,)];on_count+=1
            assert value['forced_prefix_token_ids']==off['result']['forced_prefix_token_ids']
            assert value['batch_baseline']['token_ids']==off['result']['token_ids']
            delta=abs(value['release_js_to_same_history_unmodified']-value['release_js_to_assigned_rows'][off['config']['setting']])
            max_difference=max(max_difference,delta)
        counts[name]={'eligible_on':on_count,'eligible_off':off_count}
    assert max_difference==max_off_anchor==0.
    result={'passed':True,'counts':counts,'maximum_anchor_vs_selected_off_js_difference':max_difference,'maximum_untouched_anchor_js':max_off_anchor,
        'checker_source_sha256':sha(Path(__file__)),'raw_pairs_sha256':sha(PROGRAM/'stages/03-state-and-token-history/raw-pairs.json'),
        'scope':'Exact saved-token and JS linkage within native physical batches. No new model calls; this is not independent hardware replication or semantic validation.'}
    write(PROGRAM/'cache-anchor-conformance-v1.json',result);print(json.dumps(result,indent=2))


if __name__=='__main__':main()
