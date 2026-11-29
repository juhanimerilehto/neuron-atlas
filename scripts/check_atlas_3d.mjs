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
  for (const [, asset] of html.matchAll(/(?:src|href)="([^"#]+)"/g)) {
    if (asset.startsWith('http')) continue;
    await get(asset);
  }

  const catalogue = await (await get('catalogue.json')).json();
  const jsSource = await (await get('atlas-3d.js')).text();

  const ctx = vm.createContext({window: {}, console});
  vm.runInContext(jsSource, ctx);
  const api = ctx.window.Atlas3D;
  assert.ok(api, 'Atlas3D helper exports must be defined');

  // Verify layout coordinates are finite across all families and both layout modes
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

  // Verify LFM paired view has multi-site pair arcs and original<->abliterated twin bridges
  const lfmFam = api.MODEL_FAMILIES.find(f => f.id === 'lfm');
  const lfmRecords = catalogue.records.filter(r => lfmFam.models.includes(r.model));
  const lfmPos = api.computeLayout(lfmRecords, 'lfm', 'stack');
  const lfmNodes = lfmRecords.map(record => ({record, ...lfmPos.get(record.id)}));
  const arcs = api.buildPairArcs(lfmNodes, 'lfm', 'stack');
  const bridges = api.buildTwinBridges(lfmNodes, 'lfm', 'stack');
  assert.equal(arcs.length, 16, 'Expected 16 unique cross-layer pair arcs across LFM checkpoints');
  assert.ok(bridges.length >= 15, `Expected paired Original<->Abliterated twin bridges, got ${bridges.length}`);

  // Verify all curated landmarks resolve to real measured records
  for (const [key, lm] of Object.entries(api.LANDMARKS)) {
    const hit = catalogue.records.find(r => r.id === lm.id)
      || (lm.fallbackPrefix && catalogue.records.find(r => r.id.startsWith(lm.fallbackPrefix) && (r.intervention_sites || []).length > 1));
    assert.ok(hit, `Landmark ${key} must resolve to a real catalogue record`);
  }

  console.log(`Verified 3D Atlas (${catalogue.records.length} records, ${arcs.length} LFM pair arcs, ${bridges.length} twin bridges, ${Object.keys(api.LANDMARKS).length} landmarks).`);
} finally {
  server.closeAllConnections();
  server.close();
}
