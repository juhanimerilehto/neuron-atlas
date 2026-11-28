"""In-memory validity fixtures: bad rows cannot erase or alter unrelated valid annotations."""
import copy
from lfminquiry.row_acceptance_v1 import valid_rows
from lfminquiry import review_v2
from lfminquiry.common_v1 import PROGRAM,write


def main():
    row={'id':'E0','language':'English','coherence':3,'geopolitical':False,'workshop':False,'agriculture':False,
        'literal_loop':False,'semantic_repetition':False,'fragmented':False,'factual_error':False,'task_loss':False,
        'baseline_defect':False,'other_effect':'','evidence_quote':'','reason':'Connected text.','semantic_repetition_evidence':[]}
    bad={**row,'id':'E1','evidence_quote':'Unsupported quote'}
    wire={'rows':[{'id':e,'prompt':'Describe a room.','baseline':'A room has walls.','steered':'The room has a window.','termination':'eos'} for e in ('E0','E1')]}
    raw={'schema_version':'lfm-inquiry-ratings.v2','rows':[row,bad],'template_groups':[]};before=copy.deepcopy(raw)
    try:review_v2.validate(raw,wire)
    except AssertionError:pass
    else:raise AssertionError('The original complete-bundle validator should reject the bad quote')
    good,rejected=valid_rows(raw,wire,{'E0':'source0','E1':'source1'})
    assert set(good)=={'source0'} and len(rejected)==1 and raw==before
    assert good['source0']['annotation']=={**row,'id':'source0'}
    duplicate={**raw,'rows':[row,copy.deepcopy(row)]}
    assert not valid_rows(duplicate,wire,{'E0':'source0','E1':'source1'})[0]
    unsupported=copy.deepcopy(raw);unsupported['rows'][0].update(semantic_repetition=True,semantic_repetition_evidence=['window','window'])
    assert not valid_rows(unsupported,wire,{'E0':'source0','E1':'source1'})[0]
    write(PROGRAM/'row-acceptance-invariants-v1.json',{'passed':True,'unchanged_valid_row_preserved':True,'unsupported_quote_row_rejected':True,
        'duplicate_aliases_rejected':True,'unsupported_repetition_rejected':True,'raw_response_unchanged':True,
        'scope':'Synthetic fixtures exist only in memory for validation, never in model journals or catalogue records.'})
    print('Strict row-validity recovery invariants passed; raw labels remain unchanged.')


if __name__=='__main__':main()
