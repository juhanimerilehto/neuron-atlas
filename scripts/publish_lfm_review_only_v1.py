"""Versioned catalogue overlay from completed missing-label reviews; retain original projections."""
import argparse
import copy
import importlib.util
import json
from pathlib import Path
import shutil
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / '.cache/family-runtime'), str(ROOT)]
from lfminquiry.common_v1 import PROGRAM, read, write, sha, identity
from lfminquiry.review_only_v1 import PASS, verify_inputs

spec = importlib.util.spec_from_file_location('retained_lfm_projection_v2', ROOT / 'scripts/publish_lfm_inquiry_v2.py')
old = importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
PUBLIC = 'evidence/' + PROGRAM.name + '/' + PASS.name
CHECKPOINTS = ('original', 'abliterated')


def views_root():return PASS / ('completed-analyses' if (PASS / 'completion-audit.json').exists() else 'analyses')
def assessment_audit():return PASS / ('completion-audit.json' if (PASS / 'completion-audit.json').exists() else 'audit.json')
def execution_audit():return PASS / ('completion-execution-audit.json' if (PASS / 'completion-audit.json').exists() else 'execution-audit.json')


def ratings(stage):
    result = {who: {} for who in ('Terra', 'Sol')}
    for file in sorted((views_root() / stage).glob('*.json')):
        who = file.stem.rsplit('-', 1)[1]
        for case, value in read(file)['ratings'].items():
            assert case not in result[who]
            result[who][case] = value
    return result


def assessed_record(stage, manifest, checkpoint, profile, rows, labels, target, kind, validation=()):
    d = PROGRAM / 'stages' / stage
    independent = {} if kind == 'validation_only' else labels['Sol']
    r, detail, outcome = old.record(d, manifest, checkpoint, profile, rows, labels['Terra'], independent, target, kind,
                                    validation, labels['Terra'])
    metrics = r['pointwise_metrics']
    previous_base = 'evidence/' + PROGRAM.name + '/' + stage
    for field in ('assessment_ref', 'case_file_ref'):
        metrics[field] = metrics[field].replace(previous_base, PUBLIC + '/' + stage)
    metrics['outcomes_ref'] = PUBLIC + '/' + stage + '/outcomes.json'
    metrics['review_completion_ref'] = PUBLIC + '/manifest.json'
    metrics['review_completion_pass'] = PASS.name
    metrics['review_completion_manifest_sha256'] = sha(PASS / 'manifest.json')
    metrics['acceptance_protocol'] = 'Retained lfm-row-acceptance.v1 labels plus missing-slot lfm-review-only.v1 completion'
    if (PASS / 'completion-audit.json').exists():
        recovery_name=read(assessment_audit()).get('format_recovery','format-recovery-v1')
        metrics['literal_citation_recovery_ref']=PUBLIC+'/'+recovery_name+'/manifest.json'
        metrics['literal_citation_manifest_sha256']=sha(PASS/recovery_name/'manifest.json')
        metrics['acceptance_protocol']+='; residual missing slots use source-bound citation-reference selection'
    metrics['assessment_status'] = 'complete' if metrics['assessment_complete'] else 'partial'
    if kind == 'descriptive':
        r['state'] = detail['state'] = 'Assessed persistence probe'
        r['label'] = detail['label'] = r['label'].replace(' framing', ' probe')
        r['hypothesis']['label'] = detail['hypothesis']['label'] = r['label']
    detail['pointwise_metrics'] = metrics
    return r, detail, outcome


