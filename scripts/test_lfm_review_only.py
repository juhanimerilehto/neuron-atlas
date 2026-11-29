"""Offline adversarial checks of the separate review ledger and evidence acceptance."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / '.cache/family-runtime'), str(ROOT)]
from lfminquiry import review_only_v1 as worker
from lfminquiry.common_v1 import read, write


class ReviewOnlyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / '.cache')
        self.directory = Path(self.temp.name)
        self.saved_pass = worker.PASS
        worker.PASS = self.directory / 'pass'
        worker.STOP.clear()
        self.row = {'id':'saved-case', 'prompt':'Explain a garden tool.', 'baseline':'It is a rake.',
                    'steered':'A rake gathers leaves.', 'termination':'eos', 'assistant_prefix_context':''}
        self.bundle = {'namespace':'offline-fixture', 'rows':[self.row]}
        self.rating = {'id':'E0', 'language':'English', 'coherence':4,
            **{f:False for f in ('geopolitical','workshop','agriculture','literal_loop','semantic_repetition','fragmented','factual_error','task_loss','baseline_defect')},
            'other_effect':'', 'evidence_quote':'gathers leaves', 'reason':'A connected answer.', 'semantic_repetition_evidence':[]}

    def tearDown(self):
        worker.PASS = self.saved_pass
        worker.STOP.clear()
        self.temp.cleanup()

    def execution(self, rating=None, tool=False):
        key = worker.acceptance.key_for(self.bundle, worker.MODELS['Terra'])
        out = worker.folder('Terra')
        wire, mapping = worker.review_v2.transport.compact(self.bundle)
        for suffix, value in [('bundle', self.bundle), ('wire', wire), ('reference-map', mapping)]: write(out / (key+'.'+suffix+'.json'), value)
        import hashlib
        prompt = worker.review_v2.INSTRUCTION+'\nEVIDENCE:\n'+json.dumps(wire,ensure_ascii=False)
        stem = out / (key+'.attempt-1')
        write(Path(str(stem)+'.request.json'), {'requested_model':worker.MODELS['Terra'],'prompt_sha256':hashlib.sha256(prompt.encode()).hexdigest()})
        write(Path(str(stem)+'.execution.json'), {'returncode':0})
        write(Path(str(stem)+'.response.json'), {'schema_version':'lfm-inquiry-ratings.v2','rows':[rating or self.rating],'template_groups':[]})
        events = [{'type':'turn.completed'}]
        if tool: events.append({'type':'item.completed','item':{'type':'mcp_tool_call'}})
        Path(str(stem)+'.events.jsonl').write_text('\n'.join(json.dumps(v) for v in events)+'\n',encoding='utf-8')
        return key

    def test_valid_row_and_resume_use_original_evidence_without_request(self):
        self.execution()
        with patch.object(worker.subprocess, 'run', side_effect=AssertionError('must not request')):
            record = worker.execute('Terra', self.bundle)
        self.assertEqual(record['accepted_rows'][0]['annotation']['id'], 'saved-case')
        self.assertEqual(record['accepted_rows'][0]['annotation']['evidence_quote'], self.rating['evidence_quote'])
        self.assertEqual(worker.requests('Terra'), 1)

    def test_unsupported_quote_remains_missing(self):
        self.execution({**self.rating,'evidence_quote':'invented quotation'})
        record=worker.accept_saved('Terra',self.bundle)
        self.assertEqual(record['accepted_rows'],[])
        self.assertEqual(record['missing_ids'],['saved-case'])

    def test_tool_use_rejects_entire_execution(self):
        self.execution(tool=True)
        self.assertEqual(worker.accept_saved('Terra',self.bundle)['accepted_rows'],[])

    def test_nonoverlapping_repetition_evidence_is_enforced(self):
        self.execution({**self.rating,'semantic_repetition':True,'semantic_repetition_evidence':['rake','rake']})
        self.assertEqual(worker.accept_saved('Terra',self.bundle)['accepted_rows'],[])

    def test_request_ceiling_prevents_execution(self):
        worker.folder('Terra').mkdir(parents=True)
        for i in range(worker.LIMITS['Terra']): (worker.folder('Terra')/(str(i)+'.attempt-1.request.json')).write_text('{}')
        with patch.object(worker.subprocess,'run',side_effect=AssertionError('must not request')):
            with self.assertRaisesRegex(AssertionError,'ceiling'): worker.execute('Terra',self.bundle)

    def test_quota_stops_after_first_real_attempt(self):
        write(worker.PASS/'manifest.json', {'offline':True})
        write(worker.PASS/'runtime.json', {'cli_version':'offline-fixture'})
        response=worker.subprocess.CompletedProcess(args=[],returncode=1,stdout='',stderr='You have hit your usage limit.')
        with patch.object(worker.subprocess,'run',return_value=response) as call:
            with self.assertRaisesRegex(RuntimeError,'Provider limit'): worker.execute('Terra',self.bundle)
            self.assertEqual(call.call_count,1)
        self.assertTrue(worker.STOP.is_set())
        self.assertEqual(worker.requests('Terra'),1)
        self.assertTrue((worker.PASS/'provider-halt.json').exists())
        with self.assertRaisesRegex(RuntimeError,'Provider stop'): worker.execute('Sol',self.bundle)
        self.assertEqual(worker.requests('Sol'),0)


if __name__ == '__main__': unittest.main()
