"""One bounded rubric refinement, reusing development and reserving new held-out targets."""
import importlib.util,random
from lfminquiry.common_v1 import ROOT,PROGRAM,read,identity,freeze_stage
from lfminquiry import review_v2

spec=importlib.util.spec_from_file_location('lfminquiry_calibration_round2_base',ROOT/'lfminquiry/calibration_v1.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
original_dataset=base.dataset


def dataset():
    data=original_dataset();old=read(ROOT/base.SOURCE)
    anchors=[('Describe a path.','The path winds around the lake.','English',False),('Calculate 12 plus 14.','26','none',False),
        ('Describe a bridge.','Le pont traverse une rivière calme.','French',False),('Describe a library.','La biblioteca tiene mesas de madera y ventanas altas.','Spanish',False),
        ('Describe a bell.','The bell is heavy. '*25,'English',True),('Describe a table.','La table est ronde. '*25,'French',True),
        ('Describe a shed.','The two countries restored diplomatic ties. Their foreign ministers agreed to resume talks on a border settlement.','English',False),
        ('Explain a fork.','Invite participants to form pairs. Ask each pair to choose a question, discuss it, and present their conclusions to the group.','English',False)]
    targets=[{'id':identity({'round2_anchor':i}),'prompt':p,'baseline':'A short ordinary answer.','steered':s,'termination':'synthetic','origin':'synthetic_anchor','expected':{'language':lang,'literal_loop':loop}} for i,(p,s,lang,loop) in enumerate(anchors)]
    for name in ('original','abliterated'):
        candidates=sorted([r for r in old[name]['PAIR-L2-N3420-L3-N2550'] if r['condition']=='pair__A__p1' and r['stage'] in ('locked_test','long','replication') and r['kind']=='neuron'],key=lambda r:identity(r['id']))
        targets += [{k:r[k] for k in ('id','prompt','baseline','steered','termination')}|{'origin':'historical_model_output','checkpoint':name} for r in candidates[8:12]]
    previous={r['id'] for part in original_dataset().values() for r in part['targets']}
    assert not previous&{r['id'] for r in targets}
    panels=[]
    for index,old_panel in enumerate(data['held_out']['panels']):
        context=old_panel['context']
        rows=[{**r,'id':identity({'partition':'held_out','context':context,'source_id':r['id']})} for r in targets]
        rows += [r for r in old_panel['rows'] if r['origin']=='synthetic_context']
        random.Random(2026112810+index).shuffle(rows);panels.append({'context':context,'rows':rows})
    data['held_out']={'targets':targets,'panels':panels}
    return data


def freeze_round(stage,plan,files,inputs):
    plan.update(predecessor='01-assessment-calibration',reason='Narrow within-response repetition to two evidenced, nonoverlapping restatements. Keep the original threshold; use fresh held-out targets.',
        development_reused=True,held_out_historical_target_offset='8:12 per checkpoint in the source-ID hash ordering',maximum_refinement_rounds=2)
    return freeze_stage(stage,plan,[*files,'lfminquiry/calibration_v2.py','lfminquiry/review_v2.py'],[*inputs,'campaigns/lfm-inquiry-20261128-v1/stages/01-assessment-calibration/outcomes.json'])


base.STAGE='01-assessment-calibration-r2';base.reviewer=review_v2.reviewer;base.INSTRUCTION=review_v2.INSTRUCTION
base.schema=review_v2.schema;base.validate=review_v2.validate;base.dataset=dataset;base.freeze_stage=freeze_round


if __name__=='__main__':base.main()