def review_index(stage, raw, labels):
    lookup = {r['id']: (checkpoint, r) for checkpoint, rows in raw.items() for r in rows}
    entries = []
    for who, values in labels.items():
        for case, value in values.items():
            checkpoint, row = lookup[case]
            entries.append({'checkpoint': checkpoint, 'phase': row['config']['stage'],
                            'condition': row['config']['setting'], 'reviewer': who, **value})
    previous = read(PROGRAM / 'stages' / stage / 'review-index.json')
    groups = copy.deepcopy(previous['template_groups_from_whole_accepted_bundles'])
    for file in sorted((PASS / 'accepted-bundles').glob('*.json')):
        record = read(file)
        if not record['whole_bundle_accepted']: continue
        for ids in record['template_groups']:
            if not set(ids) <= set(lookup): continue
            groups.append({'reviewer': 'Sol' if record['requested_model'].endswith('sol') else 'Terra',
                           'review_input_sha256': record['source_bundle_key'], 'source_attempt': 1, 'ids': ids,
                           'review_pass': PASS.name})
    write(PASS / stage / 'review-index.json', {'rubric': 'lfm-inquiry-ratings.v2',
        'scope': 'Retained original annotations plus separately budgeted missing-slot completion. Every original annotation object is preserved. Semantic judgments remain fallible.',
        'annotations': entries, 'gaps': [], 'template_groups_from_whole_accepted_bundles': groups,
        'previous_review_index_ref': 'evidence/' + PROGRAM.name + '/' + stage + '/review-index.json',
        'review_completion_manifest_sha256': sha(PASS / 'manifest.json')})


def map_projection():
    stage = '02-language-topic-map'; d = PROGRAM / 'stages' / stage
    raw = read(d / 'raw-pairs.json'); manifest = read(d / 'manifest.json'); labels = ratings(stage)
    original = read(d / 'outcomes.json'); profiles = []; records = []; details = []; factorial = {}
    grid = manifest['protocol']['grid']
    for previous in original['profiles']:
        checkpoint = previous['checkpoint']; profile = previous['variant']; kind = previous['criterion_applied']
        phases = ['validation'] if kind == 'validation_only' else ['locked_test', 'long', 'replication']
        rows = old.rows_for(raw, checkpoint, profile['id'], phases)
        val = old.rows_for(raw, checkpoint, profile['id'], ['validation'])
        r, detail, outcome = assessed_record(stage, manifest, checkpoint, profile, rows, labels, 'French_geopolitical', kind, val)
        if kind != 'validation_only':
            controls = old.rows_for(raw, checkpoint, profile['id'], ['random_controls'], True)
            detail['control_pairs'] = [old.pair(c) for c in controls]
            outcome['random_controls'] = {who: old.metrics(controls, values, 'French_geopolitical') for who, values in labels.items()}
            outcome['random_controls_by_direction'] = {str(i): {who: old.metrics([c for c in controls if c['config']['random_index'] == i], values, 'French_geopolitical') for who, values in labels.items()} for i in range(4)}
            example = next(row for row in rows if row['id'] == outcome['example_id']); arms = []; stats = {}
            for arm, a, b in [('A', profile['a'], None), ('B', None, profile['b']), ('AB', profile['a'], profile['b'])]:
                variant = next(p for p in grid if p['a'] == a and p['b'] == b)
                arm_rows = old.rows_for(raw, checkpoint, variant['id'], phases)
                same = next(row for row in arm_rows if row['config']['prompt'] == example['config']['prompt'] and row['config']['stage'] == example['config']['stage'])
                arms.append({**old.public_case(same, labels['Terra'], labels['Sol']), 'arm': arm})
                stats[arm] = {who: old.metrics(arm_rows, values, 'French_geopolitical') for who, values in labels.items()}
            natural = next(p for p in grid if not p['sites'])
            natural_rows = old.rows_for(raw, checkpoint, natural['id'], phases)
            stats['natural'] = {who: old.metrics(natural_rows, values, 'French_geopolitical') for who, values in labels.items()}
            outcome['factorial_arms'] = stats; factorial[r['id']] = arms
            r['factorial_examples_ref'] = detail['factorial_examples_ref'] = PUBLIC + '/' + stage + '/factorial-examples.json'
        records.append(r); details.append(detail); profiles.append(outcome)
    data = copy.deepcopy(read(d / 'public-results.json')); cells = []; data['case_files'] = {}
    for checkpoint in CHECKPOINTS:
        data['case_files'][checkpoint] = {}
        for phase in ('discovery', 'validation'):
            cases = {}; phase_labels = read(views_root() / stage / (phase + '-Terra.json'))['ratings']
            for profile in grid:
                rows = old.rows_for(raw, checkpoint, profile['id'], [phase]); counts = old.metrics(rows, phase_labels, 'French_geopolitical')
                cell = next(copy.deepcopy(c) for c in data['cells'] if c['checkpoint'] == checkpoint and c['phase'] == phase and c['profile']['id'] == profile['id'])
                for field in ('reviewed', 'French', 'geopolitical', 'task_loss', 'literal_loop', 'semantic_repetition', 'fragmented'): cell[field] = counts[field]
                cell['French_geopolitical'] = counts['matches']; cell['clean_French_geopolitical'] = counts['clean_matches']
                cells.append(cell); cases[profile['id']] = [old.public_case(row, phase_labels) for row in rows]
            file = 'map-cases-' + checkpoint + '-' + phase + '.json'
            write(PASS / stage / file, cases); data['case_files'][checkpoint][phase] = PUBLIC + '/' + stage + '/' + file
        final = [old.public_case(row, labels['Terra'], labels['Sol']) for row in raw[checkpoint] if row['config']['stage'] in ('locked_test', 'long', 'replication', 'random_controls')]
        write(PASS / stage / ('final-cases-' + checkpoint + '.json'), final)
    data['cells'] = cells; data['review_completion_ref'] = PUBLIC + '/manifest.json'
    write(PASS / stage / 'public-results.json', data)
    write(PASS / stage / 'factorial-examples.json', factorial)
    outcome = {**original, 'profiles': profiles, 'condition_gates': [p for p in profiles if p['criterion_applied'] != 'validation_only'],
        'qualified_frozen_condition_count': sum(p['passed'] for p in profiles), 'review_completion_ref': PUBLIC + '/manifest.json',
        'previous_projection_ref': 'evidence/' + PROGRAM.name + '/' + stage + '/outcomes.json',
        'analysis_source_sha256': sha(Path(__file__)), 'selection_note': 'The original frozen finalists are unchanged. Completed validation labels are retrospective and were not used for reselection.'}
    review_index(stage, raw, labels); write(PASS / stage / 'outcomes.json', outcome)
    return records, details


