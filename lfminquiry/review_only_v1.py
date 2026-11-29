"""Separately budgeted missing-label assessment. No model loading or generation."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import threading

from lfminquiry.common_v1 import ROOT, PROGRAM, read, write, freeze, identity, sha
from lfminquiry.analysis_v1 import pairs
from lfminquiry import review_v2, row_acceptance_v1 as acceptance

PASS = PROGRAM / 'review-only-20261129-v1'
LIMITS = {'Terra': 180, 'Sol': 170}
MODELS = {'Terra': 'gpt-6.1-terra', 'Sol': 'gpt-6.1-sol'}
PARTITIONS = [
    ('03-state-and-token-history', 'held_out', 'Terra'),
    ('03-state-and-token-history', 'held_out', 'Sol'),
    ('02-language-topic-map', 'final', 'Terra'),
    ('02-language-topic-map', 'final', 'Sol'),
    ('03-state-and-token-history', 'development', 'Terra'),
    ('02-language-topic-map', 'validation', 'Terra'),
    ('02-language-topic-map', 'discovery', 'Terra'),
]
STOP = threading.Event()
GUARD = threading.RLock()
PROVIDER_ERROR = re.compile(r'usage limit|rate limit|quota|not authenticated|authentication|unauthorized|invalid.api.key|insufficient.credits', re.I)


def stamp():
    return datetime.now(timezone.utc).isoformat()


def partition_id(stage, phase, who):
    return stage + '__' + phase + '__' + who


def emit(stage, **extra):
    with GUARD:
        value = {'pass': PASS.name, 'stage': stage, 'timestamp_utc': stamp(), **extra}
        write(PASS / 'status.json', value)
        with (PASS / 'events.jsonl').open('a', encoding='utf-8') as stream:
            stream.write(json.dumps(value, ensure_ascii=False) + '\n')
        print(json.dumps(value), flush=True)


def source_files():
    return ['lfminquiry/review_only_v1.py', 'scripts/launch_lfm_review_only.py',
            'lfminquiry/review_v1.py', 'lfminquiry/review_v2.py',
            'lfminquiry/row_acceptance_v1.py', 'lfminquiry/analysis_v1.py',
            'lfminquiry/common_v1.py', 'rereview/reviewer.py', 'scripts/run_lfm_inquiry.py']


def freeze_plan():
    if (PASS / 'manifest.json').exists():
        verify_inputs()
        print(json.dumps(read(PASS / 'manifest.json')['missing_annotations']))
        return
    raw = {s: read(PROGRAM / 'stages' / s / 'raw-pairs.json') for s in {p[0] for p in PARTITIONS}}
    datasets = {}; partitions = []; inputs = {}
    for stage, phase, who in PARTITIONS:
        directory = PROGRAM / 'stages' / stage
        file = directory / 'analyses' / (phase + '-' + who + '.json')
        old = read(file)['ratings']
        rows = [r for r in pairs(raw[stage]) if
                (r['phase'].startswith(phase + '-') if stage.startswith('03-') else
                 r['phase'] in ('locked_test', 'long', 'replication', 'random_controls') if phase == 'final' else r['phase'] == phase)]
        assert set(old) <= {r['id'] for r in rows}
        missing = sorted([r for r in rows if r['id'] not in old], key=lambda r: identity({'phase': phase, 'who': who, 'id': r['id']}))
        key = partition_id(stage, phase, who)
        datasets[key] = missing
        partitions.append({'id': key, 'stage': stage, 'phase': phase, 'reviewer': who,
                           'assigned': len(rows), 'retained': len(old), 'missing': len(missing),
                           'input_rows_sha256': identity(missing),
                           'missing_ids': [r['id'] for r in missing]})
        inputs[str(file.relative_to(ROOT)).replace('\\', '/')] = sha(file)
    for stage in raw:
        d = PROGRAM / 'stages' / stage
        for name in ('manifest.json', 'raw-pairs.json', 'outcomes.json', 'projection-provenance.json', 'frozen-finalists.json'):
            if (d / name).exists(): inputs[(d / name).relative_to(ROOT).as_posix()] = sha(d / name)
    for folder in ('codex', 'codex-confirm'):
        for f in sorted((PROGRAM / folder).glob('*')):
            if f.is_file(): inputs[f.relative_to(ROOT).as_posix()] = sha(f)
    inputs['site-source/catalogue.json'] = sha(ROOT / 'site-source/catalogue.json')
    write(PASS / 'dataset.json', datasets)
    write(PASS / 'retained-input-hashes.json', inputs)
    manifest = {'pass': PASS.name, 'parent_programme': PROGRAM.name, 'registered_utc': stamp(),
        'authorization': 'User authorized a separately budgeted review-only pass on saved responses on 29 November 2026, followed by catalogue/repository publication and durable logging.',
        'limits': LIMITS, 'models': MODELS, 'reasoning_effort': 'medium',
        'rubric': 'lfm-inquiry-ratings.v2', 'instruction_sha256': hashlib.sha256(review_v2.INSTRUCTION.encode()).hexdigest(),
        'schema_sha256': identity(review_v2.schema()), 'dataset_sha256': sha(PASS / 'dataset.json'),
        'retained_input_index_sha256': sha(PASS / 'retained-input-hashes.json'),
        'sources': {f: sha(ROOT / f) for f in source_files()}, 'partitions': partitions,
        'missing_annotations': {who: sum(p['missing'] for p in partitions if p['reviewer'] == who) for who in MODELS},
        'policy': {'generation_jobs': 0, 'accepted_old_labels': 'Preserve byte-identical; fill only registered missing case/reviewer slots.',
          'round_batch_sizes': [16, 8, 1], 'maximum_new_assessments_per_missing_slot': 3,
          'row_acceptance': 'First strictly valid row in request order. Never repair a quote, evidence ID or label. Never rereview an accepted row.',
          'provider_failure': 'Stop launching requests on quota, usage-limit or authentication failures. Retain in-flight evidence and every consumed attempt.',
          'concurrency': 'At most two total requests, one per reviewer; the first actual batch from each reviewer is a sequential availability check, not a synthetic probe.',
          'heldout_interpretation': 'This is completion after numerical inspection, not new blinded data collection or a new locked test. No selection, gate, threshold or rubric changes.',
          'public_registration_required': True, 'request_timeout_seconds': 720, 'minimum_free_disk_gib': 2,
          'template_groups': 'Only groups in completely valid whole replies are retained; they remain descriptive and do not alter pointwise quality labels.'}}
    freeze(PASS / 'manifest.json', manifest)
    emit('registered', missing=manifest['missing_annotations'], request_limits=LIMITS)


def verify_inputs(catalogue=True):
    m = read(PASS / 'manifest.json')
    assert m['limits'] == LIMITS and m['models'] == MODELS
    assert m['instruction_sha256'] == hashlib.sha256(review_v2.INSTRUCTION.encode()).hexdigest()
    assert m['schema_sha256'] == identity(review_v2.schema())
    for f, h in m['sources'].items(): assert sha(ROOT / f) == h, 'Frozen review source changed: ' + f
    assert sha(PASS / 'dataset.json') == m['dataset_sha256']
    assert sha(PASS / 'retained-input-hashes.json') == m['retained_input_index_sha256']
    for f, h in read(PASS / 'retained-input-hashes.json').items():
        if not catalogue and f == 'site-source/catalogue.json': continue
        assert sha(ROOT / f) == h, 'Retained evidence changed: ' + f
    return m


@contextmanager
def worker_lock():
    import msvcrt
    path = PASS / 'worker.lock'; path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a+b') as stream:
        if stream.tell() == 0: stream.write(b'0'); stream.flush()
        stream.seek(0); msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        try: yield
        finally: stream.seek(0); msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)


def folder(who):
    return PASS / ('codex' if who == 'Terra' else 'codex-confirm')


def requests(who):
    return len(list(folder(who).glob('*.attempt-*.request.json')))


def accept_saved(who, bundle):
    key = acceptance.key_for(bundle, MODELS[who]); out = folder(who)
    wire, mapping = review_v2.transport.compact(bundle)
    # The frozen compact/expand functions live in review_v1, injected into transport_v2.
    assert read(out / (key + '.wire.json')) == wire
    assert read(out / (key + '.reference-map.json')) == mapping
    accepted = {}; rejected = []; whole = False; groups = []
    try:
        raw, response = acceptance.execution(out, key, 1)
        accepted, rejected = acceptance.valid_rows(raw, wire, mapping)
        try:
            review_v2.validate(raw, wire); whole = True
            groups = review_v2.transport.expand(raw, mapping)['template_groups']
        except Exception: pass
        for case, item in accepted.items():
            item.update(source_bundle_key=key, source_attempt=1, raw_response_sha256=sha(response), source_requested_model=MODELS[who])
    except Exception as error:
        rejected.append({'execution_unavailable': True, 'error_type': type(error).__name__, 'error_sha256': identity(str(error))})
    record = {'schema': 'lfm-review-only-acceptance.v1', 'namespace': bundle['namespace'], 'requested_model': MODELS[who],
              'source_bundle_key': key, 'whole_bundle_accepted': whole, 'accepted_rows': list(accepted.values()),
              'missing_ids': sorted({r['id'] for r in bundle['rows']} - set(accepted)), 'rejected': rejected,
              'template_groups': groups}
    write(PASS / 'accepted-bundles' / (key + '.json'), record)
    return record


def execute(who, bundle):
    key = acceptance.key_for(bundle, MODELS[who]); out = folder(who); out.mkdir(parents=True, exist_ok=True)
    wire, mapping = review_v2.transport.compact(bundle); stem = out / (key + '.attempt-1')
    request = Path(str(stem) + '.request.json')
    if request.exists(): return accept_saved(who, bundle)
    with GUARD:
        if STOP.is_set(): raise RuntimeError('Provider stop is active; no further request launched')
        assert requests(who) < LIMITS[who], 'New review-only request ceiling reached'
        assert shutil.disk_usage(ROOT).free / 1024**3 >= 2, 'Disk reserve reached'
        for suffix, data in [('bundle', bundle), ('wire', wire), ('reference-map', mapping), ('schema', review_v2.schema())]:
            freeze(out / (key + '.' + suffix + '.json'), data)
        cli = shutil.which('codex'); assert cli
        workspace = out / 'evidence-only' / key; workspace.mkdir(parents=True, exist_ok=True)
        command = [cli, 'exec', '--model', MODELS[who], '-c', 'model_reasoning_effort="medium"', '--ignore-user-config',
                   '--ephemeral', '--sandbox', 'read-only', '--skip-git-repo-check', '--cd', str(workspace), '--json',
                   '--output-schema', str(out / (key + '.schema.json')), '--output-last-message', str(stem) + '.response.json', '-']
        prompt = review_v2.INSTRUCTION + '\nEVIDENCE:\n' + json.dumps(wire, ensure_ascii=False)
        write(request, {'command': command, 'requested_model': MODELS[who], 'reasoning_effort': 'medium',
              'cli_version': read(PASS / 'runtime.json')['cli_version'], 'started_utc': stamp(),
              'prompt_sha256': hashlib.sha256(prompt.encode()).hexdigest(), 'pass_manifest_sha256': sha(PASS / 'manifest.json')})
    code = None; stdout = ''; stderr = ''; timed_out = False
    try:
        result = subprocess.run(command, input=prompt, text=True, encoding='utf-8', capture_output=True,
                                timeout=720, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        code, stdout, stderr = result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired as error:
        timed_out = True
        stdout = error.stdout or ''; stderr = error.stderr or ''
        if isinstance(stdout, bytes): stdout = stdout.decode('utf-8', errors='replace')
        if isinstance(stderr, bytes): stderr = stderr.decode('utf-8', errors='replace')
    except Exception as error:
        stderr = type(error).__name__ + ': ' + str(error)
    Path(str(stem) + '.events.jsonl').write_text(stdout, encoding='utf-8')
    Path(str(stem) + '.stderr.log').write_text(stderr, encoding='utf-8')
    write(Path(str(stem) + '.execution.json'), {'returncode': code, 'timed_out': timed_out, 'finished_utc': stamp()})
    record = accept_saved(who, bundle)
    if code != 0 and PROVIDER_ERROR.search(stderr + '\n' + stdout):
        STOP.set()
        write(PASS / 'provider-halt.json', {'reviewer': who, 'bundle_key': key, 'timestamp_utc': stamp(),
             'request_file': request.relative_to(ROOT).as_posix(), 'stderr_sha256': sha(Path(str(stem) + '.stderr.log')),
             'reason': 'Provider quota, usage-limit or authentication failure; no further requests are authorized by this execution.'})
        emit('needs_attention_provider_limit', reviewer=who, attempted={w: requests(w) for w in MODELS})
        raise RuntimeError('Provider limit/authentication failure; evidence saved and launch loop stopped')
    return record


def overlays():
    with GUARD:
        return _overlays()


def _overlays():
    """Rebuild only from accepted strict rows; old annotation objects stay identical."""
    m = read(PASS / 'manifest.json'); datasets = read(PASS / 'dataset.json')
    slot = {(p['reviewer'], case): p for p in m['partitions'] for case in p['missing_ids']}
    new = {}
    for file in sorted((PASS / 'accepted-bundles').glob('*.json')):
        record = read(file); who = 'Sol' if record['requested_model'] == MODELS['Sol'] else 'Terra'
        for item in record['accepted_rows']:
            case = item['annotation']['id']; assert (who, case) in slot
            assert (who, case) not in new, 'An accepted slot was reviewed again'
            new[who, case] = {**item['annotation'], 'review_input_sha256': item['source_bundle_key'],
                 'source_attempt': 1, 'acceptance_protocol': 'lfm-review-only.v1', 'review_pass': PASS.name}
    coverage = []
    for p in m['partitions']:
        old = read(PROGRAM / 'stages' / p['stage'] / 'analyses' / (p['phase'] + '-' + p['reviewer'] + '.json'))['ratings']
        additions = {case: new[p['reviewer'], case] for case in p['missing_ids'] if (p['reviewer'], case) in new}
        assert not set(old) & set(additions)
        missing = [case for case in p['missing_ids'] if case not in additions]
        value = {'ratings': {**old, **additions}, 'gaps': [{'ids': missing, 'reason': 'No strictly valid new annotation within registered review-only limits'}] if missing else [],
                 'retained_old_annotations': len(old), 'new_annotations': len(additions), 'pass_manifest_sha256': sha(PASS / 'manifest.json')}
        write(PASS / 'analyses' / p['stage'] / (p['phase'] + '-' + p['reviewer'] + '.json'), value)
        coverage.append({k: p[k] for k in ('id', 'stage', 'phase', 'reviewer', 'assigned', 'retained')} |
                        {'new': len(additions), 'reviewed': len(value['ratings']), 'missing': len(missing)})
    write(PASS / 'coverage.json', {'partitions': coverage, 'new_accepted': len(new),
        'missing': sum(p['missing'] for p in coverage), 'requests': {who: requests(who) for who in MODELS}})
    return coverage


def planned_batches(p, round_index):
    file = PASS / 'batches' / (p['id'] + '-round-' + str(round_index) + '.json')
    if file.exists(): return read(file)
    coverage = overlays()
    merged = read(PASS / 'analyses' / p['stage'] / (p['phase'] + '-' + p['reviewer'] + '.json'))['ratings']
    ids = [case for case in p['missing_ids'] if case not in merged]
    size = [16, 8, 1][round_index]
    return freeze(file, [ids[i:i + size] for i in range(0, len(ids), size)])


def run_partition(p, first_only=False):
    lookup = {r['id']: r for r in read(PASS / 'dataset.json')[p['id']]}
    for round_index in range(3):
        for index, ids in enumerate(planned_batches(p, round_index)):
            if STOP.is_set(): return
            bundle = {'namespace': PASS.name + '__' + p['id'] + '__round' + str(round_index) + '__batch' + str(index),
                      'rows': [lookup[case] for case in ids]}
            execute(p['reviewer'], bundle)
            with GUARD:
                coverage = overlays()
                emit('reviewing', partition=p['id'], round=round_index, batch=index,
                     new_accepted=sum(c['new'] for c in coverage), remaining=sum(c['missing'] for c in coverage),
                     requests={who: requests(who) for who in MODELS})
            if first_only: return


def audit():
    m = verify_inputs(catalogue=False); expected = set(); per_slot = {}
    dataset = read(PASS / 'dataset.json')
    for p in m['partitions']:
        assert identity(dataset[p['id']]) == p['input_rows_sha256']
        assert {r['id'] for r in dataset[p['id']]} == set(p['missing_ids'])
        expected.update((p['reviewer'], case) for case in p['missing_ids'])
    for who in MODELS:
        assert requests(who) <= LIMITS[who]
        for request in folder(who).glob('*.attempt-1.request.json'):
            key = request.name.removesuffix('.attempt-1.request.json'); bundle = read(folder(who) / (key + '.bundle.json'))
            assert key == acceptance.key_for(bundle, MODELS[who])
            for row in bundle['rows']:
                slot = (who, row['id']); assert slot in expected
                per_slot[slot] = per_slot.get(slot, 0) + 1
                p = next(p for p in m['partitions'] if p['reviewer'] == who and row['id'] in p['missing_ids'])
                assert row == next(r for r in dataset[p['id']] if r['id'] == row['id'])
            before = read(PASS / 'accepted-bundles' / (key + '.json'))
            assert accept_saved(who, bundle) == before
    assert all(n <= 3 for n in per_slot.values())
    coverage = overlays()
    result = {'passed': True, 'checked_utc': stamp(), 'manifest_sha256': sha(PASS / 'manifest.json'),
              'new_requests': {who: requests(who) for who in MODELS}, 'new_accepted': sum(c['new'] for c in coverage),
              'missing': sum(c['missing'] for c in coverage), 'assessment_complete': all(c['missing'] == 0 for c in coverage),
              'retained_inputs_unchanged': True, 'generation_jobs': 0, 'partitions': coverage,
              'scope': 'Raw execution/schema/quote replay, registered missing-slot membership, preserved old evidence and separate request ceilings. Semantic labels remain model judgments.'}
    write(PASS / 'audit.json', result)
    print(json.dumps(result), flush=True)
    return result


def run():
    with worker_lock():
        m = verify_inputs()
        receipt = read(PASS / 'preregistration-receipt.json')
        assert receipt['manifest_sha256'] == sha(PASS / 'manifest.json') and receipt['pages_verified']
        runtime = {'cli_version': subprocess.check_output([shutil.which('codex'), '--version'], text=True, encoding='utf-8').strip(), 'python_version': os.sys.version}
        freeze(PASS / 'runtime.json', runtime)
        emit('running', request_limits=LIMITS, generation_jobs=0)
        # Actual pending batches test access without wasting calls on synthetic probes.
        for who in MODELS:
            run_partition(next(p for p in m['partitions'] if p['reviewer'] == who), first_only=True)
        def worker(who):
            for p in m['partitions']:
                if p['reviewer'] == who:
                    run_partition(p)
        try:
            with ThreadPoolExecutor(max_workers=2) as pool:
                list(pool.map(worker, MODELS))
        except BaseException:
            STOP.set()
            with GUARD: overlays()
            raise
        result = audit()
        emit('assessments_complete' if result['assessment_complete'] else 'review_limits_reached',
             new_accepted=result['new_accepted'], missing=result['missing'], requests=result['new_requests'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['freeze', 'run', 'audit']); args = parser.parse_args()
    {'freeze': freeze_plan, 'run': run, 'audit': audit}[args.action]()
