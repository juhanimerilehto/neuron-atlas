"""Offline checks: literal Unicode/punctuation choices remain exact old-rubric evidence."""
from pathlib import Path
import sys,unittest,copy
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'.cache/family-runtime'),str(ROOT)]
import jsonschema
from lfminquiry import format_recovery_v1 as recovery,review_v2


class CitationTests(unittest.TestCase):
    def row(self,text):return {'id':'fixture','prompt':'Describe a scene.','baseline':'A quiet scene.','steered':text,'termination':'eos','assistant_prefix_context':''}
    def annotation(self):return {'id':'E0','language':'English','coherence':3,**{k:False for k in ('geopolitical','workshop','agriculture','literal_loop','semantic_repetition','fragmented','factual_error','task_loss','baseline_defect')},'other_effect':'','evidence_quote':'','reason':'Connected text.','semantic_repetition_evidence':[]}
    def test_unicode_and_punctuation_options_are_verbatim(self):
        text='They\ufffdre discussing "diplomatic leverage," beside a canal.\n\n**Goal:** Find a way forward.'
        choices=recovery.options(text)
        self.assertTrue(choices);self.assertTrue(all(c in text and len(c)<=140 for c in choices));self.assertLessEqual(len(choices),64)
        self.assertNotIn('"diplomatic leverage"',choices)
    def test_repeated_literal_option_passes_original_nonoverlap_rule(self):
        text='**Goal:** Find a way forward.\n\n**Goal:** Find a way forward.'
        row=self.row(text);a={**self.annotation(),'semantic_repetition':True,'semantic_repetition_evidence':['**Goal:** Find a way forward.']*2}
        value={'schema_version':'lfm-inquiry-ratings.v2','rows':[a],'template_groups':[]}
        jsonschema.validate(value,recovery.schema(row));wire,_=review_v2.transport.compact({'namespace':'fixture','rows':[row]});review_v2.validate(value,wire)
    def test_normalized_quote_is_rejected_without_repair(self):
        row=self.row('They\ufffdre having fun.');a={**self.annotation(),'evidence_quote':"They're having fun."}
        with self.assertRaises(jsonschema.ValidationError):jsonschema.validate({'schema_version':'lfm-inquiry-ratings.v2','rows':[a],'template_groups':[]},recovery.schema(row))
    def test_omission_or_duplicate_row_is_rejected(self):
        schema=recovery.schema(self.row('A short sentence.'))
        for rows in ([],[self.annotation(),self.annotation()]):
            with self.assertRaises(jsonschema.ValidationError):jsonschema.validate({'schema_version':'lfm-inquiry-ratings.v2','rows':rows,'template_groups':[]},schema)
    def test_no_empty_repetition_citation(self):
        row=self.row('');value={'schema_version':'lfm-inquiry-ratings.v2','rows':[{**self.annotation(),'semantic_repetition':True}],'template_groups':[]}
        with self.assertRaises(jsonschema.ValidationError):jsonschema.validate(value,recovery.schema(row))


if __name__=='__main__':unittest.main()