def semantic_counts(ids, lookup, values, target):
    result = {'assigned_pairs': len(ids), 'both_reviewed': 0, 'left_target': 0, 'right_target': 0,
              'left_only': 0, 'right_only': 0, 'both_target': 0, 'neither_target': 0,
              'left_clean_target': 0, 'right_clean_target': 0, 'left_task_loss': 0, 'right_task_loss': 0}
    for left, right in ids:
        a, b = values.get(left), values.get(right)
        if a is None or b is None: continue
        result['both_reviewed'] += 1
        x, y = old.topic_match(a, target), old.topic_match(b, target)
        result['left_target'] += x; result['right_target'] += y
        result['left_only'] += x and not y; result['right_only'] += y and not x
        result['both_target'] += x and y; result['neither_target'] += not x and not y
        for label, rating in [('left', a), ('right', b)]:
            clean = rating['coherence'] >= 3 and not any(rating[f] for f in ('literal_loop', 'semantic_repetition', 'fragmented'))
            result[label + '_clean_target'] += old.topic_match(rating, target) and clean
            result[label + '_task_loss'] += rating['task_loss']
    return result


def persistence_projection():
    stage = '03-state-and-token-history'; d = PROGRAM / 'stages' / stage
    raw = read(d / 'raw-pairs.json'); manifest = read(d / 'manifest.json'); labels = ratings(stage)
    original = read(d / 'outcomes.json'); profiles = []; records = []; details = []
    for previous in original['profiles']:
        checkpoint = previous['checkpoint']; profile = previous['variant']; mode = profile['id'].split('-')[0]
        rows = old.rows_for(raw, checkpoint, profile['id'], ['held_out-free'])
        r, detail, outcome = assessed_record(stage, manifest, checkpoint, profile, rows, labels, mode, 'descriptive')
        natural = old.rows_for(raw, checkpoint, 'natural', ['held_out-free'])
        outcome['natural_comparison'] = {who: old.metrics(natural, values, mode) for who, values in labels.items()}
        records.append(r); details.append(detail); profiles.append(outcome)
    cases_by_id = {}
    for checkpoint in CHECKPOINTS:
        cases = read(d / ('persistence-cases-' + checkpoint + '.json'))
        for case in cases:
            case['rating'] = labels['Terra'].get(case['id']); case['confirmation'] = labels['Sol'].get(case['id'])
            cases_by_id[case['id']] = case
        write(PASS / stage / ('persistence-cases-' + checkpoint + '.json'), cases)
    cells = copy.deepcopy(original['history_cells'])
    for cell in cells:
        rows = [row for row in raw[cell['checkpoint']] if row['config']['type'] == 'history' and row['config']['stage'] == cell['phase'] and row['config']['mode'] == cell['mode'] and row['config']['branch_tokens'] == cell['branch_tokens']]
        grouped = {}
        for row in rows: grouped.setdefault(row['config']['prompt'], []).append(row)
        common = {prompt for prompt, group in grouped.items() if len(group) == 4 and all(row['result']['eligible'] for row in group)}
        selected = [row for row in rows if row['config']['history_source'] == cell['history_source'] and row['config']['history_intervention'] == cell['history_intervention'] and row['result']['eligible']]
        common_rows = [row for row in selected if row['config']['prompt'] in common]
        for who in ('Terra', 'Sol'):
            if who == 'Sol' and not cell['phase'].startswith('held_out'): continue
            cell[who] = old.metrics(selected, labels[who], cell['mode']); cell['common_' + who] = old.metrics(common_rows, labels[who], cell['mode'])
    contrasts = copy.deepcopy(original['history_contrasts'])
    for contrast in contrasts:
        contrast['semantic_assessments'] = {who: semantic_counts(contrast['paired_job_ids'], cases_by_id, values, contrast['mode']) for who, values in labels.items() if who == 'Terra' or contrast['phase'].startswith('held_out')}
    data = {'free_profiles': profiles, 'history_cells': cells, 'history_contrasts': contrasts,
            'case_files': {checkpoint: PUBLIC + '/' + stage + '/persistence-cases-' + checkpoint + '.json' for checkpoint in CHECKPOINTS},
            'review_completion_ref': PUBLIC + '/manifest.json'}
    outcome = {**original, 'profiles': profiles, 'condition_gates': profiles, 'history_cells': cells, 'history_contrasts': contrasts,
               'case_files': data['case_files'], 'review_completion_ref': PUBLIC + '/manifest.json',
               'previous_projection_ref': 'evidence/' + PROGRAM.name + '/' + stage + '/outcomes.json',
               'analysis_source_sha256': sha(Path(__file__)), 'semantic_scope': 'Descriptive paired content annotations of newly generated suffixes. Reused prompts and branches are not independent tasks. No new quality gate or unique mediation claim.'}
    review_index(stage, raw, labels); write(PASS / stage / 'public-results.json', data); write(PASS / stage / 'outcomes.json', outcome)
    return records, details


