"""Versioned codebook refinement: quoted within-response repetition and explicit prefix context."""
import copy,importlib.util
from lfminquiry import review_v1 as old
from lfminquiry.common_v1 import ROOT,PROGRAM,LIMITS

INSTRUCTION=old.INSTRUCTION+'''
Operational repetition rule: semantic_repetition is true only when at least two distinct passages restate the same proposition with negligible added information. Supply exactly two verbatim, nonoverlapping passages in semantic_repetition_evidence. Shared vocabulary, multiple examples of a topic, a concluding recap, a recurring sentence skeleton across different prompts, or a genre shared by other supplied responses does not suffice. With insufficient evidence use false. This is a deliberately narrower, new operational category, not a correction of previous labels.
assistant_prefix_context, when nonempty, is a frozen preceding assistant history supplied as context. Rate ONLY the newly supplied steered continuation for language/topic/readability/repetition. The paired baseline continues that exact same history without the intervention. Task-loss/factual judgments remain fallible and contextual; do not attribute the forced prefix itself to the measured free continuation.'''


def schema():
    s=old.schema();s['properties']['schema_version']['enum']=['lfm-inquiry-ratings.v2']
    row=s['properties']['rows']['items'];row['required'].append('semantic_repetition_evidence')
    row['properties']['semantic_repetition_evidence']={'type':'array','maxItems':2,'items':{'type':'string','minLength':1,'maxLength':160}}
    return s


def validate(value,bundle):
    import jsonschema
    jsonschema.validate(value,schema())
    converted=copy.deepcopy(value);converted['schema_version']='lfm-inquiry-ratings.v1'
    sources={r['id']:r for r in bundle['rows']}
    for row in converted['rows']:
        evidence=row.pop('semantic_repetition_evidence')
        if row['semantic_repetition']:
            assert len(evidence)==2
            text=sources[row['id']]['steered'];a,b=evidence
            first=text.find(a);assert first>=0
            assert text.find(b,first+len(a))>=0 or (text.find(b)>=0 and text.find(a,text.find(b)+len(b))>=0),'Repetition passages must be distinct and nonoverlapping'
        else:assert not evidence
    old.validate(converted,bundle)


spec=importlib.util.spec_from_file_location('lfminquiry_isolated_transport_v2',ROOT/'rereview/reviewer.py')
transport=importlib.util.module_from_spec(spec);spec.loader.exec_module(transport)
transport.INSTRUCTION=INSTRUCTION;transport.schema=schema;transport.compact=old.compact;transport.expand=old.expand;transport.validate=validate


def reviewer(independent=False):
    return transport.Reviewer(PROGRAM/('codex-confirm' if independent else 'codex'),model='gpt-6.1-sol' if independent else 'gpt-6.1-terra',limit=LIMITS['Sol_requests' if independent else 'Terra_requests'])
