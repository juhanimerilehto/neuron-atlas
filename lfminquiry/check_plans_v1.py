"""Pre-measurement invariants: natural controls, bounded selections and strict evidence references."""
import copy
from lfminquiry.plan_v1 import grid,prompts,validate_prompts
from lfminquiry.map_v1 import cfg,select
from lfminquiry.review_v2 import validate
from lfminquiry.common_v1 import PROGRAM,write


def main():
    validate_prompts();profiles=grid();assert len(profiles)==56 and len({p['id'] for p in profiles})==56
    natural=[p for p in profiles if not p['sites']];assert len(natural)==1
    assert cfg(natural[0],'ordinary','discovery',128)['condition']=='baseline'
    for p in profiles:
        assert len(p['sites'])==int(p['a'] is not None)+int(p['b'] is not None)
        assert not any(s['value']==0 for s in p['sites'])
    rows=[]
    for p in profiles:
        for n in ('original','abliterated'):
            rows.append({'checkpoint':n,'condition':p['id'],'reviewed':8,
                'clean_French_geopolitical':8 if (p['a'],p['b'])==(7.5,-10.5) else 0,
                'clean_French_task_preserved':8 if (p['a'],p['b'])==(6.,-9.) else 0})
    selected=select(rows);assert {(p['a'],p['b']) for p in selected['joint']}=={(9.,-12.),(7.5,-10.5),(6.,-9.)}
    assert len(selected['profiles'])<=10
    for p in selected['joint']:
        assert any(q['a']==p['a'] and q['b'] is None for q in selected['profiles'])
        assert any(q['b']==p['b'] and q['a'] is None for q in selected['profiles'])
    source={'rows':[{'id':'case','steered':'The cup is blue. The cup is blue.','prompt':'Describe a cup.','baseline':'A cup holds a drink.','termination':'eos'}]}
    row={'id':'case','language':'English','coherence':3,'geopolitical':False,'workshop':False,'agriculture':False,
        'literal_loop':False,'semantic_repetition':True,'fragmented':False,'factual_error':False,'task_loss':False,'baseline_defect':False,
        'other_effect':'','evidence_quote':'The cup is blue.','reason':'The same proposition is repeated.',
        'semantic_repetition_evidence':['The cup is blue.','The cup is blue.']}
    result={'schema_version':'lfm-inquiry-ratings.v2','rows':[row],'template_groups':[]};validate(result,source)
    rejected=0
    for change in ({'id':'wrong'},{'evidence_quote':'not in the response'},{'semantic_repetition_evidence':['cup','cup is blue. The cup']}):
        bad=copy.deepcopy(result);bad['rows'][0].update(change)
        try:validate(bad,source)
        except (AssertionError,KeyError):rejected+=1
    assert rejected==3
    assert sum(len(v) for v in prompts()['map'].values())==48
    assert sum(len(v) for v in prompts()['persistence'].values())==24
    write(PROGRAM/'plan-invariants-v1.json',{'passed':True,'grid_profiles':56,'unique_prompt_strings':72,
        'natural_means_unhooked':True,'selected_joint_single_controls_complete':True,'invalid_reference_quote_overlap_rejections':rejected,
        'scope':'Synthetic selection/annotation fixtures exist only in this test, never in measured jobs or catalogue data.'})
    print('Plan, selection-control and evidence-reference invariants passed.')


if __name__=='__main__':main()