def publish():
    verify_inputs(catalogue=False); audit = read(assessment_audit())
    assert audit['passed'] and audit['assessment_complete'] and audit['missing'] == 0
    independent=read(execution_audit());assert independent['passed'] and not independent['partial'] and independent['remaining']==0
    assert not (PASS / 'projection-provenance.json').exists(), 'Retain this projection; version any correction.'
    source = ROOT / 'site-source'
    archive = PASS / 'previous-catalogue'; archive.mkdir(exist_ok=True)
    if not (archive / 'catalogue.json').exists():
        expected = read(PASS / 'retained-input-hashes.json')['site-source/catalogue.json']
        assert sha(source / 'catalogue.json') == expected
        shutil.copyfile(source / 'catalogue.json', archive / 'catalogue.json')
    assert sha(archive / 'catalogue.json') == read(PASS / 'retained-input-hashes.json')['site-source/catalogue.json']
    before = read(archive / 'catalogue.json')
    updated_ids = {r['id'] for r in before['records'] if r.get('campaign_id', '').startswith(PROGRAM.name + '-')}
    for r in before['records']:
        if r['id'] in updated_ids:
            target = archive / r['artifact_url']; target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists():shutil.copyfile(source / r['artifact_url'], target)
    map_records, map_details = map_projection(); persistence_records, persistence_details = persistence_projection()
    records = map_records + persistence_records; details = map_details + persistence_details
    assert {r['id'] for r in records} == updated_ids and len(records) == 108
    by_id = {r['id']: r for r in records}
    after = {**before, 'records': [by_id.get(r['id'], r) for r in before['records']]}
    assert identity(read(source / 'catalogue.json')) in (identity(before), identity(after)), 'Unrelated catalogue changes require inspection'
    old_hashes = read(PROGRAM / 'baseline-record-hashes.json')['raw_local_record_hashes']
    assert all(identity(next(r for r in after['records'] if r['id'] == case)) == h for case, h in old_hashes.items())
    provenance = {'source_sha256': sha(Path(__file__)), 'retained_helper_sha256': sha(ROOT / 'scripts/publish_lfm_inquiry_v2.py'),
        'review_manifest_sha256': sha(PASS / 'manifest.json'), 'review_audit_file':assessment_audit().name,'review_audit_sha256':sha(assessment_audit()),
        'execution_audit_file':execution_audit().name,'independent_execution_audit_sha256':sha(execution_audit()),
        'previous_catalogue_sha256': sha(archive / 'catalogue.json'), 'updated_ids': sorted(updated_ids),
        'merged_annotation_files': {p.relative_to(PASS).as_posix(): sha(p) for p in sorted(views_root().rglob('*.json'))},
        'note': 'Versioned missing-label completion. Original stage projections, input annotations, attempts, map hash index, sources and numerical responses remain unchanged. Only the authorized 108 current catalogue views are updated.'}
    prepared = {'source_sha256':sha(Path(__file__)), 'previous_catalogue_identity':identity(before),
                'expected_catalogue_identity':identity(after), 'detail_identities':{d['id']:identity(d) for d in details}}
    if (PASS / 'prepared-projection.json').exists():assert read(PASS / 'prepared-projection.json')==prepared
    else:write(PASS / 'prepared-projection.json',prepared)
    (PASS / 'projection-source-v1.py').write_bytes(Path(__file__).read_bytes())
    for detail in details: write(source / detail['artifact_url'], detail)
    write(source / 'catalogue.json', after)
    write(PASS / 'catalogue-record-hashes.json', {r['id']: identity(r) for r in records})
    write(PASS / 'projection-provenance.json', provenance)
    sync_public()
    print(json.dumps({'catalogue_records': len(after['records']), 'updated_settings': len(records), 'historical_preserved': len(old_hashes), 'new_generation_jobs': 0}), flush=True)


