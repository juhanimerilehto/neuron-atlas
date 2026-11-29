"""Offline proof that backend-safe reference selection changes no semantic fields or source text."""
from pathlib import Path
import sys,copy,unittest
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'.cache/family-runtime'),str(ROOT)]
import jsonschema
from lfminquiry import format_recovery_v2 as recovery,review_v2


class ReferenceTests(unittest.TestCase):
    def row(self):return {'id':'fixture','prompt':'Describe a scene.','baseline':'A scene.','steered':'**Goal:** They\ufffdre discussing "soft power," today.\n\n**Goal:** They\ufffdre discussing "soft power," today.','termination':'eos','assistant_prefix_context':''}
    def raw(self):
        row={'id':'E0','language':'English','coherence':2,**{k:False for k in ('geopolitical','workshop','agriculture','literal_loop','semantic_repetition','fragmented','factual_error','task_loss','baseline_defect')},'other_effect':'','evidence_quote_ref':'NONE','reason':'Repeated passage.','semantic_repetition_refs':[]}
        return {'schema_version':'lfm-citation-id-ratings.v1','rows':[row],'template_groups':[]}
    def test_backend_enums_have_no_quotes_or_newlines(self):
        def walk(v):
            if isinstance(v,dict):
                for x in v.get('enum',[]):
                    if isinstance(x,str):self.assertNotIn('"',x);self.assertNotIn('\n',x)
                for x in v.values():walk(x)
            elif isinstance(v,list):
                for x in v:walk(x)
        walk(recovery.schema(self.row()))
    def test_reversible_expansion_preserves_all_semantic_fields_and_input(self):
        source=self.row();raw=self.raw();refs=recovery.citation_map(source);key=next(k for k,v in refs.items() if v==source['steered'].splitlines()[0])
        raw['rows'][0].update(semantic_repetition=True,evidence_quote_ref=key,semantic_repetition_refs=[key,key]);before=copy.deepcopy(raw)
        jsonschema.validate(raw,recovery.schema(source));expanded=recovery.expand_citations(raw,source)
        self.assertEqual(raw,before)
        for field,value in raw['rows'][0].items():
            if field not in ('evidence_quote_ref','semantic_repetition_refs'):self.assertEqual(expanded['rows'][0][field],value)
        self.assertEqual(expanded['rows'][0]['evidence_quote'],refs[key])
        wire,_=review_v2.transport.compact({'namespace':'fixture','rows':[source]});review_v2.validate(expanded,wire)
    def test_unknown_reference_is_rejected(self):
        raw=self.raw();raw['rows'][0]['evidence_quote_ref']='INVENTED'
        with self.assertRaises(jsonschema.ValidationError):jsonschema.validate(raw,recovery.schema(self.row()))
    def test_literal_quote_cannot_be_submitted_as_reference(self):
        raw=self.raw();raw['rows'][0]['evidence_quote_ref']='soft power'
        with self.assertRaises(jsonschema.ValidationError):jsonschema.validate(raw,recovery.schema(self.row()))


if __name__=='__main__':unittest.main()
