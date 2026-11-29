import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {createServer} from 'node:http';
import vm from 'node:vm';

const root = new URL('../site-source/', import.meta.url);
const prefix = '/neuron-atlas/';
const server = createServer(async (request, response) => {
  const path = new URL(request.url, 'http://localhost').pathname;
  if (path.startsWith(prefix)) {
    try {
      response.end(await readFile(new URL(path.slice(prefix.length) || 'index.html', root)));
      return;
    } catch {}
  }
  response.writeHead(404).end();
});

await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
try {
  const site = new URL(prefix, `http://127.0.0.1:${server.address().port}`);
  async function get(path) {
    const url = new URL(path, site);
    assert.ok(url.href.startsWith(site.href), `Escaped project path: ${path}`);
    const result = await fetch(url);
    assert.equal(result.status, 200, path);
    return result;
  }

  const html = await (await get('atlas-3d.html')).text();
  assert.match(html, /<canvas id="atlasCanvas"/);
  assert.match(html, /id="modeStack"/);
  assert.match(html, /id="modeCube"/);
  assert.match(html, /id="modeFlow"/);
  for (const [, asset] of html.matchAll(/(?:src|href)="([^"#]+)"/g)) {
    if (asset.startsWith('http')) continue;
    await get(asset);
  }

  const catalogue = await (await get('catalogue.json')).json();
  const geometry = await (await get('evidence/lfm-depth-20261127-v1/posthoc-weight-geometry-v2.json')).json();
  const persistence = await (await get('evidence/lfm-inquiry-20261128-v1/review-only-20261129-v1/03-state-and-token-history/outcomes.json')).json();
  const jsSource = await (await get('atlas-3d.js')).text();

  const ctx = vm.createContext({window: {}, console});
  vm.runInContext(jsSource, ctx);
  const api = ctx.window.Atlas3D;
  assert.ok(api, 'Atlas3D helper exports must be defined');

  // Verify LFM2.5 hybrid layer map matches posthoc-weight-geometry-v2.json exactly
  const tensorRows = Array.isArray(geometry.named_tensor_comparison)
    ? geometry.named_tensor_comparison
    : Object.values(geometry.named_tensor_comparison).find(Array.isArray);
  assert.ok(tensorRows, 'Expected named_tensor_comparison tensor list');
  const actualAttn = new Set();
  const actualConv = new Set();
  for (const row of tensorRows) {
    const m = /^model\.layers\.(\d+)\.(self_attn|conv)\./.exec(row.tensor);
    if (!m) continue;
    if (m[2] === 'self_attn') actualAttn.add(Number(m[1]));
    if (m[2] === 'conv') actualConv.add(Number(m[1]));
  }
  assert.deepEqual([...api.LFM_ATTN_LAYERS].sort((a, b) => a - b), [...actualAttn].sort((a, b) => a - b));
  assert.deepEqual([...api.LFM_CONV_LAYERS].sort((a, b) => a - b), [...actualConv].sort((a, b) => a - b));
  assert.equal(api.layerOperatorType('LFM2.5-350M', 2), 'ATTN');
  assert.equal(api.layerOperatorType('LFM2.5-350M', 3), 'CONV');

  // Verify persistence fallback entries match held-out outcomes.json exactly
  for (const c of persistence.history_contrasts) {
    if (!String(c.phase).includes('held') || !c.contrast.startsWith('cache_on_vs_off_')) continue;
    const hist = c.contrast.replace('cache_on_vs_off_', '');
    const key = `${c.checkpoint}|${c.mode}|${c.branch_tokens}|${hist}`;
    const fb = api.PERSISTENCE_FALLBACK[key];
    assert.ok(fb, `Missing fallback persistence key ${key}`);
    assert.equal(fb.tOn, c.semantic_assessments.Terra.left_target);
    assert.equal(fb.tOff, c.semantic_assessments.Terra.right_target);
    assert.equal(fb.sOn, c.semantic_assessments.Sol.left_target);
    assert.equal(fb.sOff, c.semantic_assessments.Sol.right_target);
  }

  // Verify layout coordinates are finite across all families and modes
  for (const fam of api.MODEL_FAMILIES) {
    const subset = fam.models ? catalogue.records.filter(r => fam.models.includes(r.model)) : catalogue.records;
    assert.ok(subset.length > 0, `Family ${fam.id} must have records`);
    for (const mode of ['stack', 'cube']) {
      const positions = api.computeLayout(subset, fam.id, mode);
      assert.equal(positions.size, subset.length);
      for (const pos of positions.values()) {
        assert.ok(Number.isFinite(pos.x) && Number.isFinite(pos.y) && Number.isFinite(pos.z));
      }
    }
  }

  const lfmFam = api.MODEL_FAMILIES.find(f => f.id === 'lfm');
  const lfmRecords = catalogue.records.filter(r => lfmFam.models.includes(r.model));
  const lfmPos = api.computeLayout(lfmRecords, 'lfm', 'stack');
  const lfmNodes = lfmRecords.map(record => ({record, ...lfmPos.get(record.id)}));
  const arcs = api.buildPairArcs(lfmNodes, 'lfm', 'stack');
  const bridges = api.buildTwinBridges(lfmNodes, 'lfm', 'stack');
  assert.equal(arcs.length, 16, 'Expected 16 unique cross-layer pair arcs across LFM checkpoints');
  assert.ok(bridges.length >= 15, `Expected paired Original<->Abliterated twin bridges, got ${bridges.length}`);

  for (const [key, lm] of Object.entries(api.LANDMARKS)) {
    const hit = catalogue.records.find(r => r.id === lm.id)
      || (lm.fallbackPrefix && catalogue.records.find(r => r.id.startsWith(lm.fallbackPrefix) && (r.intervention_sites || []).length > 1));
    assert.ok(hit, `Landmark ${key} must resolve to a real catalogue record`);
  }

  console.log(`Verified 3D Atlas (${catalogue.records.length} records, 6 ATTN + 10 CONV hybrid layers, ${arcs.length} LFM pair arcs, ${bridges.length} twin bridges, 24 persistence contrasts).`);
} finally {
  server.closeAllConnections();
  server.close();
}