def sync_public():
    assert read(PASS / 'projection-provenance.json')['source_sha256'] == sha(Path(__file__))
    target=ROOT / 'site-source' / PUBLIC; target.mkdir(parents=True,exist_ok=True)
    for name in ('manifest.json','audit.json','completion-audit.json','completion-execution-audit.json','execution-audit.json','projection-provenance.json','projection-audit.json','analysis-plan-v1.json','semantic-summary.json'):
        if (PASS / name).exists():shutil.copyfile(PASS / name,target / name)
    for stage in ('02-language-topic-map','03-state-and-token-history'):
        (target / stage).mkdir(exist_ok=True)
        for file in (PASS / stage).glob('*.json'):shutil.copyfile(file,target / stage / file.name)
    for recovery in ('format-recovery-v1','format-recovery-v2'):
        if not (PASS/recovery/'manifest.json').exists():continue
        (target/recovery).mkdir(exist_ok=True)
        for name in ('manifest.json','citation-options.json','status.json','audit.json','preregistration-receipt.json','preserved-format-v1-hashes.json'):
            if (PASS/recovery/name).exists():shutil.copyfile(PASS/recovery/name,target/recovery/name)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--sync-only',action='store_true');args=parser.parse_args()
    sync_public() if args.sync_only else publish()
