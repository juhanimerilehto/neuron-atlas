(function () {
  'use strict';

  const MODEL_FAMILIES = [
    {
      id: 'lfm',
      label: 'LFM2.5-350M Paired',
      short: 'LFM2.5',
      models: ['LFM2.5-350M', 'LFM2.5-350M-abliterated (s3nh)'],
      originalModel: 'LFM2.5-350M',
      abliteratedModel: 'LFM2.5-350M-abliterated (s3nh)',
      paired: true,
      layerCount: 16,
      mlpWidth: 4608,
      w2EditedRange: [10, 15],
    },
    {
      id: 'all',
      label: 'All Models',
      short: 'All',
      models: null,
      paired: false,
      layerCount: 30,
      mlpWidth: 8192,
    },
    {
      id: 'qwen17',
      label: 'Qwen3-1.7B',
      short: 'Qwen 1.7B',
      models: ['Qwen3-1.7B'],
      paired: false,
      layerCount: 28,
      mlpWidth: 6144,
    },
    {
      id: 'qwen06',
      label: 'Qwen3-0.6B Paired',
      short: 'Qwen 0.6B',
      models: ['Qwen3-0.6B', 'Huihui-Qwen3-0.6B-abliterated-v2'],
      originalModel: 'Qwen3-0.6B',
      abliteratedModel: 'Huihui-Qwen3-0.6B-abliterated-v2',
      paired: true,
      layerCount: 28,
      mlpWidth: 3072,
    },
    {
      id: 'llama',
      label: 'Llama-3.2-1B Paired',
      short: 'Llama 1B',
      models: ['Llama-3.2-1B-Instruct', 'Llama-3.2-1B-Instruct-abliterated (ai-anytime)'],
      originalModel: 'Llama-3.2-1B-Instruct',
      abliteratedModel: 'Llama-3.2-1B-Instruct-abliterated (ai-anytime)',
      paired: true,
      layerCount: 16,
      mlpWidth: 8192,
    },
    {
      id: 'granite',
      label: 'Granite-4.0-350M',
      short: 'Granite',
      models: ['Granite-4.0-350M'],
      paired: false,
      layerCount: 28,
      mlpWidth: 2048,
    },
    {
      id: 'smollm',
      label: 'SmolLM2-135M',
      short: 'SmolLM2',
      models: ['SmolLM2-135M-Instruct'],
      paired: false,
      layerCount: 30,
      mlpWidth: 1536,
    },
  ];

  const MODEL_DEFAULTS = {
    'LFM2.5-350M': { layerCount: 16, mlpWidth: 4608, abliterated: false },
    'LFM2.5-350M-abliterated (s3nh)': { layerCount: 16, mlpWidth: 4608, abliterated: true },
    'Qwen3-1.7B': { layerCount: 28, mlpWidth: 6144, abliterated: false },
    'Qwen3-0.6B': { layerCount: 28, mlpWidth: 3072, abliterated: false },
    'Huihui-Qwen3-0.6B-abliterated-v2': { layerCount: 28, mlpWidth: 3072, abliterated: true },
    'Llama-3.2-1B-Instruct': { layerCount: 16, mlpWidth: 8192, abliterated: false },
    'Llama-3.2-1B-Instruct-abliterated (ai-anytime)': { layerCount: 16, mlpWidth: 8192, abliterated: true },
    'Granite-4.0-350M': { layerCount: 28, mlpWidth: 2048, abliterated: false },
    'SmolLM2-135M-Instruct': { layerCount: 30, mlpWidth: 1536, abliterated: false },
  };

  const CATEGORY_COLORS = {
    dark: {
      Language: '#a48bd4',
      Structure: '#ef7646',
      Knowledge: '#7cb272',
      Style: '#6aa7cc',
      Other: '#c8c4b4',
    },
    light: {
      Language: '#7c66a4',
      Structure: '#dc5d2f',
      Knowledge: '#537c4d',
      Style: '#467491',
      Other: '#6f7568',
    },
  };

  const LANDMARKS = {
    'lfm-geopolitical': {
      family: 'lfm',
      id: 'lfm-depth-20261127-v1-01-confirm-p9-original-L2-N3420',
      label: 'L2 N3420 · Geopolitics',
    },
    'lfm-workshop': {
      family: 'lfm',
      id: 'paired-lfm25-350m-v1-original-L3-N2589',
      label: 'L3 N2589 · Workshop',
    },
    'lfm-pair': {
      family: 'lfm',
      id: 'lfm-inquiry-20261128-v1-02-language-topic-map-original-L2-N3420-p9--L1-N4341-n12',
      fallbackPrefix: 'lfm-inquiry-20261128-v1-02-language-topic-map-original',
      label: 'L2+L1 · Pair Arc',
    },
    'lfm-progress': {
      family: 'lfm',
      id: 'paired-lfm25-350m-v1-original-L5-N4206',
      label: 'L5 N4206 · Progress',
    },
    'qwen-lang': {
      family: 'qwen17',
      id: 'exhaust-qwen-v1-s03-L17-N668',
      label: 'Qwen · L17 N668',
    },
    'llama-firstperson': {
      family: 'llama',
      id: 'paired-llama32-1b-v1-original-L0-N4395',
      label: 'Llama · L0 N4395',
    },
    'granite-echo': {
      family: 'granite',
      id: 'granite40-350m-v1-original-L0-N432',
      label: 'Granite · L0 N432',
    },
  };

  const esc = (s) =>
    String(s ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');

  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const lerp = (a, b, t) => a + (b - a) * t;

  function isPassed(r) {
    return Boolean((r.paired_gate && r.paired_gate.passed) || r.state === 'Passed stability screen');
  }

  function isAbliterated(r) {
    const info = MODEL_DEFAULTS[r.model];
    return info ? info.abliterated : /abliterated/i.test(r.model || '');
  }

  function normalizedEffect(r) {
    if (r.score_axes && typeof r.score_axes.change === 'number') {
      return clamp(r.score_axes.change / 4, 0, 1);
    }
    if (typeof r.effect === 'number' && Number.isFinite(r.effect)) {
      if (r.model === 'SmolLM2-135M-Instruct') {
        return clamp(Math.abs(r.effect) / 40, 0.08, 1);
      }
      return clamp(r.effect / 4, 0, 1);
    }
    return 0.35;
  }

  function normalizedCoherence(r) {
    if (r.score_axes && typeof r.score_axes.coherence === 'number') {
      return clamp(r.score_axes.coherence / 4, 0, 1);
    }
    if (r.paired_gate && r.paired_gate.primary && typeof r.paired_gate.primary.coherence === 'number') {
      return clamp(r.paired_gate.primary.coherence / 4, 0, 1);
    }
    if (r.pointwise_metrics && r.pointwise_metrics.Terra && r.pointwise_metrics.n > 0) {
      const readable = r.pointwise_metrics.Terra.readable;
      if (typeof readable === 'number') return clamp(readable / r.pointwise_metrics.n, 0, 1);
    }
    if (isPassed(r)) return 0.92;
    if (r.state === 'Extreme mode observed') return 0.72;
    if (r.state === 'Tested observation') return 0.62;
    if (r.state === 'Validation observation') return 0.55;
    return 0.42;
  }

  function layerMeta(r) {
    const def = MODEL_DEFAULTS[r.model] || { layerCount: 28, mlpWidth: 4608 };
    const layerCount = r.layer_count || def.layerCount;
    const mlpWidth = r.mlp_width || def.mlpWidth;
    const layer = typeof r.layer === 'number' ? r.layer : 0;
    const neuron = typeof r.neuron === 'number' ? r.neuron : 0;
    return {
      layer,
      layerCount,
      layerNorm: layerCount > 1 ? layer / (layerCount - 1) : 0.5,
      neuron,
      mlpWidth,
      neuronNorm: mlpWidth > 1 ? neuron / (mlpWidth - 1) : 0.5,
    };
  }

  function findFamily(id) {
    return MODEL_FAMILIES.find((f) => f.id === id) || MODEL_FAMILIES[0];
  }

  function computeLayout(records, familyId, layoutMode) {
    const family = findFamily(familyId);
    const byCoord = new Map();
    records.forEach((r) => {
      const key = `${r.model}|${r.layer}|${r.neuron}`;
      if (!byCoord.has(key)) byCoord.set(key, []);
      byCoord.get(key).push(r);
    });

    // Sort each coordinate cluster so stability-passed and canonical profiles sit at the exact anchor.
    byCoord.forEach((group) => {
      group.sort((a, b) => {
        const pa = isPassed(a) ? 1 : 0;
        const pb = isPassed(b) ? 1 : 0;
        if (pa !== pb) return pb - pa;
        const sa = (a.intervention_sites && a.intervention_sites.length > 1) ? 1 : 0;
        const sb = (b.intervention_sites && b.intervention_sites.length > 1) ? 1 : 0;
        if (sa !== sb) return sa - sb;
        return normalizedEffect(b) - normalizedEffect(a);
      });
    });

    const positions = new Map();
    const goldenAngle = 2.399963229728653;

    byCoord.forEach((group) => {
      const n = group.length;
      group.forEach((r, idx) => {
        const m = layerMeta(r);
        const eff = normalizedEffect(r);
        const coh = normalizedCoherence(r);

        let x, y, z, anchorX, anchorY, anchorZ;

        if (layoutMode === 'cube') {
          // Effect x Coherence x Layer cube
          anchorX = (m.layerNorm - 0.5) * 2.15;
          anchorY = (eff - 0.5) * 2.0;
          anchorZ = (coh - 0.5) * 2.0;
          if (idx === 0) {
            x = anchorX;
            y = anchorY;
            z = anchorZ;
          } else {
            const rad = 0.032 + 0.012 * Math.sqrt(idx);
            const theta = idx * goldenAngle;
            x = anchorX + Math.cos(theta) * rad;
            y = anchorY + Math.sin(theta * 1.3) * rad * 0.55;
            z = anchorZ + Math.sin(theta) * rad;
          }
        } else {
          // Architectural Transformer Stack
          const layerFrac = family.id === 'all' ? m.layerNorm : (family.layerCount > 1 ? m.layer / (family.layerCount - 1) : 0.5);
          anchorX = (m.neuronNorm - 0.5) * 2.2;
          anchorY = (layerFrac - 0.5) * 2.2;
          if (family.paired) {
            const side = isAbliterated(r) ? -0.58 : 0.58;
            anchorZ = side + (eff - 0.5) * 0.24;
          } else {
            anchorZ = (eff - 0.5) * 1.25;
          }

          if (idx === 0) {
            x = anchorX;
            y = anchorY;
            z = anchorZ;
          } else {
            const rad = 0.038 + 0.0155 * Math.sqrt(idx);
            const theta = idx * goldenAngle;
            x = anchorX + Math.cos(theta) * rad;
            y = anchorY + ((idx % 3) - 1) * 0.011;
            z = anchorZ + Math.sin(theta) * rad * 0.85;
          }
        }

        positions.set(r.id, {
          x,
          y,
          z,
          anchorX,
          anchorY,
          anchorZ,
          clusterIndex: idx,
          clusterSize: n,
          layerNorm: m.layerNorm,
        });
      });
    });

    return positions;
  }

  function buildPairArcs(visibleNodes, familyId, layoutMode) {
    if (layoutMode !== 'stack') return [];
    const family = findFamily(familyId);
    const seen = new Set();
    const arcs = [];

    visibleNodes.forEach((node) => {
      const r = node.record;
      const sites = r.intervention_sites;
      if (!Array.isArray(sites) || sites.length < 2) return;
      const a = sites[0];
      const b = sites[1];
      const key = `${r.model}|${a.layer}:${a.neuron}-${b.layer}:${b.neuron}`;
      if (seen.has(key)) return;
      seen.add(key);

      const def = MODEL_DEFAULTS[r.model] || { layerCount: 16, mlpWidth: 4608 };
      const lc = r.layer_count || def.layerCount;
      const mw = r.mlp_width || def.mlpWidth;
      const sideZ = family.paired ? (isAbliterated(r) ? -0.58 : 0.58) : 0.15;

      const ax = (a.neuron / (mw - 1) - 0.5) * 2.2;
      const ay = (a.layer / (lc - 1) - 0.5) * 2.2;
      const bx = (b.neuron / (mw - 1) - 0.5) * 2.2;
      const by = (b.layer / (lc - 1) - 0.5) * 2.2;

      const bowSign = isAbliterated(r) ? -1 : 1;
      const span = Math.hypot(bx - ax, by - ay);
      const midZ = sideZ + bowSign * (0.28 + span * 0.34);

      arcs.push({
        key,
        model: r.model,
        abliterated: isAbliterated(r),
        a,
        b,
        p0: [ax, ay, sideZ],
        p1: [(ax + bx) * 0.5, (ay + by) * 0.5, midZ],
        p2: [bx, by, sideZ],
        recordIds: visibleNodes
          .filter((n) => {
            const s = n.record.intervention_sites;
            return (
              n.record.model === r.model &&
              Array.isArray(s) &&
              s.length >= 2 &&
              s[0].layer === a.layer &&
              s[0].neuron === a.neuron &&
              s[1].layer === b.layer &&
              s[1].neuron === b.neuron
            );
          })
          .map((n) => n.record.id),
      });
    });

    return arcs;
  }

  function buildTwinBridges(visibleNodes, familyId, layoutMode) {
    if (layoutMode !== 'stack') return [];
    const family = findFamily(familyId);
    if (!family.paired) return [];

    const origMap = new Map();
    const ablMap = new Map();
    visibleNodes.forEach((n) => {
      if (n.clusterIndex !== 0) return;
      const k = `${n.record.layer}|${n.record.neuron}`;
      if (isAbliterated(n.record)) ablMap.set(k, n);
      else origMap.set(k, n);
    });

    const bridges = [];
    origMap.forEach((origNode, key) => {
      const ablNode = ablMap.get(key);
      if (ablNode) {
        bridges.push({
          key,
          orig: origNode,
          abl: ablNode,
          passedEither: isPassed(origNode.record) || isPassed(ablNode.record),
        });
      }
    });
    return bridges;
  }

  // Export testable pure helpers for Node verification
  const exportsObj = {
    MODEL_FAMILIES,
    LANDMARKS,
    computeLayout,
    buildPairArcs,
    buildTwinBridges,
    isPassed,
    isAbliterated,
    normalizedEffect,
    normalizedCoherence,
  };

  if (typeof window !== 'undefined') {
    window.Atlas3D = exportsObj;
  }

  if (typeof document === 'undefined' || !document.getElementById('atlasCanvas')) {
    return;
  }

  // --- Interactive Browser App ---
  const canvas = document.getElementById('atlasCanvas');
  const ctx = canvas.getContext('2d');
  const hudStat = document.getElementById('hudStat');
  const hoverTip = document.getElementById('hoverTip');
  const inspector = document.getElementById('inspector');
  const inspectorBody = document.getElementById('inspectorBody');
  const modelPills = document.getElementById('modelPills');
  const categoryFilter = document.getElementById('categoryFilter');
  const searchInput = document.getElementById('searchInput');
  const passedOnlyBtn = document.getElementById('passedOnlyBtn');
  const pairArcsBtn = document.getElementById('pairArcsBtn');
  const bridgesBtn = document.getElementById('bridgesBtn');
  const flowBtn = document.getElementById('flowBtn');
  const modeStackBtn = document.getElementById('modeStack');
  const modeCubeBtn = document.getElementById('modeCube');
  const sliceMin = document.getElementById('sliceMin');
  const sliceMax = document.getElementById('sliceMax');
  const sliceReadout = document.getElementById('sliceReadout');
  const themeToggle = document.getElementById('themeToggle');
  const drawerToggle = document.getElementById('drawerToggle');

  const state = {
    allRecords: [],
    nodes: [],
    visibleNodes: [],
    pairArcs: [],
    bridges: [],
    familyId: 'lfm',
    category: 'all',
    search: '',
    passedOnly: false,
    showPairArcs: true,
    showBridges: true,
    showFlow: true,
    layoutMode: 'stack',
    sliceMinPct: 0,
    sliceMaxPct: 100,
    selectedId: null,
    hoveredNode: null,
    autoOrbit: true,
    darkTheme: true,
    findingsCache: new Map(),
    cam: { yaw: 0.62, pitch: 0.28, dist: 5.1, tx: 0, ty: 0, tz: 0 },
    camGoal: { yaw: 0.62, pitch: 0.28, dist: 5.1, tx: 0, ty: 0, tz: 0 },
    particles: Array.from({ length: 34 }, (_, i) => ({
      t: i / 34,
      speed: 0.09 + (i % 5) * 0.018,
      offsetX: ((i * 37) % 100 - 50) * 0.0012,
      offsetZ: ((i * 53) % 100 - 50) * 0.0012,
    })),
    dragging: false,
    panning: false,
    dragMoved: false,
    lastPointer: { x: 0, y: 0 },
    dpr: 1,
    width: 800,
    height: 600,
    time: 0,
  };

  function getPalette() {
    const dark = state.darkTheme;
    return {
      dark,
      bgInner: dark ? '#181c18' : '#f8f7f1',
      bgOuter: dark ? '#0d100d' : '#eae9df',
      plateFill: dark ? 'rgba(218, 224, 210, 0.032)' : 'rgba(54, 62, 48, 0.035)',
      plateStroke: dark ? 'rgba(218, 224, 210, 0.13)' : 'rgba(54, 62, 48, 0.16)',
      plateEditedFill: dark ? 'rgba(232, 136, 62, 0.075)' : 'rgba(220, 108, 48, 0.075)',
      plateEditedStroke: dark ? 'rgba(232, 136, 62, 0.34)' : 'rgba(208, 96, 38, 0.34)',
      plateGhostStroke: dark ? 'rgba(218, 224, 210, 0.04)' : 'rgba(54, 62, 48, 0.05)',
      axisText: dark ? 'rgba(220, 224, 212, 0.56)' : 'rgba(44, 49, 40, 0.62)',
      axisMuted: dark ? 'rgba(220, 224, 212, 0.25)' : 'rgba(44, 49, 40, 0.22)',
      spine: dark ? 'rgba(130, 168, 118, 0.34)' : 'rgba(95, 134, 88, 0.35)',
      particle: dark ? 'rgba(155, 206, 140, 0.85)' : 'rgba(84, 128, 76, 0.8)',
      bridge: dark ? 'rgba(116, 178, 206, 0.28)' : 'rgba(72, 120, 148, 0.32)',
      bridgePassed: dark ? 'rgba(238, 122, 72, 0.62)' : 'rgba(218, 92, 44, 0.6)',
      arcDefault: dark ? 'rgba(236, 126, 74, 0.34)' : 'rgba(214, 92, 42, 0.32)',
      arcActive: dark ? 'rgba(255, 148, 88, 0.92)' : 'rgba(220, 82, 34, 0.92)',
      passedRing: dark ? '#f08652' : '#d85a2b',
      selectRing: dark ? '#ffffff' : '#242721',
      labelBg: dark ? 'rgba(22, 26, 22, 0.86)' : 'rgba(255, 254, 250, 0.9)',
      labelBorder: dark ? 'rgba(228, 101, 54, 0.55)' : 'rgba(204, 102, 56, 0.55)',
      labelText: dark ? '#f0efe7' : '#242721',
      cats: CATEGORY_COLORS[dark ? 'dark' : 'light'],
    };
  }

  function resize() {
    const rect = canvas.parentElement.getBoundingClientRect();
    state.dpr = Math.min(window.devicePixelRatio || 1, 2);
    state.width = Math.max(200, Math.floor(rect.width));
    state.height = Math.max(200, Math.floor(rect.height));
    canvas.width = Math.floor(state.width * state.dpr);
    canvas.height = Math.floor(state.height * state.dpr);
  }

  function buildCameraBasis() {
    const { yaw, pitch, dist, tx, ty, tz } = state.cam;
    const cp = Math.cos(pitch);
    const sp = Math.sin(pitch);
    const sy = Math.sin(yaw);
    const cy = Math.cos(yaw);

    const cx = tx + dist * cp * sy;
    const cyPos = ty + dist * sp;
    const cz = tz + dist * cp * cy;

    // forward vector from camera to target
    let fx = tx - cx;
    let fy = ty - cyPos;
    let fz = tz - cz;
    const fl = Math.hypot(fx, fy, fz) || 1;
    fx /= fl;
    fy /= fl;
    fz /= fl;

    // right = normalize(forward x worldUp(0,1,0))
    let rx = -fz;
    let ry = 0;
    let rz = fx;
    const rl = Math.hypot(rx, ry, rz) || 1;
    rx /= rl;
    ry /= rl;
    rz /= rl;

    // up = right x forward
    const ux = ry * fz - rz * fy;
    const uy = rz * fx - rx * fz;
    const uz = rx * fy - ry * fx;

    const focal = Math.min(state.width, state.height) * 0.94;
    return { cx, cy: cyPos, cz, fx, fy, fz, rx, ry, rz, ux, uy, uz, focal };
  }

  function project(x, y, z, basis) {
    const dx = x - basis.cx;
    const dy = y - basis.cy;
    const dz = z - basis.cz;
    const camZ = dx * basis.fx + dy * basis.fy + dz * basis.fz;
    if (camZ <= 0.12) return null;
    const camX = dx * basis.rx + dy * basis.ry + dz * basis.rz;
    const camY = dx * basis.ux + dy * basis.uy + dz * basis.uz;
    const scale = basis.focal / camZ;
    return {
      x: state.width * 0.5 + camX * scale,
      y: state.height * 0.5 - camY * scale,
      z: camZ,
      scale,
    };
  }

  function renderModelPills() {
    modelPills.innerHTML = MODEL_FAMILIES.map((f) => {
      const count = f.models
        ? state.allRecords.filter((r) => f.models.includes(r.model)).length
        : state.allRecords.length;
      const active = f.id === state.familyId ? ' active' : '';
      return `<button class="pill-btn${active}" type="button" data-family="${f.id}">${esc(f.label)}<span class="count">${count}</span></button>`;
    }).join('');
  }

  function matchesFilters(r) {
    const fam = findFamily(state.familyId);
    if (fam.models && !fam.models.includes(r.model)) return false;
    if (state.category !== 'all' && r.category !== state.category) return false;
    if (state.passedOnly && !isPassed(r)) return false;
    const m = layerMeta(r);
    const pct = m.layerNorm * 100;
    if (pct < state.sliceMinPct - 0.01 || pct > state.sliceMaxPct + 0.01) return false;
    if (state.search) {
      const q = state.search.toLowerCase();
      const sitesText = (r.intervention_sites || []).map((s) => `l${s.layer} n${s.neuron}`).join(' ');
      const hay = `${r.id} ${r.model} l${r.layer} n${r.neuron} ${r.label || ''} ${r.summary || ''} ${r.category || ''} ${r.state || ''} ${sitesText}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  }

  function updateLayoutAndFilter() {
    const fam = findFamily(state.familyId);
    const familyRecords = fam.models
      ? state.allRecords.filter((r) => fam.models.includes(r.model))
      : state.allRecords;

    const layoutPositions = computeLayout(familyRecords, state.familyId, state.layoutMode);
    const visibleSet = new Set(familyRecords.filter(matchesFilters).map((r) => r.id));

    state.visibleNodes = [];
    state.nodes.forEach((node) => {
      const pos = layoutPositions.get(node.record.id);
      if (pos) {
        node.goalX = pos.x;
        node.goalY = pos.y;
        node.goalZ = pos.z;
        node.anchorX = pos.anchorX;
        node.anchorY = pos.anchorY;
        node.anchorZ = pos.anchorZ;
        node.clusterIndex = pos.clusterIndex;
        node.clusterSize = pos.clusterSize;
        if (!node.initialized) {
          node.x = pos.x;
          node.y = pos.y;
          node.z = pos.z;
          node.initialized = true;
        }
      }
      node.visible = visibleSet.has(node.record.id) && Boolean(pos);
      if (node.visible) state.visibleNodes.push(node);
    });

    state.pairArcs = buildPairArcs(state.visibleNodes, state.familyId, state.layoutMode);
    state.bridges = buildTwinBridges(state.visibleNodes, state.familyId, state.layoutMode);

    const passedCount = state.visibleNodes.filter((n) => isPassed(n.record)).length;
    const modelLabel = fam.id === 'all' ? '9 checkpoints' : fam.label;
    hudStat.innerHTML = `<strong>${state.visibleNodes.length}</strong> observations · ${esc(modelLabel)} · <strong>${passedCount}</strong> stability-passed`;

    // Update layer slicer label
    if (state.sliceMinPct <= 0 && state.sliceMaxPct >= 100) {
      sliceReadout.textContent = fam.id === 'all' ? '0% – 100%' : `L0 – L${fam.layerCount - 1}`;
    } else if (fam.id === 'all') {
      sliceReadout.textContent = `${state.sliceMinPct}% – ${state.sliceMaxPct}%`;
    } else {
      const lo = Math.round((state.sliceMinPct / 100) * (fam.layerCount - 1));
      const hi = Math.round((state.sliceMaxPct / 100) * (fam.layerCount - 1));
      sliceReadout.textContent = `L${lo} – L${hi}`;
    }

    // Update model pill active states
    modelPills.querySelectorAll('.pill-btn').forEach((b) => {
      b.classList.toggle('active', b.dataset.family === state.familyId);
    });
  }

  function setCameraPreset(preset) {
    state.autoOrbit = false;
    document.getElementById('camOrbit').classList.remove('active');
    ['camIso', 'camFront', 'camSide', 'camTop'].forEach((id) => {
      document.getElementById(id).classList.toggle('active', id === preset);
    });
    if (preset === 'camIso') {
      Object.assign(state.camGoal, { yaw: 0.62, pitch: 0.28, dist: 5.1, tx: 0, ty: 0, tz: 0 });
    } else if (preset === 'camFront') {
      Object.assign(state.camGoal, { yaw: 0.0, pitch: 0.06, dist: 4.8, tx: 0, ty: 0, tz: 0 });
    } else if (preset === 'camSide') {
      Object.assign(state.camGoal, { yaw: Math.PI * 0.5, pitch: 0.1, dist: 4.9, tx: 0, ty: 0, tz: 0 });
    } else if (preset === 'camTop') {
      Object.assign(state.camGoal, { yaw: 0.02, pitch: 1.38, dist: 5.0, tx: 0, ty: 0, tz: 0 });
    }
  }

  function flyToNode(node, closeDist) {
    if (!node) return;
    state.autoOrbit = false;
    document.getElementById('camOrbit').classList.remove('active');
    state.camGoal.tx = node.goalX;
    state.camGoal.ty = node.goalY;
    state.camGoal.tz = node.goalZ;
    if (typeof closeDist === 'number') {
      state.camGoal.dist = closeDist;
    }
  }

  function drawPlate(y, halfW, halfD, basis, fill, stroke, label, labelRight) {
    const corners = [
      project(-halfW, y, -halfD, basis),
      project(halfW, y, -halfD, basis),
      project(halfW, y, halfD, basis),
      project(-halfW, y, halfD, basis),
    ];
    if (corners.some((c) => !c)) return;

    ctx.beginPath();
    ctx.moveTo(corners[0].x, corners[0].y);
    ctx.lineTo(corners[1].x, corners[1].y);
    ctx.lineTo(corners[2].x, corners[2].y);
    ctx.lineTo(corners[3].x, corners[3].y);
    ctx.closePath();
    ctx.fillStyle = fill;
    ctx.fill();
    ctx.strokeStyle = stroke;
    ctx.lineWidth = 1;
    ctx.stroke();

    if (label) {
      const lp = project(-halfW - 0.12, y, halfD * 0.9, basis);
      if (lp) {
        ctx.font = '500 10px "IBM Plex Mono", monospace';
        ctx.fillStyle = getPalette().axisText;
        ctx.textAlign = 'right';
        ctx.textBaseline = 'middle';
        ctx.fillText(label, lp.x, lp.y);
      }
    }
    if (labelRight) {
      const rp = project(halfW + 0.12, y, -halfD * 0.7, basis);
      if (rp) {
        ctx.font = '600 9px "IBM Plex Mono", monospace';
        ctx.fillStyle = getPalette().plateEditedStroke;
        ctx.textAlign = 'left';
        ctx.textBaseline = 'middle';
        ctx.fillText(labelRight, rp.x, rp.y);
      }
    }
  }

  function drawCubeWireframe(basis, pal) {
    const s = 1.15;
    const pts = [
      [-s, -s, -s], [s, -s, -s], [s, s, -s], [-s, s, -s],
      [-s, -s, s], [s, -s, s], [s, s, s], [-s, s, s],
    ].map(([x, y, z]) => project(x, y, z, basis));
    if (pts.some((p) => !p)) return;

    const edges = [
      [0, 1], [1, 2], [2, 3], [3, 0],
      [4, 5], [5, 6], [6, 7], [7, 4],
      [0, 4], [1, 5], [2, 6], [3, 7],
    ];
    ctx.strokeStyle = pal.plateStroke;
    ctx.lineWidth = 1;
    ctx.beginPath();
    edges.forEach(([i, j]) => {
      ctx.moveTo(pts[i].x, pts[i].y);
      ctx.lineTo(pts[j].x, pts[j].y);
    });
    ctx.stroke();

    // Subtle floor grid on Y = -s
    ctx.strokeStyle = pal.plateGhostStroke;
    ctx.beginPath();
    for (let k = -2; k <= 2; k++) {
      const t = (k / 2) * s;
      const a = project(t, -s, -s, basis);
      const b = project(t, -s, s, basis);
      const c = project(-s, -s, t, basis);
      const d = project(s, -s, t, basis);
      if (a && b) {
        ctx.moveTo(a.x, a.y);
        ctx.lineTo(b.x, b.y);
      }
      if (c && d) {
        ctx.moveTo(c.x, c.y);
        ctx.lineTo(d.x, d.y);
      }
    }
    ctx.stroke();

    // Axis labels
    const labels = [
      { pos: [0, -s - 0.16, s], text: 'LAYER DEPTH (0% → 100%)' },
      { pos: [-s - 0.18, 0, s], text: 'EFFECT / CHANGE (0 → 4)' },
      { pos: [s + 0.18, -s, 0], text: 'COHERENCE (0 → 4)' },
    ];
    ctx.font = '500 10px "IBM Plex Mono", monospace';
    ctx.fillStyle = pal.axisText;
    ctx.textAlign = 'center';
    labels.forEach((l) => {
      const p = project(l.pos[0], l.pos[1], l.pos[2], basis);
      if (p) ctx.fillText(l.text, p.x, p.y);
    });
  }

  function drawStackArchitecture(basis, pal) {
    const fam = findFamily(state.familyId);
    const halfW = 1.24;
    const halfD = fam.paired ? 0.92 : 0.76;

    // Build plates sorted back-to-front by camera depth
    const plateCount = fam.id === 'all' ? 7 : fam.layerCount;
    const plates = [];
    for (let i = 0; i < plateCount; i++) {
      const frac = plateCount > 1 ? i / (plateCount - 1) : 0.5;
      const y = (frac - 0.5) * 2.2;
      const pct = frac * 100;
      const inSlice = pct >= state.sliceMinPct - 0.01 && pct <= state.sliceMaxPct + 0.01;
      const isEdited = Boolean(fam.w2EditedRange && i >= fam.w2EditedRange[0] && i <= fam.w2EditedRange[1]);
      const center = project(0, y, 0, basis);
      const showLabel = fam.id === 'all' || fam.layerCount <= 16 || i % 2 === 0 || i === fam.layerCount - 1;
      plates.push({
        i,
        y,
        inSlice,
        isEdited,
        depth: center ? center.z : 10,
        label: showLabel ? (fam.id === 'all' ? `${Math.round(pct)}%` : `L${i}`) : null,
        labelRight: isEdited && i === fam.w2EditedRange[1] ? 'W2 EDITED (L10–L15)' : (fam.w2EditedRange && i === 0 ? 'SHARED W2 (L0–L9)' : null),
      });
    }
    plates.sort((a, b) => b.depth - a.depth);

    plates.forEach((pl) => {
      let fill = pl.isEdited ? pal.plateEditedFill : pal.plateFill;
      let stroke = pl.isEdited ? pal.plateEditedStroke : pal.plateStroke;
      if (!pl.inSlice) {
        fill = 'transparent';
        stroke = pal.plateGhostStroke;
      }
      drawPlate(pl.y, halfW, halfD, basis, fill, stroke, pl.inSlice ? pl.label : null, pl.labelRight);
    });

    // Paired checkpoint front/back zone labels at base
    if (fam.paired) {
      const pOrig = project(0, -1.28, 0.62, basis);
      const pAbl = project(0, -1.28, -0.62, basis);
      ctx.font = '600 10px "IBM Plex Mono", monospace';
      ctx.textAlign = 'center';
      if (pOrig) {
        ctx.fillStyle = pal.axisText;
        ctx.fillText('ORIGINAL CHECKPOINT (+Z)', pOrig.x, pOrig.y);
      }
      if (pAbl) {
        ctx.fillStyle = pal.axisText;
        ctx.fillText('ABLITERATED CHECKPOINT (−Z)', pAbl.x, pAbl.y);
      }
    } else {
      const pAxis = project(0, -1.28, halfD + 0.12, basis);
      if (pAxis) {
        ctx.font = '500 10px "IBM Plex Mono", monospace';
        ctx.fillStyle = pal.axisText;
        ctx.textAlign = 'center';
        ctx.fillText(`MLP NEURON INDEX (N0 → N${fam.mlpWidth - 1})`, pAxis.x, pAxis.y);
      }
    }

    // Residual stream vertical spine + upward signal particles
    const spineBottom = project(0, -1.24, 0, basis);
    const spineTop = project(0, 1.28, 0, basis);
    if (spineBottom && spineTop) {
      ctx.save();
      ctx.strokeStyle = pal.spine;
      ctx.lineWidth = 1.4;
      ctx.setLineDash([4, 5]);
      ctx.beginPath();
      ctx.moveTo(spineBottom.x, spineBottom.y);
      ctx.lineTo(spineTop.x, spineTop.y);
      ctx.stroke();
      ctx.restore();

      ctx.font = '500 9px "IBM Plex Mono", monospace';
      ctx.fillStyle = pal.axisText;
      ctx.textAlign = 'center';
      ctx.fillText('OUTPUT ↑', spineTop.x, spineTop.y - 10);
      ctx.fillText('INPUT', spineBottom.x, spineBottom.y + 13);
    }

    if (state.showFlow) {
      state.particles.forEach((pt) => {
        const y = lerp(-1.18, 1.2, pt.t);
        const p = project(pt.offsetX, y, pt.offsetZ, basis);
        if (!p) return;
        const alpha = Math.sin(pt.t * Math.PI);
        ctx.fillStyle = pal.particle;
        ctx.globalAlpha = alpha * 0.7;
        ctx.beginPath();
        ctx.arc(p.x, p.y, clamp(p.scale * 0.011, 1.1, 3), 0, Math.PI * 2);
        ctx.fill();
      });
      ctx.globalAlpha = 1;
    }
  }

  function drawTwinBridges(basis, pal) {
    if (!state.showBridges || !state.bridges.length) return;
    ctx.save();
    state.bridges.forEach((b) => {
      const p1 = project(b.orig.x, b.orig.y, b.orig.z, basis);
      const p2 = project(b.abl.x, b.abl.y, b.abl.z, basis);
      if (!p1 || !p2) return;
      const isSelected = state.selectedId === b.orig.record.id || state.selectedId === b.abl.record.id;
      ctx.strokeStyle = isSelected ? pal.arcActive : (b.passedEither ? pal.bridgePassed : pal.bridge);
      ctx.lineWidth = isSelected ? 2 : (b.passedEither ? 1.35 : 0.9);
      ctx.setLineDash(isSelected ? [] : [3, 4]);
      ctx.beginPath();
      ctx.moveTo(p1.x, p1.y);
      ctx.lineTo(p2.x, p2.y);
      ctx.stroke();
    });
    ctx.restore();
  }

  function drawPairArcs(basis, pal) {
    if (!state.showPairArcs || !state.pairArcs.length) return;
    ctx.save();
    state.pairArcs.forEach((arc, idx) => {
      const isActive =
        (state.selectedId && arc.recordIds.includes(state.selectedId)) ||
        (state.hoveredNode && arc.recordIds.includes(state.hoveredNode.record.id));
      const steps = 22;
      const pts = [];
      for (let i = 0; i <= steps; i++) {
        const t = i / steps;
        const mt = 1 - t;
        const x = mt * mt * arc.p0[0] + 2 * mt * t * arc.p1[0] + t * t * arc.p2[0];
        const y = mt * mt * arc.p0[1] + 2 * mt * t * arc.p1[1] + t * t * arc.p2[1];
        const z = mt * mt * arc.p0[2] + 2 * mt * t * arc.p1[2] + t * t * arc.p2[2];
        const pr = project(x, y, z, basis);
        if (pr) pts.push(pr);
      }
      if (pts.length < 2) return;

      ctx.strokeStyle = isActive ? pal.arcActive : pal.arcDefault;
      ctx.lineWidth = isActive ? 2.4 : 1.15;
      ctx.beginPath();
      ctx.moveTo(pts[0].x, pts[0].y);
      for (let i = 1; i < pts.length; i++) {
        ctx.lineTo(pts[i].x, pts[i].y);
      }
      ctx.stroke();

      // Animated pulse bead on active arcs (or gently on all arcs when flow is on)
      if (isActive || state.showFlow) {
        const pulseT = (state.time * (isActive ? 0.55 : 0.25) + idx * 0.19) % 1;
        const mt = 1 - pulseT;
        const px = mt * mt * arc.p0[0] + 2 * mt * pulseT * arc.p1[0] + pulseT * pulseT * arc.p2[0];
        const py = mt * mt * arc.p0[1] + 2 * mt * pulseT * arc.p1[1] + pulseT * pulseT * arc.p2[1];
        const pz = mt * mt * arc.p0[2] + 2 * mt * pulseT * arc.p1[2] + pulseT * pulseT * arc.p2[2];
        const pp = project(px, py, pz, basis);
        if (pp) {
          ctx.fillStyle = isActive ? '#ffffff' : pal.arcActive;
          ctx.beginPath();
          ctx.arc(pp.x, pp.y, isActive ? 3.2 : 1.9, 0, Math.PI * 2);
          ctx.fill();
        }
      }
    });
    ctx.restore();
  }

  function drawCallouts(projected, pal) {
    // Pick up to 6 high-priority landmark callouts without screen-space overlap
    const candidates = projected
      .filter((p) => {
        const r = p.node.record;
        return (
          r.id === state.selectedId ||
          (p.node.clusterIndex === 0 && (isPassed(r) || r.id === 'exhaust-qwen-v1-s03-L17-N668'))
        );
      })
      .sort((a, b) => {
        if (a.node.record.id === state.selectedId) return -1;
        if (b.node.record.id === state.selectedId) return 1;
        return a.z - b.z;
      });

    const placed = [];
    ctx.font = '500 10px "IBM Plex Mono", monospace';
    for (const item of candidates) {
      if (placed.length >= 6) break;
      const r = item.node.record;
      const shortLabel = (r.label || '').split(/[;,]/)[0].slice(0, 26);
      const text = `L${r.layer} N${r.neuron} · ${shortLabel}`;
      const tw = ctx.measureText(text).width + 14;
      const th = 20;
      const bx = clamp(item.x + 14, 14, state.width - tw - 14);
      const by = clamp(item.y - 26, 56, state.height - 68);

      const collides = placed.some(
        (b) => !(bx + tw + 6 < b.x || bx > b.x + b.w + 6 || by + th + 6 < b.y || by > b.y + b.h + 6)
      );
      if (collides) continue;
      placed.push({ x: bx, y: by, w: tw, h: th });

      // Leader line
      ctx.strokeStyle = pal.labelBorder;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(item.x, item.y);
      ctx.lineTo(bx, by + th * 0.5);
      ctx.stroke();

      // Pill box
      ctx.fillStyle = pal.labelBg;
      ctx.beginPath();
      ctx.roundRect(bx, by, tw, th, 4);
      ctx.fill();
      ctx.strokeStyle = r.id === state.selectedId ? pal.passedRing : pal.labelBorder;
      ctx.stroke();

      ctx.fillStyle = pal.labelText;
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      ctx.fillText(text, bx + 7, by + th * 0.5 + 0.5);
    }
  }

  let lastProjected = [];

  function drawFrame(dt) {
    state.time += dt;

    // Gentle auto-orbit
    if (state.autoOrbit && !state.dragging) {
      state.camGoal.yaw += dt * 0.14;
    }

    // Critically-smooth camera & node position interpolation
    const camAlpha = 1 - Math.exp(-dt * 8.5);
    state.cam.yaw = lerp(state.cam.yaw, state.camGoal.yaw, camAlpha);
    state.cam.pitch = lerp(state.cam.pitch, state.camGoal.pitch, camAlpha);
    state.cam.dist = lerp(state.cam.dist, state.camGoal.dist, camAlpha);
    state.cam.tx = lerp(state.cam.tx, state.camGoal.tx, camAlpha);
    state.cam.ty = lerp(state.cam.ty, state.camGoal.ty, camAlpha);
    state.cam.tz = lerp(state.cam.tz, state.camGoal.tz, camAlpha);

    const nodeAlpha = 1 - Math.exp(-dt * 7.5);
    state.visibleNodes.forEach((n) => {
      n.x = lerp(n.x, n.goalX, nodeAlpha);
      n.y = lerp(n.y, n.goalY, nodeAlpha);
      n.z = lerp(n.z, n.goalZ, nodeAlpha);
    });

    if (state.showFlow) {
      state.particles.forEach((pt) => {
        pt.t = (pt.t + dt * pt.speed) % 1;
      });
    }

    const pal = getPalette();
    ctx.setTransform(state.dpr, 0, 0, state.dpr, 0, 0);

    // Studio radial backdrop
    const grad = ctx.createRadialGradient(
      state.width * 0.5,
      state.height * 0.46,
      20,
      state.width * 0.5,
      state.height * 0.5,
      Math.max(state.width, state.height) * 0.72
    );
    grad.addColorStop(0, pal.bgInner);
    grad.addColorStop(1, pal.bgOuter);
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, state.width, state.height);

    const basis = buildCameraBasis();

    if (state.layoutMode === 'cube') {
      drawCubeWireframe(basis, pal);
    } else {
      drawStackArchitecture(basis, pal);
    }

    drawTwinBridges(basis, pal);
    drawPairArcs(basis, pal);

    // Project and depth-sort visible neuron spheres
    const projected = [];
    for (const node of state.visibleNodes) {
      const p = project(node.x, node.y, node.z, basis);
      if (!p) continue;
      const r = node.record;
      const passed = isPassed(r);
      const eff = normalizedEffect(r);
      const baseRadius = (passed ? 0.056 : 0.024 + eff * 0.022) * (node.clusterIndex > 0 ? 0.78 : 1.0);
      const radius = clamp(baseRadius * p.scale, passed ? 5.2 : 2.6, 17);
      projected.push({ node, x: p.x, y: p.y, z: p.z, r: radius, passed });
    }
    projected.sort((a, b) => b.z - a.z);
    lastProjected = projected;

    // Render spheres back-to-front
    for (const item of projected) {
      const rec = item.node.record;
      const color = pal.cats[rec.category] || pal.cats.Other;
      const isSelected = rec.id === state.selectedId;
      const isHovered = state.hoveredNode === item.node;
      const depthFade = clamp(1.25 - item.z * 0.09, 0.42, 1);

      // Soft outer glow for passed, selected, or hovered neurons
      if (item.passed || isSelected || isHovered) {
        const glowR = item.r * (isSelected ? 2.7 : 2.1);
        const g = ctx.createRadialGradient(item.x, item.y, item.r * 0.2, item.x, item.y, glowR);
        g.addColorStop(0, isSelected ? 'rgba(228,101,54,0.45)' : 'rgba(228,101,54,0.28)');
        g.addColorStop(1, 'rgba(228,101,54,0)');
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.arc(item.x, item.y, glowR, 0, Math.PI * 2);
        ctx.fill();
      }

      // 3D specular sphere body
      const sg = ctx.createRadialGradient(
        item.x - item.r * 0.32,
        item.y - item.r * 0.32,
        item.r * 0.1,
        item.x,
        item.y,
        item.r
      );
      sg.addColorStop(0, pal.dark ? '#ffffff' : '#fffef9');
      sg.addColorStop(0.32, color);
      sg.addColorStop(1, pal.dark ? 'rgba(18, 22, 18, 0.85)' : 'rgba(36, 39, 33, 0.55)');

      ctx.globalAlpha = isSelected || isHovered || item.passed ? 1 : depthFade;
      ctx.fillStyle = sg;
      ctx.beginPath();
      ctx.arc(item.x, item.y, item.r, 0, Math.PI * 2);
      ctx.fill();
      ctx.globalAlpha = 1;

      // Stability-passed orbital halo ring
      if (item.passed) {
        ctx.strokeStyle = pal.passedRing;
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.arc(item.x, item.y, item.r + 3.5, 0, Math.PI * 2);
        ctx.stroke();
      }

      // Hover or selection reticle
      if (isSelected || isHovered) {
        ctx.strokeStyle = isSelected ? pal.selectRing : pal.passedRing;
        ctx.lineWidth = isSelected ? 2 : 1.5;
        ctx.beginPath();
        ctx.arc(item.x, item.y, item.r + (isSelected ? 6.5 : 4.5), 0, Math.PI * 2);
        ctx.stroke();
      }
    }

    drawCallouts(projected, pal);
  }

  function pickAt(clientX, clientY) {
    const rect = canvas.getBoundingClientRect();
    const mx = clientX - rect.left;
    const my = clientY - rect.top;
    // Iterate front-to-back
    for (let i = lastProjected.length - 1; i >= 0; i--) {
      const p = lastProjected[i];
      const hitR = Math.max(p.r + 5, 9);
      const dx = mx - p.x;
      const dy = my - p.y;
      if (dx * dx + dy * dy <= hitR * hitR) {
        return { item: p, mx, my };
      }
    }
    return null;
  }

  async function loadPairs(record) {
    if (typeof window !== 'undefined' && window.__EMBEDDED_FINDINGS__ && window.__EMBEDDED_FINDINGS__[record.id]) {
      return window.__EMBEDDED_FINDINGS__[record.id];
    }
    const ref = record.public_finding_ref;
    if (!ref) return [];
    if (!state.findingsCache.has(ref)) {
      const res = await fetch(ref);
      if (!res.ok) return [];
      state.findingsCache.set(ref, await res.json());
    }
    const bundle = state.findingsCache.get(ref);
    return (bundle && bundle[record.id]) || [];
  }

  function findCounterpart(record) {
    const fam = MODEL_FAMILIES.find((f) => f.paired && f.models && f.models.includes(record.model));
    if (!fam) return null;
    const targetModel = isAbliterated(record) ? fam.originalModel : fam.abliteratedModel;
    // Prefer exact campaign counterpart first, then same (layer, neuron)
    const suffix = record.id.replace(/-(original|abliterated)-/, '-$1-');
    const swappedId = record.id.includes('-original-')
      ? record.id.replace('-original-', '-abliterated-')
      : record.id.replace('-abliterated-', '-original-');
    return (
      state.allRecords.find((r) => r.id === swappedId) ||
      state.allRecords.find((r) => r.model === targetModel && r.layer === record.layer && r.neuron === record.neuron) ||
      null
    );
  }

  function renderPairResponse(pairs, idx) {
    const container = document.getElementById('pairResponseView');
    if (!container) return;
    if (!pairs.length) {
      container.innerHTML = `<div class="honesty-note">No paired prompt examples saved in this snapshot for this record.</div>`;
      return;
    }
    const p = pairs[idx] || pairs[0];
    const cond = p.condition ? ` · ${esc(p.condition)}` : '';
    const phase = p.phase ? ` · ${esc(p.phase)}` : '';
    container.innerHTML = `
      <p class="prompt-box">${esc(p.prompt)}</p>
      <div class="pair-block">
        <div class="pair-block-head">BEFORE · UNMODIFIED${phase}</div>
        <pre>${esc(p.baseline)}</pre>
      </div>
      <div class="pair-block steered">
        <div class="pair-block-head">AFTER · INTERVENED${cond}</div>
        <pre>${esc(p.steered)}</pre>
      </div>
    `;
  }

  async function selectRecord(record, shouldFly) {
    if (!record) return;
    state.selectedId = record.id;
    inspector.classList.remove('collapsed');
    drawerToggle.textContent = 'Hide';

    const node = state.nodes.find((n) => n.record.id === record.id);
    if (shouldFly && node) flyToNode(node, 3.2);

    const passed = isPassed(record);
    const twin = findCounterpart(record);
    const sites = record.intervention_sites || [];
    const isPair = sites.length > 1;
    const siblings = state.allRecords.filter(
      (r) => r.model === record.model && r.layer === record.layer && r.neuron === record.neuron
    );

    const coordTitle = isPair
      ? sites.map((s) => `L${s.layer} N${s.neuron}`).join(' + ')
      : `L${record.layer} N${record.neuron}`;

    let gateText = record.state || 'Observed';
    if (record.paired_gate) {
      const p = record.paired_gate.primary;
      const ind = record.paired_gate.independent;
      if (p && ind) {
        const pm = p.matches ? Object.values(p.matches).reduce((a, b) => a + b, 0) : null;
        const im = ind.matches ? Object.values(ind.matches).reduce((a, b) => a + b, 0) : null;
        gateText = passed ? 'Passed Terra + Sol' : 'Did not pass gate';
        if (pm !== null && im !== null) gateText += ` (${pm}/${im} matches)`;
      }
    } else if (record.pointwise_metrics && record.pointwise_metrics.Terra) {
      gateText = `${record.pointwise_metrics.Terra.reviewed}/${record.pointwise_metrics.n} reviewed`;
    }

    const changeVal = record.score_axes?.change != null
      ? `${record.score_axes.change}/4`
      : (record.effect != null ? String(record.effect) : '—');
    const cohVal = record.score_axes?.coherence != null
      ? `${record.score_axes.coherence}/4`
      : `${Math.round(normalizedCoherence(record) * 100)}%`;

    inspectorBody.innerHTML = `
      <div class="detail-badges">
        <span class="badge">${esc(record.model)}</span>
        <span class="badge">${esc(coordTitle)}</span>
        <span class="badge">${esc(record.category || 'Other')}</span>
        ${passed ? '<span class="badge passed">✓ Stability passed</span>' : ''}
        ${isPair ? '<span class="badge pair">⌒ Multi-site pair</span>' : ''}
      </div>
      <h2 class="detail-title">${esc(record.label || coordTitle)}</h2>
      <p class="detail-summary">${esc(record.summary || record.intervention_description || 'Measured intervention record.')}</p>

      <div class="detail-metrics">
        <div class="metric-tile"><small>EVIDENCE STATE</small><strong>${esc(record.state || 'Observed')}</strong></div>
        <div class="metric-tile"><small>REVIEW / GATE</small><strong>${esc(gateText)}</strong></div>
        <div class="metric-tile"><small>EFFECT / CHANGE</small><strong>${esc(changeVal)}</strong></div>
        <div class="metric-tile"><small>COHERENCE</small><strong>${esc(cohVal)}</strong></div>
      </div>

      <div class="action-row">
        <button id="flySelectedBtn" class="action-btn primary" type="button">◎ Focus in 3D</button>
        ${twin ? `<button id="jumpTwinBtn" class="action-btn" type="button">⇄ ${isAbliterated(record) ? 'Original' : 'Abliterated'} twin</button>` : ''}
      </div>

      <div class="section-heading">
        <span>EXACT PAIRED RESPONSES</span>
        <span id="pairCountLabel">Loading…</span>
      </div>
      <div id="pairPickerWrap"></div>
      <div id="pairResponseView"><div class="honesty-note">Loading saved before/after prompt pairs…</div></div>

      ${siblings.length > 1 ? `
        <div class="section-heading">
          <span>CONDITIONS AT L${record.layer} N${record.neuron}</span>
          <span>${siblings.length} records</span>
        </div>
        <div class="sibling-list">
          ${siblings.slice(0, 12).map((s) => `
            <button class="sibling-btn${s.id === record.id ? ' current' : ''}" type="button" data-sibling-id="${esc(s.id)}">
              <span>${esc((s.label || s.id).slice(0, 40))}</span>
              <small>${esc(s.hypothesis?.best_condition || s.timing || s.state || '')}</small>
            </button>
          `).join('')}
        </div>
      ` : ''}

      <div class="honesty-note">
        ID: ${esc(record.id)}<br>
        Campaign: ${esc(record.campaign_id || 'pilot')} · n=${esc(record.n ?? '—')}
      </div>
    `;

    const flyBtn = document.getElementById('flySelectedBtn');
    if (flyBtn) flyBtn.addEventListener('click', () => flyToNode(node, 2.75));

    const twinBtn = document.getElementById('jumpTwinBtn');
    if (twinBtn && twin) {
      twinBtn.addEventListener('click', () => selectRecord(twin, true));
    }

    inspectorBody.querySelectorAll('[data-sibling-id]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const target = state.allRecords.find((r) => r.id === btn.dataset.siblingId);
        if (target) selectRecord(target, false);
      });
    });

    const pairs = await loadPairs(record);
    if (state.selectedId !== record.id) return;
    const countEl = document.getElementById('pairCountLabel');
    if (countEl) countEl.textContent = `${pairs.length} saved pair${pairs.length === 1 ? '' : 's'}`;
    const pickerWrap = document.getElementById('pairPickerWrap');
    if (pickerWrap && pairs.length > 1) {
      pickerWrap.innerHTML = `<select id="pairPicker" class="prompt-picker" aria-label="Choose saved prompt">${pairs
        .map((p, idx) => `<option value="${idx}">${idx + 1}. ${esc(p.prompt.slice(0, 74))}</option>`)
        .join('')}</select>`;
      document.getElementById('pairPicker').addEventListener('change', (e) => {
        renderPairResponse(pairs, Number(e.target.value));
      });
    }
    renderPairResponse(pairs, 0);
  }

  function jumpToLandmark(key) {
    const lm = LANDMARKS[key];
    if (!lm) return;
    state.familyId = lm.family;
    state.category = 'all';
    state.search = '';
    state.passedOnly = false;
    state.sliceMinPct = 0;
    state.sliceMaxPct = 100;
    categoryFilter.value = 'all';
    searchInput.value = '';
    passedOnlyBtn.classList.remove('active');
    passedOnlyBtn.setAttribute('aria-pressed', 'false');
    sliceMin.value = '0';
    sliceMax.value = '100';
    updateLayoutAndFilter();

    const target =
      state.allRecords.find((r) => r.id === lm.id) ||
      (lm.fallbackPrefix && state.allRecords.find((r) => r.id.startsWith(lm.fallbackPrefix) && (r.intervention_sites || []).length > 1));
    if (target) {
      selectRecord(target, true);
    }
  }

  // --- Event wiring ---
  modelPills.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-family]');
    if (!btn) return;
    state.familyId = btn.dataset.family;
    state.camGoal.tx = 0;
    state.camGoal.ty = 0;
    state.camGoal.tz = 0;
    state.camGoal.dist = 5.1;
    updateLayoutAndFilter();
  });

  categoryFilter.addEventListener('change', () => {
    state.category = categoryFilter.value;
    updateLayoutAndFilter();
  });

  searchInput.addEventListener('input', () => {
    state.search = searchInput.value.trim();
    updateLayoutAndFilter();
  });

  passedOnlyBtn.addEventListener('click', () => {
    state.passedOnly = !state.passedOnly;
    passedOnlyBtn.classList.toggle('active', state.passedOnly);
    passedOnlyBtn.setAttribute('aria-pressed', String(state.passedOnly));
    updateLayoutAndFilter();
  });

  pairArcsBtn.addEventListener('click', () => {
    state.showPairArcs = !state.showPairArcs;
    pairArcsBtn.classList.toggle('active', state.showPairArcs);
    pairArcsBtn.setAttribute('aria-pressed', String(state.showPairArcs));
  });

  bridgesBtn.addEventListener('click', () => {
    state.showBridges = !state.showBridges;
    bridgesBtn.classList.toggle('active', state.showBridges);
    bridgesBtn.setAttribute('aria-pressed', String(state.showBridges));
  });

  flowBtn.addEventListener('click', () => {
    state.showFlow = !state.showFlow;
    flowBtn.classList.toggle('active', state.showFlow);
    flowBtn.setAttribute('aria-pressed', String(state.showFlow));
  });

  modeStackBtn.addEventListener('click', () => {
    state.layoutMode = 'stack';
    modeStackBtn.classList.add('active');
    modeCubeBtn.classList.remove('active');
    updateLayoutAndFilter();
  });

  modeCubeBtn.addEventListener('click', () => {
    state.layoutMode = 'cube';
    modeCubeBtn.classList.add('active');
    modeStackBtn.classList.remove('active');
    updateLayoutAndFilter();
  });

  sliceMin.addEventListener('input', () => {
    state.sliceMinPct = Math.min(Number(sliceMin.value), state.sliceMaxPct);
    sliceMin.value = String(state.sliceMinPct);
    updateLayoutAndFilter();
  });

  sliceMax.addEventListener('input', () => {
    state.sliceMaxPct = Math.max(Number(sliceMax.value), state.sliceMinPct);
    sliceMax.value = String(state.sliceMaxPct);
    updateLayoutAndFilter();
  });

  ['camIso', 'camFront', 'camSide', 'camTop'].forEach((id) => {
    document.getElementById(id).addEventListener('click', () => setCameraPreset(id));
  });

  document.getElementById('camOrbit').addEventListener('click', (e) => {
    state.autoOrbit = !state.autoOrbit;
    e.currentTarget.classList.toggle('active', state.autoOrbit);
  });

  document.getElementById('camReset').addEventListener('click', () => {
    state.camGoal = { yaw: 0.62, pitch: 0.28, dist: 5.1, tx: 0, ty: 0, tz: 0 };
    state.autoOrbit = true;
    document.getElementById('camOrbit').classList.add('active');
  });

  themeToggle.addEventListener('click', () => {
    state.darkTheme = !state.darkTheme;
    document.body.classList.toggle('theme-dark', state.darkTheme);
    themeToggle.textContent = state.darkTheme ? '☀ Paper' : '☾ Observatory';
  });

  drawerToggle.addEventListener('click', () => {
    const collapsed = inspector.classList.toggle('collapsed');
    drawerToggle.textContent = collapsed ? 'Expand' : 'Hide';
  });

  document.querySelectorAll('[data-landmark]').forEach((btn) => {
    btn.addEventListener('click', () => jumpToLandmark(btn.dataset.landmark));
  });

  // Pointer orbit / pan / pick / wheel zoom
  canvas.addEventListener('contextmenu', (e) => e.preventDefault());

  canvas.addEventListener('pointerdown', (e) => {
    canvas.setPointerCapture(e.pointerId);
    state.dragging = true;
    state.dragMoved = false;
    state.panning = e.button === 2 || e.shiftKey;
    state.lastPointer = { x: e.clientX, y: e.clientY };
  });

  canvas.addEventListener('pointermove', (e) => {
    if (state.dragging) {
      const dx = e.clientX - state.lastPointer.x;
      const dy = e.clientY - state.lastPointer.y;
      if (Math.abs(dx) + Math.abs(dy) > 3) state.dragMoved = true;
      state.lastPointer = { x: e.clientX, y: e.clientY };
      state.autoOrbit = false;
      document.getElementById('camOrbit').classList.remove('active');

      if (state.panning) {
        const panScale = state.camGoal.dist * 0.0016;
        const cosY = Math.cos(state.camGoal.yaw);
        const sinY = Math.sin(state.camGoal.yaw);
        state.camGoal.tx -= dx * cosY * panScale;
        state.camGoal.tz += dx * sinY * panScale;
        state.camGoal.ty += dy * panScale;
      } else {
        state.camGoal.yaw -= dx * 0.0075;
        state.camGoal.pitch = clamp(state.camGoal.pitch + dy * 0.0065, -1.42, 1.42);
      }
      hoverTip.hidden = true;
      return;
    }

    const hit = pickAt(e.clientX, e.clientY);
    if (hit) {
      state.hoveredNode = hit.item.node;
      canvas.classList.add('pointer');
      const r = hit.item.node.record;
      const sites = r.intervention_sites || [];
      const coord = sites.length > 1
        ? sites.map((s) => `L${s.layer} N${s.neuron}`).join(' + ')
        : `L${r.layer} N${r.neuron}`;
      hoverTip.innerHTML = `
        <div class="tip-coord">${esc(r.model)} · ${esc(coord)}${isPassed(r) ? ' · ✓ PASSED' : ''}</div>
        <div class="tip-label">${esc(r.label || r.id)}</div>
        <div class="tip-meta">${esc(r.category || 'Other')} · ${esc(r.state || 'Observed')} · Click to inspect</div>
      `;
      hoverTip.style.left = `${clamp(hit.mx, 12, state.width - 280)}px`;
      hoverTip.style.top = `${clamp(hit.my, 40, state.height - 90)}px`;
      hoverTip.hidden = false;
    } else {
      state.hoveredNode = null;
      canvas.classList.remove('pointer');
      hoverTip.hidden = true;
    }
  });

  canvas.addEventListener('pointerup', (e) => {
    if (!state.dragging) return;
    state.dragging = false;
    if (!state.dragMoved) {
      const hit = pickAt(e.clientX, e.clientY);
      if (hit) selectRecord(hit.item.node.record, false);
    }
  });

  canvas.addEventListener('dblclick', () => {
    state.camGoal = { yaw: 0.62, pitch: 0.28, dist: 5.1, tx: 0, ty: 0, tz: 0 };
  });

  canvas.addEventListener(
    'wheel',
    (e) => {
      e.preventDefault();
      state.camGoal.dist = clamp(state.camGoal.dist * Math.exp(e.deltaY * 0.0012), 1.85, 10.5);
    },
    { passive: false }
  );

  window.addEventListener('resize', resize);

  // --- Boot & load measured catalogue ---
  async function init() {
    resize();
    try {
      let catalogue;
      if (typeof window !== 'undefined' && window.__EMBEDDED_CATALOGUE__) {
        catalogue = window.__EMBEDDED_CATALOGUE__;
      } else {
        const res = await fetch('catalogue.json');
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        catalogue = await res.json();
      }

      state.allRecords = catalogue.records || [];
      state.nodes = state.allRecords.map((record) => ({
        record,
        x: 0,
        y: 0,
        z: 0,
        goalX: 0,
        goalY: 0,
        goalZ: 0,
        anchorX: 0,
        anchorY: 0,
        anchorZ: 0,
        clusterIndex: 0,
        clusterSize: 1,
        visible: false,
        initialized: false,
      }));

      renderModelPills();
      updateLayoutAndFilter();

      // Pre-select the headline confirmed LFM diplomatic/military coordinate so users immediately see real paired text
      const initial = state.allRecords.find(
        (r) => r.id === 'lfm-depth-20261127-v1-01-confirm-p9-original-L2-N3420'
      );
      if (initial) {
        selectRecord(initial, false);
      }
    } catch (err) {
      hudStat.textContent = `Could not load catalogue.json (${err.message})`;
    }

    let prev = performance.now();
    function tick(now) {
      const dt = Math.min((now - prev) / 1000, 0.05);
      prev = now;
      drawFrame(dt);
      requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }

  init();
})();
