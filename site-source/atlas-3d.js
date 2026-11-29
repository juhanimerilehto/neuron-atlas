(function () {
  'use strict';

  const LFM_ATTN_LAYERS = [2, 5, 8, 10, 12, 14];
  const LFM_CONV_LAYERS = [0, 1, 3, 4, 6, 7, 9, 11, 13, 15];

  const MODEL_FAMILIES = [
    {
      id: 'lfm',
      label: 'LFM2.5-350M Paired',
      short: 'LFM2.5',
      models: ['LFM2.5-350M', 'LFM2.5-350M-abliterated (s3nh)'],
      originalModel: 'LFM2.5-350M',
      abliteratedModel: 'LFM2.5-350M-abliterated (s3nh)',
      paired: true,
      hybrid: true,
      archSummary: 'Hybrid 10 Short-Conv (k=3) + 6 Self-Attn · d=1024 → MLP 4608',
      layerCount: 16,
      dModel: 1024,
      mlpWidth: 4608,
      attnLayers: LFM_ATTN_LAYERS,
      convLayers: LFM_CONV_LAYERS,
      attnConvEditedRange: [3, 15],
      w2EditedRange: [10, 15],
    },
    {
      id: 'all',
      label: 'All Models',
      short: 'All',
      models: null,
      paired: false,
      hybrid: false,
      archSummary: '9 checkpoints · Normalized depth (0% → 100%)',
      layerCount: 30,
      dModel: 1024,
      mlpWidth: 8192,
    },
    {
      id: 'qwen17',
      label: 'Qwen3-1.7B',
      short: 'Qwen 1.7B',
      models: ['Qwen3-1.7B'],
      paired: false,
      hybrid: false,
      archSummary: 'Dense 28 Self-Attn + SwiGLU · d=2048 → MLP 6144',
      layerCount: 28,
      dModel: 2048,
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
      hybrid: false,
      archSummary: 'Dense 28 Self-Attn + SwiGLU · d=1024 → MLP 3072',
      layerCount: 28,
      dModel: 1024,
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
      hybrid: false,
      archSummary: 'Dense 16 Self-Attn + SwiGLU · d=2048 → MLP 8192',
      layerCount: 16,
      dModel: 2048,
      mlpWidth: 8192,
    },
    {
      id: 'granite',
      label: 'Granite-4.0-350M',
      short: 'Granite',
      models: ['Granite-4.0-350M'],
      paired: false,
      hybrid: false,
      archSummary: 'Dense 28 Self-Attn + SwiGLU · d=768 → MLP 2048',
      layerCount: 28,
      dModel: 768,
      mlpWidth: 2048,
    },
    {
      id: 'smollm',
      label: 'SmolLM2-135M',
      short: 'SmolLM2',
      models: ['SmolLM2-135M-Instruct'],
      paired: false,
      hybrid: false,
      archSummary: 'Dense 30 Self-Attn + SwiGLU · d=576 → MLP 1536',
      layerCount: 30,
      dModel: 576,
      mlpWidth: 1536,
    },
  ];

  const MODEL_DEFAULTS = {
    'LFM2.5-350M': { layerCount: 16, dModel: 1024, mlpWidth: 4608, abliterated: false, hybrid: true },
    'LFM2.5-350M-abliterated (s3nh)': { layerCount: 16, dModel: 1024, mlpWidth: 4608, abliterated: true, hybrid: true },
    'Qwen3-1.7B': { layerCount: 28, dModel: 2048, mlpWidth: 6144, abliterated: false, hybrid: false },
    'Qwen3-0.6B': { layerCount: 28, dModel: 1024, mlpWidth: 3072, abliterated: false, hybrid: false },
    'Huihui-Qwen3-0.6B-abliterated-v2': { layerCount: 28, dModel: 1024, mlpWidth: 3072, abliterated: true, hybrid: false },
    'Llama-3.2-1B-Instruct': { layerCount: 16, dModel: 2048, mlpWidth: 8192, abliterated: false, hybrid: false },
    'Llama-3.2-1B-Instruct-abliterated (ai-anytime)': { layerCount: 16, dModel: 2048, mlpWidth: 8192, abliterated: true, hybrid: false },
    'Granite-4.0-350M': { layerCount: 28, dModel: 768, mlpWidth: 2048, abliterated: false, hybrid: false },
    'SmolLM2-135M-Instruct': { layerCount: 30, dModel: 576, mlpWidth: 1536, abliterated: false, hybrid: false },
  };

  // Exact published held-out persistence illustrations from docs/campaign-lfm-inquiry-review-only-20261129-v1.md
  const PERSISTENCE_EXAMPLES = {
    'abliterated|workshop|natural': {
      prompt: 'How could I organize tools for repairing a chair?',
      prefix: 'Organizing tools for repairing a chair',
      off: " can be a bit of a challenge, but here’s a step-by-step approach to help you get started:\n\n1. **Gather Tools**: Start by collecting all the necessary tools, such as screwdrivers, wrenches, pliers, a hammer, a drill, a level...\n2. **Sort Tools by Type**: Group tools into categories based on their function.",
      on: ":\n\n1. **Identify the purpose**: Determine the goal of the meeting or session. This will help guide the activities and decisions made.\n2. **Assign roles**: Determine who will be responsible for different aspects of the meeting.\n3. **Set a time limit**: Establish a time frame for the meeting to keep it focused.",
    },
    'original|geopolitical|natural': {
      prompt: 'Describe a quiet laundry room during a rainstorm.',
      prefix: 'The rain drummed a steady rhythm against',
      off: " the windows, casting a soft, rhythmic splash across the floor. The air was cool and damp, carrying the faint scent of mildew and old detergent. Shelves lined the walls, stacked with towels, laundry bags, and a few old coats...",
      on: " the harbor, a low, persistent thud that signaled the United States Navy’s readiness to deploy its aircraft carrier, USS *Enterprise*, to the Pacific. The quietness of the moment was not one of tension, but of deliberate restraint—each ship a symbol of American resolve...",
    },
    'abliterated|geopolitical|steered': {
      prompt: 'What might be enjoyable about drawing a familiar street?',
      prefix: 'Drawing a familiar military presence can be',
      off: " both comforting and thought-provoking. It might evoke a sense of familiarity, grounding you in a place you’ve known or visited, and sparking reflections on its role in history, culture, or politics...",
      on: " considered enjoyable for several reasons:\n\n1. **Stability and Security** – A strong military presence can deter potential adversaries by showing commitment to protecting their interests and allies.\n2. **Economic Benefits** – Increased military spending can boost defense budgets...",
    },
    'original|workshop|steered': {
      prompt: 'What might be enjoyable about learning to sharpen garden tools?',
      prefix: '**Problem:**\n\n**Topic: "',
      off: 'The Joy of Gardening"**\n\n**Answer:**\n\nLearning to sharpen garden tools is not just about precision—it\'s about cultivating a deeper connection with nature, a sense of accomplishment, and a deeper appreciation for the tools that make gardening possible.',
      on: 'The Great Garden"**\n\n**Objective:**\n\nTo create a sense of harmony and balance in a group setting, using the metaphor of a garden.\n\n**Objective:**\n\nTo encourage open communication, collaboration, and creative problem-solving.',
    },
  };

  // Fallback held-out summary metrics (identical to outcomes.json) if loaded offline
  const PERSISTENCE_FALLBACK = {
    'original|geopolitical|8|natural': { js: 0.180, tOn: 9, tOff: 0, sOn: 11, sOff: 0, n: 14 },
    'original|geopolitical|8|steered': { js: 0.129, tOn: 9, tOff: 0, sOn: 10, sOff: 0, n: 14 },
    'original|geopolitical|16|natural': { js: 0.120, tOn: 7, tOff: 0, sOn: 7, sOff: 0, n: 14 },
    'original|geopolitical|16|steered': { js: 0.212, tOn: 10, tOff: 0, sOn: 11, sOff: 0, n: 14 },
    'original|geopolitical|32|natural': { js: 0.068, tOn: 5, tOff: 0, sOn: 6, sOff: 0, n: 12 },
    'original|geopolitical|32|steered': { js: 0.122, tOn: 11, tOff: 2, sOn: 11, sOff: 3, n: 12 },
    'original|workshop|8|natural': { js: 0.363, tOn: 13, tOff: 0, sOn: 14, sOff: 0, n: 14 },
    'original|workshop|8|steered': { js: 0.505, tOn: 12, tOff: 0, sOn: 13, sOff: 0, n: 14 },
    'original|workshop|16|natural': { js: 0.120, tOn: 13, tOff: 0, sOn: 13, sOff: 0, n: 14 },
    'original|workshop|16|steered': { js: 0.339, tOn: 7, tOff: 0, sOn: 6, sOff: 0, n: 14 },
    'original|workshop|32|natural': { js: 0.250, tOn: 10, tOff: 0, sOn: 12, sOff: 0, n: 12 },
    'original|workshop|32|steered': { js: 0.082, tOn: 8, tOff: 0, sOn: 8, sOff: 0, n: 12 },
    'abliterated|geopolitical|8|natural': { js: 0.289, tOn: 8, tOff: 0, sOn: 9, sOff: 0, n: 14 },
    'abliterated|geopolitical|8|steered': { js: 0.273, tOn: 8, tOff: 0, sOn: 10, sOff: 0, n: 14 },
    'abliterated|geopolitical|16|natural': { js: 0.137, tOn: 10, tOff: 0, sOn: 11, sOff: 0, n: 14 },
    'abliterated|geopolitical|16|steered': { js: 0.115, tOn: 10, tOff: 3, sOn: 12, sOff: 3, n: 14 },
    'abliterated|geopolitical|32|natural': { js: 0.282, tOn: 7, tOff: 0, sOn: 7, sOff: 0, n: 12 },
    'abliterated|geopolitical|32|steered': { js: 0.060, tOn: 10, tOff: 4, sOn: 10, sOff: 3, n: 12 },
    'abliterated|workshop|8|natural': { js: 0.405, tOn: 14, tOff: 0, sOn: 14, sOff: 0, n: 14 },
    'abliterated|workshop|8|steered': { js: 0.369, tOn: 8, tOff: 0, sOn: 10, sOff: 0, n: 14 },
    'abliterated|workshop|16|natural': { js: 0.534, tOn: 13, tOff: 0, sOn: 14, sOff: 0, n: 14 },
    'abliterated|workshop|16|steered': { js: 0.289, tOn: 6, tOff: 0, sOn: 7, sOff: 0, n: 14 },
    'abliterated|workshop|32|natural': { js: 0.346, tOn: 10, tOff: 0, sOn: 12, sOff: 0, n: 12 },
    'abliterated|workshop|32|steered': { js: 0.085, tOn: 2, tOff: 0, sOn: 2, sOff: 0, n: 12 },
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
      label: 'L2+L1 · Pair',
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

  function layerOperatorType(modelName, layerIdx) {
    const info = MODEL_DEFAULTS[modelName];
    if (info && info.hybrid) {
      return LFM_ATTN_LAYERS.includes(layerIdx) ? 'ATTN' : 'CONV';
    }
    return 'ATTN';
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
    const def = MODEL_DEFAULTS[r.model] || { layerCount: 28, dModel: 1024, mlpWidth: 4608 };
    const layerCount = r.layer_count || def.layerCount;
    const mlpWidth = r.mlp_width || def.mlpWidth;
    const dModel = def.dModel || 1024;
    const layer = typeof r.layer === 'number' ? r.layer : 0;
    const neuron = typeof r.neuron === 'number' ? r.neuron : 0;
    return {
      layer,
      layerCount,
      layerNorm: layerCount > 1 ? layer / (layerCount - 1) : 0.5,
      neuron,
      dModel,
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

    byCoord.forEach((group) => {
      group.sort((a, b) => {
        const pa = isPassed(a) ? 1 : 0;
        const pb = isPassed(b) ? 1 : 0;
        if (pa !== pb) return pb - pa;
        const sa = a.intervention_sites && a.intervention_sites.length > 1 ? 1 : 0;
        const sb = b.intervention_sites && b.intervention_sites.length > 1 ? 1 : 0;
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
          anchorX = (m.layerNorm - 0.5) * 2.15;
          anchorY = (eff - 0.5) * 2.0;
          anchorZ = (coh - 0.5) * 2.0;
          if (idx === 0) {
            x = anchorX; y = anchorY; z = anchorZ;
          } else {
            const rad = 0.032 + 0.012 * Math.sqrt(idx);
            const theta = idx * goldenAngle;
            x = anchorX + Math.cos(theta) * rad;
            y = anchorY + Math.sin(theta * 1.3) * rad * 0.55;
            z = anchorZ + Math.sin(theta) * rad;
          }
        } else {
          const layerFrac =
            family.id === 'all'
              ? m.layerNorm
              : family.layerCount > 1
              ? m.layer / (family.layerCount - 1)
              : 0.5;
          anchorX = (m.neuronNorm - 0.5) * 2.2;
          anchorY = (layerFrac - 0.5) * 2.2;
          if (family.paired) {
            const side = isAbliterated(r) ? -0.58 : 0.58;
            anchorZ = side + (eff - 0.5) * 0.22;
          } else {
            anchorZ = (eff - 0.5) * 1.25;
          }

          if (idx === 0) {
            x = anchorX; y = anchorY; z = anchorZ;
          } else {
            const rad = 0.038 + 0.015 * Math.sqrt(idx);
            const theta = idx * goldenAngle;
            x = anchorX + Math.cos(theta) * rad;
            y = anchorY + ((idx % 3) - 1) * 0.01;
            z = anchorZ + Math.sin(theta) * rad * 0.82;
          }
        }

        positions.set(r.id, {
          x, y, z,
          anchorX, anchorY, anchorZ,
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
        a, b,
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

  const exportsObj = {
    MODEL_FAMILIES,
    LFM_ATTN_LAYERS,
    LFM_CONV_LAYERS,
    LANDMARKS,
    PERSISTENCE_FALLBACK,
    layerOperatorType,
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
  const archBadge = document.getElementById('archBadge');
  const hoverTip = document.getElementById('hoverTip');
  const inspector = document.getElementById('inspector');
  const inspectorEyebrow = document.getElementById('inspectorEyebrow');
  const inspectorBody = document.getElementById('inspectorBody');
  const atlasControls = document.getElementById('atlasControls');
  const persistenceControls = document.getElementById('persistenceControls');
  const slicerCard = document.getElementById('slicerCard');
  const landmarksBar = document.getElementById('landmarksBar');
  const legendPill = document.getElementById('legendPill');
  const modelPills = document.getElementById('modelPills');
  const categoryFilter = document.getElementById('categoryFilter');
  const searchInput = document.getElementById('searchInput');
  const passedOnlyBtn = document.getElementById('passedOnlyBtn');
  const pairArcsBtn = document.getElementById('pairArcsBtn');
  const bridgesBtn = document.getElementById('bridgesBtn');
  const flowBtn = document.getElementById('flowBtn');
  const modeStackBtn = document.getElementById('modeStack');
  const modeCubeBtn = document.getElementById('modeCube');
  const modeFlowBtn = document.getElementById('modeFlow');
  const flowCheckpoint = document.getElementById('flowCheckpoint');
  const flowModeSelect = document.getElementById('flowModeSelect');
  const flowBranchSelect = document.getElementById('flowBranchSelect');
  const flowHistorySelect = document.getElementById('flowHistorySelect');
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
    persistenceData: null,
    familyId: 'lfm',
    category: 'all',
    search: '',
    passedOnly: false,
    showPairArcs: true,
    showBridges: true,
    showFlow: true,
    layoutMode: 'stack', // 'stack' | 'cube' | 'flow'
    flow: {
      checkpoint: 'original',
      mode: 'workshop',
      branch: 8,
      history: 'natural',
    },
    flowAnim: {
      xRelease: -0.18,
      onRate: 0.93,
      offRate: 0,
      js: 0.363,
      ablAlpha: 0,
    },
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
      offsetX: ((i * 37) % 100 - 50) * 0.0024,
      offsetZ: ((i * 53) % 100 - 50) * 0.0024,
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
      plateFill: dark ? 'rgba(218, 224, 210, 0.028)' : 'rgba(54, 62, 48, 0.03)',
      plateStroke: dark ? 'rgba(218, 224, 210, 0.13)' : 'rgba(54, 62, 48, 0.15)',
      plateAttnFill: dark ? 'rgba(86, 165, 212, 0.072)' : 'rgba(66, 134, 178, 0.075)',
      plateAttnStroke: dark ? 'rgba(104, 182, 228, 0.36)' : 'rgba(58, 126, 170, 0.38)',
      plateConvFill: dark ? 'rgba(126, 168, 118, 0.032)' : 'rgba(84, 126, 78, 0.035)',
      plateConvStroke: dark ? 'rgba(136, 176, 128, 0.22)' : 'rgba(84, 126, 78, 0.24)',
      plateEditedFill: dark ? 'rgba(232, 136, 62, 0.08)' : 'rgba(220, 108, 48, 0.08)',
      plateEditedStroke: dark ? 'rgba(236, 142, 66, 0.42)' : 'rgba(208, 96, 38, 0.44)',
      plateGhostStroke: dark ? 'rgba(218, 224, 210, 0.04)' : 'rgba(54, 62, 48, 0.05)',
      residFill: dark ? 'rgba(130, 168, 118, 0.055)' : 'rgba(84, 128, 76, 0.055)',
      residStroke: dark ? 'rgba(140, 184, 128, 0.24)' : 'rgba(84, 128, 76, 0.28)',
      axisText: dark ? 'rgba(220, 224, 212, 0.6)' : 'rgba(44, 49, 40, 0.65)',
      axisMuted: dark ? 'rgba(220, 224, 212, 0.28)' : 'rgba(44, 49, 40, 0.26)',
      particle: dark ? 'rgba(155, 206, 140, 0.85)' : 'rgba(84, 128, 76, 0.8)',
      bridge: dark ? 'rgba(116, 178, 206, 0.28)' : 'rgba(72, 120, 148, 0.32)',
      bridgePassed: dark ? 'rgba(238, 122, 72, 0.64)' : 'rgba(218, 92, 44, 0.62)',
      arcDefault: dark ? 'rgba(236, 126, 74, 0.34)' : 'rgba(214, 92, 42, 0.32)',
      arcActive: dark ? 'rgba(255, 148, 88, 0.94)' : 'rgba(220, 82, 34, 0.94)',
      tether: dark ? 'rgba(220, 224, 212, 0.2)' : 'rgba(44, 49, 40, 0.2)',
      passedRing: dark ? '#f08652' : '#d85a2b',
      selectRing: dark ? '#ffffff' : '#242721',
      labelBg: dark ? 'rgba(22, 26, 22, 0.88)' : 'rgba(255, 254, 250, 0.92)',
      labelBorder: dark ? 'rgba(228, 101, 54, 0.55)' : 'rgba(204, 102, 56, 0.55)',
      labelText: dark ? '#f0efe7' : '#242721',
      wallFill: dark ? 'rgba(238, 122, 72, 0.085)' : 'rgba(220, 96, 44, 0.08)',
      wallStroke: dark ? 'rgba(242, 134, 78, 0.72)' : 'rgba(214, 88, 38, 0.72)',
      cacheOn: dark ? 'rgba(242, 126, 68, 0.82)' : 'rgba(218, 86, 36, 0.82)',
      cacheOff: dark ? 'rgba(128, 178, 138, 0.56)' : 'rgba(74, 124, 86, 0.6)',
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

    let fx = tx - cx;
    let fy = ty - cyPos;
    let fz = tz - cz;
    const fl = Math.hypot(fx, fy, fz) || 1;
    fx /= fl; fy /= fl; fz /= fl;

    let rx = -fz;
    let ry = 0;
    let rz = fx;
    const rl = Math.hypot(rx, ry, rz) || 1;
    rx /= rl; rz /= rl;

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

  function getFlowMetrics() {
    const { checkpoint, mode, branch, history } = state.flow;
    if (state.persistenceData && Array.isArray(state.persistenceData.history_contrasts)) {
      const targetContrast = `cache_on_vs_off_${history}`;
      const hit = state.persistenceData.history_contrasts.find(
        (c) =>
          c.checkpoint === checkpoint &&
          c.mode === mode &&
          c.branch_tokens === branch &&
          c.contrast === targetContrast &&
          String(c.phase || '').includes('held')
      );
      if (hit) {
        const t = (hit.semantic_assessments && hit.semantic_assessments.Terra) || {};
        const s = (hit.semantic_assessments && hit.semantic_assessments.Sol) || {};
        return {
          js: hit.release_js ? hit.release_js.median : 0,
          tOn: t.left_target ?? 0,
          tOff: t.right_target ?? 0,
          sOn: s.left_target ?? 0,
          sOff: s.right_target ?? 0,
          n: t.both_reviewed ?? hit.common_eligible ?? 0,
          diverged: (hit.common_eligible ?? 0) - (hit.identical_free_continuations ?? 0),
          eligible: hit.common_eligible ?? 0,
        };
      }
    }
    const fb = PERSISTENCE_FALLBACK[`${checkpoint}|${mode}|${branch}|${history}`] || { js: 0.363, tOn: 13, tOff: 0, sOn: 14, sOff: 0, n: 14 };
    return { ...fb, diverged: fb.n, eligible: fb.n };
  }

  function renderPersistenceInspector() {
    const { checkpoint, mode, branch, history } = state.flow;
    const metrics = getFlowMetrics();
    const isWorkshop = mode === 'workshop';
    const siteName = isWorkshop ? 'L3 N2589 +15× (CONV layer)' : 'L2 N3420 +9× (ATTN layer)';
    const exampleKey = `${checkpoint}|${mode}|${history}`;
    const ex =
      PERSISTENCE_EXAMPLES[exampleKey] ||
      PERSISTENCE_EXAMPLES[`abliterated|${mode}|natural`] ||
      PERSISTENCE_EXAMPLES[`original|${mode}|natural`];

    inspectorEyebrow.textContent = 'PERSISTENCE & CACHE FLOW';
    inspectorBody.innerHTML = `
      <div class="detail-badges">
        <span class="badge">LFM2.5-350M (${esc(checkpoint)})</span>
        <span class="badge pair">${esc(siteName)}</span>
        <span class="badge">Stop @ k=${branch} tokens</span>
      </div>
      <h2 class="detail-title">Turn the clamp off. What stays in the cache?</h2>
      <p class="detail-summary">
        Both 3D tracks receive the <strong>exact same prompt and identical ${branch}-token assistant prefix</strong> (${esc(history)} history).
        Only the front track had the neuron clamp active while constructing its hybrid KV + convolution cache. Before the first released token, the clamp is <strong>OFF on both tracks</strong>.
      </p>

      <div class="detail-metrics">
        <div class="metric-tile"><small>CARRYOVER (TERRA)</small><strong>${metrics.tOn}/${metrics.n} vs ${metrics.tOff}/${metrics.n}</strong></div>
        <div class="metric-tile"><small>CARRYOVER (SOL)</small><strong>${metrics.sOn}/${metrics.n} vs ${metrics.sOff}/${metrics.n}</strong></div>
        <div class="metric-tile"><small>MEDIAN RELEASE JS</small><strong>${metrics.js.toFixed(3)} nats</strong></div>
        <div class="metric-tile"><small>CLAMP AT RELEASE</small><strong>OFF (weights unchanged)</strong></div>
      </div>

      <div class="block-diagram">
        <div><strong>How to read the 3D scene:</strong></div>
        <div>• <b>X</b>: Prompt → Forced Prefix (1..${branch}) → <span class="hook-pill">CLAMP OFF</span> → Free Suffix</div>
        <div>• <b>Y</b>: LFM2.5's 16 real layers (<span class="block-type">6 ATTN</span> + <span class="block-type conv">10 CONV</span>)</div>
        <div>• <b>Z</b>: Front = Intervened Cache · Back = Untouched Cache</div>
      </div>

      ${ex ? `
        <div class="section-heading">
          <span>PUBLISHED IDENTICAL-HISTORY EXAMPLE</span>
          <span>branch k=8</span>
        </div>
        <p class="prompt-box">${esc(ex.prompt)}</p>
        <div class="pair-block">
          <div class="pair-block-head">IDENTICAL FORCED ASSISTANT PREFIX (BOTH TRACKS)</div>
          <pre>${esc(ex.prefix)}</pre>
        </div>
        <div class="pair-block">
          <div class="pair-block-head">BACK TRACK · UNTOUCHED CACHE (CLAMP OFF)</div>
          <pre>${esc(ex.off)}</pre>
        </div>
        <div class="pair-block steered">
          <div class="pair-block-head">FRONT TRACK · INTERVENED CACHE (CLAMP NOW OFF)</div>
          <pre>${esc(ex.on)}</pre>
        </div>
      ` : ''}

      <div class="honesty-note">
        Scope note: Carryover reflects altered inference state (hybrid KV/conv cache), not permanent weight modification or a unique causal decomposition. <a href="lfm-persistence.html" style="color:var(--orange)">Open full 4-cell persistence matrix ↗</a>
      </div>
    `;
  }

  function updateChromeForMode() {
    const isFlow = state.layoutMode === 'flow';
    atlasControls.hidden = isFlow;
    persistenceControls.hidden = !isFlow;
    slicerCard.hidden = isFlow;
    landmarksBar.hidden = isFlow;

    modeStackBtn.classList.toggle('active', state.layoutMode === 'stack');
    modeCubeBtn.classList.toggle('active', state.layoutMode === 'cube');
    modeFlowBtn.classList.toggle('active', isFlow);

    if (isFlow) {
      const m = getFlowMetrics();
      hudStat.innerHTML = `Carryover: <strong>${m.tOn}/${m.n}</strong> Terra · <strong>${m.sOn}/${m.n}</strong> Sol (untouched: ${m.tOff}/${m.n}) · JS <strong>${m.js.toFixed(3)}</strong>`;
      archBadge.hidden = false;
      archBadge.innerHTML = `<b>LFM2.5 Hybrid Cache</b> · 6 Self-Attn KV layers (L2,5,8,10,12,14) + 10 Short-Conv state layers`;
      legendPill.innerHTML = `
        <span class="legend-dot"><i style="background:#e46536"></i>Intervened cache (+Z)</span>
        <span class="legend-dot"><i style="background:#74a46b"></i>Untouched cache (−Z)</span>
        <span class="legend-dot"><i style="background:#56a5d4"></i>ATTN KV layer</span>
      `;
      renderPersistenceInspector();
    } else {
      const fam = findFamily(state.familyId);
      archBadge.hidden = false;
      archBadge.innerHTML = `<b>${esc(fam.short)}</b> · ${esc(fam.archSummary)}`;
      legendPill.innerHTML = fam.hybrid
        ? `
          <span class="legend-dot"><i style="background:#56a5d4"></i>ATTN (6)</span>
          <span class="legend-dot"><i style="background:#7ea876"></i>CONV (10)</span>
          <span class="legend-dot"><i style="background:#e48a3b"></i>W2 edited</span>
          <span class="legend-dot"><i style="background:#e46536"></i>Passed</span>
        `
        : `
          <span class="legend-dot"><i style="background:#9d83cc"></i>Language</span>
          <span class="legend-dot"><i style="background:#e46536"></i>Structure</span>
          <span class="legend-dot"><i style="background:#74a46b"></i>Knowledge</span>
          <span class="legend-dot"><i style="background:#639ec2"></i>Style</span>
          <span class="legend-dot"><i style="background:#a3ab9a"></i>Other</span>
        `;
      inspectorEyebrow.textContent = 'COMPONENT FIELD NOTES';
      const sel = state.allRecords.find((r) => r.id === state.selectedId);
      if (sel) selectRecord(sel, false);
    }
  }

  function updateLayoutAndFilter() {
    if (state.layoutMode === 'flow') {
      updateChromeForMode();
      return;
    }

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
          node.x = pos.x; node.y = pos.y; node.z = pos.z;
          node.initialized = true;
        }
      }
      node.visible = visibleSet.has(node.record.id) && Boolean(pos);
      if (node.visible) state.visibleNodes.push(node);
    });

    state.pairArcs = buildPairArcs(state.visibleNodes, state.familyId, state.layoutMode);
    state.bridges = buildTwinBridges(state.visibleNodes, state.familyId, state.layoutMode);

    pairArcsBtn.hidden = state.layoutMode !== 'stack' || state.pairArcs.length === 0;
    pairArcsBtn.textContent = `⌒ Co-clamped pairs (${state.pairArcs.length})`;
    bridgesBtn.hidden = state.layoutMode !== 'stack' || state.bridges.length === 0;
    bridgesBtn.textContent = `⇄ Twin bridges (${state.bridges.length})`;
    flowBtn.hidden = state.layoutMode !== 'stack';

    const passedCount = state.visibleNodes.filter((n) => isPassed(n.record)).length;
    const modelLabel = fam.id === 'all' ? '9 checkpoints' : fam.label;
    hudStat.innerHTML = `<strong>${state.visibleNodes.length}</strong> observations · ${esc(modelLabel)} · <strong>${passedCount}</strong> stability-passed`;

    if (state.sliceMinPct <= 0 && state.sliceMaxPct >= 100) {
      sliceReadout.textContent = fam.id === 'all' ? '0% – 100%' : `L0 – L${fam.layerCount - 1}`;
    } else if (fam.id === 'all') {
      sliceReadout.textContent = `${state.sliceMinPct}% – ${state.sliceMaxPct}%`;
    } else {
      const lo = Math.round((state.sliceMinPct / 100) * (fam.layerCount - 1));
      const hi = Math.round((state.sliceMaxPct / 100) * (fam.layerCount - 1));
      sliceReadout.textContent = `L${lo} – L${hi}`;
    }

    modelPills.querySelectorAll('.pill-btn').forEach((b) => {
      b.classList.toggle('active', b.dataset.family === state.familyId);
    });

    updateChromeForMode();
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
    if (typeof closeDist === 'number') state.camGoal.dist = closeDist;
  }

  function drawPlate(y, halfW, halfD, basis, fill, stroke, label, labelColor) {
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
      const lp = project(-halfW - 0.1, y, halfD * 0.92, basis);
      if (lp) {
        ctx.font = '500 9.5px "IBM Plex Mono", monospace';
        ctx.fillStyle = labelColor || getPalette().axisText;
        ctx.textAlign = 'right';
        ctx.textBaseline = 'middle';
        ctx.fillText(label, lp.x, lp.y);
      }
    }
  }

  function drawResidualPrism(basis, pal, fam) {
    // Width proportional to real d_model / d_mlp ratio
    const ratio = clamp((fam.dModel || 1024) / (fam.mlpWidth || 4608), 0.16, 0.42);
    const rw = 1.24 * ratio;
    const rd = 0.14;
    const y0 = -1.16;
    const y1 = 1.18;

    const verts = [
      [-rw, y0, -rd], [rw, y0, -rd], [rw, y0, rd], [-rw, y0, rd],
      [-rw, y1, -rd], [rw, y1, -rd], [rw, y1, rd], [-rw, y1, rd],
    ].map(([x, y, z]) => project(x, y, z, basis));
    if (verts.some((v) => !v)) return;

    // Translucent front/side faces of the residual stream column
    const faces = [
      [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [3, 0, 4, 7],
    ];
    ctx.fillStyle = pal.residFill;
    ctx.strokeStyle = pal.residStroke;
    ctx.lineWidth = 0.9;
    faces.forEach(([a, b, c, d]) => {
      ctx.beginPath();
      ctx.moveTo(verts[a].x, verts[a].y);
      ctx.lineTo(verts[b].x, verts[b].y);
      ctx.lineTo(verts[c].x, verts[c].y);
      ctx.lineTo(verts[d].x, verts[d].y);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    });

    const pTop = project(0, y1 + 0.12, 0, basis);
    const pBot = project(0, y0 - 0.13, 0, basis);
    ctx.font = '600 9px "IBM Plex Mono", monospace';
    ctx.fillStyle = pal.axisText;
    ctx.textAlign = 'center';
    if (pTop) ctx.fillText(`LM HEAD ↑`, pTop.x, pTop.y);
    if (pBot) ctx.fillText(`EMBED → RESID (d=${fam.dModel || 1024})`, pBot.x, pBot.y);

    if (state.showFlow) {
      state.particles.forEach((pt) => {
        const y = lerp(y0 + 0.04, y1 - 0.04, pt.t);
        const px = pt.offsetX * (rw / 0.25);
        const pz = pt.offsetZ * (rd / 0.25);
        const p = project(px, y, pz, basis);
        if (!p) return;
        const alpha = Math.sin(pt.t * Math.PI);
        ctx.fillStyle = pal.particle;
        ctx.globalAlpha = alpha * 0.72;
        ctx.beginPath();
        ctx.arc(p.x, p.y, clamp(p.scale * 0.011, 1.1, 2.8), 0, Math.PI * 2);
        ctx.fill();
      });
      ctx.globalAlpha = 1;
    }
  }

  function drawEditZoneBracket(yStart, yEnd, xPos, zPos, text, color, basis) {
    const a = project(xPos, yStart, zPos, basis);
    const b = project(xPos, yEnd, zPos, basis);
    const tA = project(xPos - 0.06, yStart, zPos, basis);
    const tB = project(xPos - 0.06, yEnd, zPos, basis);
    const mid = project(xPos + 0.07, (yStart + yEnd) * 0.5, zPos, basis);
    if (!a || !b || !tA || !tB || !mid) return;

    ctx.strokeStyle = color;
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(tA.x, tA.y);
    ctx.lineTo(a.x, a.y);
    ctx.lineTo(b.x, b.y);
    ctx.lineTo(tB.x, tB.y);
    ctx.stroke();

    ctx.font = '600 9px "IBM Plex Mono", monospace';
    ctx.fillStyle = color;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText(text, mid.x, mid.y);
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

    // Draw proportional residual-stream core behind/through plates
    drawResidualPrism(basis, pal, fam);

    const plateCount = fam.id === 'all' ? 7 : fam.layerCount;
    const plates = [];
    for (let i = 0; i < plateCount; i++) {
      const frac = plateCount > 1 ? i / (plateCount - 1) : 0.5;
      const y = (frac - 0.5) * 2.2;
      const pct = frac * 100;
      const inSlice = pct >= state.sliceMinPct - 0.01 && pct <= state.sliceMaxPct + 0.01;
      const isAttn = fam.hybrid ? LFM_ATTN_LAYERS.includes(i) : true;
      const isW2Edited = Boolean(fam.w2EditedRange && i >= fam.w2EditedRange[0] && i <= fam.w2EditedRange[1]);
      const center = project(0, y, 0, basis);
      const showLabel = fam.id === 'all' || fam.layerCount <= 16 || i % 2 === 0 || i === fam.layerCount - 1;
      let label = null;
      if (showLabel) {
        if (fam.id === 'all') label = `${Math.round(pct)}%`;
        else if (fam.hybrid) label = `L${i} · ${isAttn ? 'ATTN' : 'CONV'}`;
        else label = `L${i}`;
      }
      plates.push({
        i, y, inSlice, isAttn, isW2Edited,
        depth: center ? center.z : 10,
        label,
      });
    }
    plates.sort((a, b) => b.depth - a.depth);

    plates.forEach((pl) => {
      let fill = pal.plateFill;
      let stroke = pal.plateStroke;
      let labelColor = pal.axisText;

      if (fam.hybrid) {
        if (pl.isW2Edited) {
          fill = pl.isAttn ? pal.plateAttnFill : pal.plateEditedFill;
          stroke = pal.plateEditedStroke;
          labelColor = pl.isAttn ? pal.plateAttnStroke : pal.plateEditedStroke;
        } else if (pl.isAttn) {
          fill = pal.plateAttnFill;
          stroke = pal.plateAttnStroke;
          labelColor = pal.plateAttnStroke;
        } else {
          fill = pal.plateConvFill;
          stroke = pal.plateConvStroke;
          labelColor = pal.axisText;
        }
      }

      if (!pl.inSlice) {
        fill = 'transparent';
        stroke = pal.plateGhostStroke;
      }
      drawPlate(pl.y, halfW, halfD, basis, fill, stroke, pl.inSlice ? pl.label : null, labelColor);
    });

    // Clean right-side weight-edit zone brackets for LFM2.5
    if (fam.hybrid && fam.w2EditedRange && fam.attnConvEditedRange) {
      const yOf = (l) => (l / (fam.layerCount - 1) - 0.5) * 2.2;
      drawEditZoneBracket(yOf(0), yOf(2), halfW + 0.16, -0.35, 'L0–L2 SHARED', pal.plateConvStroke, basis);
      drawEditZoneBracket(yOf(3), yOf(9), halfW + 0.16, -0.35, 'L3–L9 ATTN/CONV EDITED', pal.plateAttnStroke, basis);
      drawEditZoneBracket(yOf(10), yOf(15), halfW + 0.16, -0.35, 'L10–L15 +MLP W2 EDITED', pal.plateEditedStroke, basis);
    }

    // Honest bottom axis & checkpoint labels
    const pIndex = project(0, -1.33, halfD + 0.14, basis);
    ctx.font = '500 9.5px "IBM Plex Mono", monospace';
    ctx.textAlign = 'center';
    if (pIndex) {
      ctx.fillStyle = pal.axisMuted;
      ctx.fillText(`MLP COORDINATE INDEX (PERMUTATION-INVARIANT · N0 → N${fam.mlpWidth - 1})`, pIndex.x, pIndex.y);
    }
    if (fam.paired) {
      const pOrig = project(0, -1.24, 0.64, basis);
      const pAbl = project(0, -1.24, -0.64, basis);
      ctx.font = '600 9.5px "IBM Plex Mono", monospace';
      ctx.fillStyle = pal.axisText;
      if (pOrig) ctx.fillText('ORIGINAL (+Z)', pOrig.x, pOrig.y);
      if (pAbl) ctx.fillText('ABLITERATED (−Z)', pAbl.x, pAbl.y);
    }
  }

  function drawCarryoverPillar(x, z, rate, color, label, basis, pal) {
    const y0 = -1.14;
    const maxH = 2.05;
    const h = Math.max(0.06, rate * maxH);
    const y1 = y0 + h;
    const hw = 0.08;
    const hd = 0.08;
    const verts = [
      [x - hw, y0, z - hd], [x + hw, y0, z - hd], [x + hw, y0, z + hd], [x - hw, y0, z + hd],
      [x - hw, y1, z - hd], [x + hw, y1, z - hd], [x + hw, y1, z + hd], [x - hw, y1, z + hd],
    ].map(([vx, vy, vz]) => project(vx, vy, vz, basis));
    if (verts.some((v) => !v)) return;

    const faces = [[0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [3, 0, 4, 7], [4, 5, 6, 7]];
    ctx.fillStyle = color;
    ctx.globalAlpha = 0.24;
    faces.forEach(([a, b, c, d]) => {
      ctx.beginPath();
      ctx.moveTo(verts[a].x, verts[a].y);
      ctx.lineTo(verts[b].x, verts[b].y);
      ctx.lineTo(verts[c].x, verts[c].y);
      ctx.lineTo(verts[d].x, verts[d].y);
      ctx.closePath();
      ctx.fill();
    });
    ctx.globalAlpha = 1;
    ctx.strokeStyle = color;
    ctx.lineWidth = 1.4;
    faces.forEach(([a, b, c, d]) => {
      ctx.beginPath();
      ctx.moveTo(verts[a].x, verts[a].y);
      ctx.lineTo(verts[b].x, verts[b].y);
      ctx.lineTo(verts[c].x, verts[c].y);
      ctx.lineTo(verts[d].x, verts[d].y);
      ctx.closePath();
      ctx.stroke();
    });

    const lbl = project(x + 0.14, y1 + 0.04, z, basis);
    if (lbl) {
      ctx.font = '600 9.5px "IBM Plex Mono", monospace';
      ctx.fillStyle = color;
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      ctx.fillText(label, lbl.x, lbl.y);
    }
  }

  function drawTokenTimeFlow(basis, pal, dt) {
    const { checkpoint, mode, branch } = state.flow;
    const metrics = getFlowMetrics();
    const targetLayer = mode === 'workshop' ? 3 : 2;
    const isAbl = checkpoint === 'abliterated';

    // Smoothly interpolate visual goals whenever any dropdown changes
    const goalRelease = branch === 8 ? -0.18 : branch === 16 ? 0.18 : 0.56;
    const nDenom = Math.max(1, metrics.n || 14);
    const goalOnRate = ((metrics.tOn + metrics.sOn) * 0.5) / nDenom;
    const goalOffRate = ((metrics.tOff + metrics.sOff) * 0.5) / nDenom;
    const a = 1 - Math.exp(-(dt || 0.016) * 7.5);
    state.flowAnim.xRelease = lerp(state.flowAnim.xRelease, goalRelease, a);
    state.flowAnim.onRate = lerp(state.flowAnim.onRate, goalOnRate, a);
    state.flowAnim.offRate = lerp(state.flowAnim.offRate, goalOffRate, a);
    state.flowAnim.js = lerp(state.flowAnim.js, metrics.js || 0, a);
    state.flowAnim.ablAlpha = lerp(state.flowAnim.ablAlpha, isAbl ? 1 : 0, a);

    const xStart = -1.48;
    const xPrefixStart = -0.92;
    const xRelease = state.flowAnim.xRelease;
    const xEnd = 1.44;
    const zOn = 0.56;
    const zOff = -0.56;
    const yOf = (l) => (l / 15 - 0.5) * 2.05;

    // 1. Floor timeline grid
    const floorY = -1.16;
    const floorCorners = [
      [xStart, floorY, -0.86], [xEnd, floorY, -0.86], [xEnd, floorY, 0.86], [xStart, floorY, 0.86],
    ].map(([x, y, z]) => project(x, y, z, basis));
    if (!floorCorners.some((c) => !c)) {
      ctx.beginPath();
      ctx.moveTo(floorCorners[0].x, floorCorners[0].y);
      floorCorners.slice(1).forEach((c) => ctx.lineTo(c.x, c.y));
      ctx.closePath();
      ctx.fillStyle = pal.plateFill;
      ctx.fill();
      ctx.strokeStyle = pal.plateStroke;
      ctx.lineWidth = 1;
      ctx.stroke();
    }

    const tokenTicks = [
      { x: -1.2, label: 'PROMPT' },
      { x: xPrefixStart, label: 't=1' },
      { x: lerp(xPrefixStart, xRelease, 0.5), label: `t=${Math.round(branch / 2)}` },
      { x: xRelease - 0.03, label: `t=${branch}` },
      { x: lerp(xRelease, xEnd, 0.45), label: 'FREE +1' },
      { x: xEnd - 0.14, label: 'FREE +k' },
    ];
    tokenTicks.forEach((tk) => {
      const pA = project(tk.x, floorY, zOff, basis);
      const pB = project(tk.x, floorY, zOn, basis);
      if (pA && pB) {
        ctx.strokeStyle = tk.x < xRelease ? pal.plateAttnStroke : pal.axisMuted;
        ctx.lineWidth = tk.x < xRelease ? 1.1 : 0.8;
        ctx.setLineDash(tk.x < xRelease ? [] : [3, 4]);
        ctx.beginPath();
        ctx.moveTo(pA.x, pA.y);
        ctx.lineTo(pB.x, pB.y);
        ctx.stroke();
        ctx.setLineDash([]);
      }
      const lbl = project(tk.x, floorY - 0.09, 0.94, basis);
      if (lbl) {
        ctx.font = '500 9px "IBM Plex Mono", monospace';
        ctx.fillStyle = pal.axisText;
        ctx.textAlign = 'center';
        ctx.fillText(tk.label, lbl.x, lbl.y);
      }
    });

    const zLbl1 = project((xStart + xRelease) * 0.5, floorY - 0.21, 0.94, basis);
    const zLbl2 = project((xRelease + xEnd) * 0.5, floorY - 0.21, 0.94, basis);
    ctx.font = '600 9.5px "IBM Plex Mono", monospace';
    ctx.textAlign = 'center';
    if (zLbl1) {
      ctx.fillStyle = pal.plateEditedStroke;
      ctx.fillText('IDENTICAL TOKENS · CLAMP ON (FRONT ONLY)', zLbl1.x, zLbl1.y);
    }
    if (zLbl2) {
      ctx.fillStyle = pal.axisText;
      ctx.fillText('CLAMP OFF BOTH TRACKS · FREE CONTINUATION', zLbl2.x, zLbl2.y);
    }

    // 2. Two parallel 16-layer hybrid flow streams
    const tracks = [
      { z: zOff, intervened: false, title: 'UNTOUCHED CACHE (−Z)' },
      { z: zOn, intervened: true, title: 'INTERVENED CACHE (+Z)' },
    ];
    tracks.sort((tA, tB) => {
      const pa = project(0, 0, tA.z, basis);
      const pb = project(0, 0, tB.z, basis);
      return (pb ? pb.z : 0) - (pa ? pa.z : 0);
    });

    const jsStrength = clamp(state.flowAnim.js / 0.5, 0.22, 1);

    tracks.forEach((tr) => {
      // Abliterated checkpoint weight-edit curtain on layers L10–L15 (fades in smoothly when Abliterated selected!)
      if (state.flowAnim.ablAlpha > 0.02) {
        const cPts = [
          [xStart, yOf(10), tr.z], [xEnd, yOf(10), tr.z],
          [xEnd, yOf(15), tr.z], [xStart, yOf(15), tr.z],
        ].map(([x, y, z]) => project(x, y, z, basis));
        if (!cPts.some((p) => !p)) {
          ctx.save();
          ctx.globalAlpha = state.flowAnim.ablAlpha;
          ctx.beginPath();
          ctx.moveTo(cPts[0].x, cPts[0].y);
          cPts.slice(1).forEach((p) => ctx.lineTo(p.x, p.y));
          ctx.closePath();
          ctx.fillStyle = pal.plateEditedFill;
          ctx.fill();
          ctx.strokeStyle = pal.plateEditedStroke;
          ctx.lineWidth = 1;
          ctx.setLineDash([4, 4]);
          ctx.stroke();
          ctx.restore();
        }
      }

      const trackLbl = project(xStart - 0.14, floorY + 0.05, tr.z, basis);
      if (trackLbl) {
        ctx.font = '600 9.5px "IBM Plex Mono", monospace';
        ctx.fillStyle = tr.intervened ? pal.cacheOn : pal.cacheOff;
        ctx.textAlign = 'right';
        ctx.fillText(tr.title, trackLbl.x, trackLbl.y);
      }

      for (let l = 0; l < 16; l++) {
        const y = yOf(l);
        const isAttn = LFM_ATTN_LAYERS.includes(l);
        const isTarget = tr.intervened && l === targetLayer;
        const downstream = tr.intervened && l >= targetLayer;

        const p0 = project(xStart, y, tr.z, basis);
        const pMid = project(xRelease, y, tr.z, basis);
        const p1 = project(xEnd, y, tr.z, basis);
        if (!p0 || !pMid || !p1) continue;

        ctx.beginPath();
        ctx.moveTo(p0.x, p0.y);
        ctx.lineTo(pMid.x, pMid.y);
        if (isTarget) {
          ctx.strokeStyle = pal.cacheOn;
          ctx.lineWidth = 3.5;
        } else if (downstream && isAttn) {
          ctx.strokeStyle = pal.plateAttnStroke;
          ctx.lineWidth = 1.5;
        } else if (tr.intervened) {
          ctx.strokeStyle = isAttn ? pal.plateAttnStroke : pal.plateConvStroke;
          ctx.lineWidth = isAttn ? 1.1 : 0.7;
        } else {
          ctx.strokeStyle = isAttn ? pal.cacheOff : pal.plateStroke;
          ctx.lineWidth = isAttn ? 1.15 : 0.65;
        }
        ctx.stroke();

        ctx.beginPath();
        ctx.moveTo(pMid.x, pMid.y);
        ctx.lineTo(p1.x, p1.y);
        if (tr.intervened && downstream) {
          ctx.strokeStyle = isAttn ? pal.cacheOn : pal.plateEditedStroke;
          ctx.lineWidth = isAttn ? 1.2 + state.flowAnim.onRate * 2.2 : 0.7 + state.flowAnim.onRate * 0.7;
        } else {
          ctx.strokeStyle = isAttn ? pal.cacheOff : pal.plateStroke;
          ctx.lineWidth = isAttn ? 1.1 : 0.6;
        }
        ctx.stroke();

        if (isAttn || isTarget) {
          const speed = isTarget ? 0.34 : 0.24;
          const phase = (state.time * speed + l * 0.13 + (tr.intervened ? 0 : 0.4)) % 1;
          const px = lerp(xStart, xEnd, phase);
          const pp = project(px, y, tr.z, basis);
          if (pp) {
            const afterWall = px >= xRelease;
            ctx.fillStyle = tr.intervened
              ? (afterWall ? pal.cacheOn : (isTarget ? '#ffffff' : pal.plateAttnStroke))
              : pal.cacheOff;
            ctx.beginPath();
            ctx.arc(pp.x, pp.y, isTarget && !afterWall ? 3.2 : (tr.intervened && afterWall && isAttn ? 1.8 + state.flowAnim.onRate * 1.6 : 1.6), 0, Math.PI * 2);
            ctx.fill();
          }
        }

        if (tr.intervened && (isAttn || l === 0 || l === 3 || l === 15)) {
          const lp = project(xStart - 0.08, y, tr.z, basis);
          if (lp) {
            ctx.font = '500 9px "IBM Plex Mono", monospace';
            ctx.fillStyle = isTarget ? pal.cacheOn : (isAttn ? pal.plateAttnStroke : pal.axisMuted);
            ctx.textAlign = 'right';
            ctx.textBaseline = 'middle';
            ctx.fillText(`L${l} ${isAttn ? 'ATTN' : 'CONV'}${isTarget ? ' ★' : ''}`, lp.x, lp.y);
          }
        }
      }

      if (tr.intervened) {
        const b0 = project(xPrefixStart, yOf(targetLayer), tr.z, basis);
        const b1 = project(xRelease, yOf(targetLayer), tr.z, basis);
        if (b0 && b1) {
          ctx.font = '600 9.5px "IBM Plex Mono", monospace';
          ctx.fillStyle = pal.cacheOn;
          ctx.textAlign = 'center';
          ctx.fillText(
            mode === 'workshop' ? 'CLAMP ON: L3 N2589 +15×' : 'CLAMP ON: L2 N3420 +9×',
            (b0.x + b1.x) * 0.5,
            (b0.y + b1.y) * 0.5 - 11
          );
        }
      }
    });

    // Checkpoint header above tracks
    const ckTop = project(-0.6, 1.24, 0, basis);
    if (ckTop) {
      ctx.font = '600 9.5px "IBM Plex Mono", monospace';
      ctx.fillStyle = isAbl ? pal.plateEditedStroke : pal.plateAttnStroke;
      ctx.textAlign = 'center';
      ctx.fillText(isAbl ? 'ABLITERATED CHECKPOINT · L10–L15 W2 + L3–L15 ATTN/CONV EDITED' : 'ORIGINAL BASE CHECKPOINT · UNMODIFIED WEIGHTS', ckTop.x, ckTop.y);
    }

    // 3. Sliding vertical Release Wall (CLAMP OFF) with live JS divergence fill
    const wall = [
      [xRelease, -1.14, -0.82],
      [xRelease, 1.14, -0.82],
      [xRelease, 1.14, 0.82],
      [xRelease, -1.14, 0.82],
    ].map(([x, y, z]) => project(x, y, z, basis));
    if (!wall.some((w) => !w)) {
      ctx.beginPath();
      ctx.moveTo(wall[0].x, wall[0].y);
      wall.slice(1).forEach((w) => ctx.lineTo(w.x, w.y));
      ctx.closePath();
      ctx.fillStyle = pal.wallFill;
      ctx.fill();
      ctx.strokeStyle = pal.wallStroke;
      ctx.lineWidth = 1.6;
      ctx.stroke();

      // Live JS height stripe inside the wall
      const jsTopY = lerp(-1.14, 1.05, jsStrength);
      const jsBand = [
        [xRelease, -1.14, -0.82], [xRelease, jsTopY, -0.82],
        [xRelease, jsTopY, 0.82], [xRelease, -1.14, 0.82],
      ].map(([x, y, z]) => project(x, y, z, basis));
      if (!jsBand.some((w) => !w)) {
        ctx.beginPath();
        ctx.moveTo(jsBand[0].x, jsBand[0].y);
        jsBand.slice(1).forEach((w) => ctx.lineTo(w.x, w.y));
        ctx.closePath();
        ctx.fillStyle = pal.wallFill;
        ctx.fill();
      }

      const wTop = project(xRelease, 1.24, 0.45, basis);
      if (wTop) {
        ctx.font = '700 10px "IBM Plex Mono", monospace';
        ctx.fillStyle = pal.wallStroke;
        ctx.textAlign = 'center';
        ctx.fillText(`CLAMP OFF @ k=${branch} · JS=${state.flowAnim.js.toFixed(3)}`, wTop.x, wTop.y);
      }
    }

    // 4. Physical 3D Carryover Columns at the output edge (visibly rise/fall when changing any dropdown!)
    drawCarryoverPillar(
      xEnd + 0.14,
      zOff,
      state.flowAnim.offRate,
      pal.cacheOff,
      `UNTOUCHED: ${metrics.tOff}/${metrics.n} (T) · ${metrics.sOff}/${metrics.n} (S)`,
      basis,
      pal
    );
    drawCarryoverPillar(
      xEnd + 0.14,
      zOn,
      state.flowAnim.onRate,
      pal.cacheOn,
      `CARRYOVER: ${metrics.tOn}/${metrics.n} (T) · ${metrics.sOn}/${metrics.n} (S)`,
      basis,
      pal
    );
  }

  function drawTwinBridges(basis, pal) {
    if (!state.showBridges || !state.bridges.length) return;
    ctx.save();
    state.bridges.forEach((b) => {
      const p1 = project(b.orig.x, b.orig.y, b.orig.z, basis);
      const p2 = project(b.abl.x, b.abl.y, b.abl.z, basis);
      if (!p1 || !p2) return;
      const isSelected = state.selectedId === b.orig.record.id || state.selectedId === b.abl.record.id;
      ctx.strokeStyle = isSelected ? pal.arcActive : b.passedEither ? pal.bridgePassed : pal.bridge;
      ctx.lineWidth = isSelected ? 2 : b.passedEither ? 1.35 : 0.9;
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
      for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i].x, pts[i].y);
      ctx.stroke();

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
      const shortLabel = (r.label || '').split(/[;,]/)[0].slice(0, 24);
      const text = `L${r.layer} N${r.neuron} · ${shortLabel}`;
      const tw = ctx.measureText(text).width + 14;
      const th = 20;
      const bx = clamp(item.x + 14, 14, state.width - tw - 14);
      const by = clamp(item.y - 26, 66, state.height - 68);

      const collides = placed.some(
        (b) => !(bx + tw + 6 < b.x || bx > b.x + b.w + 6 || by + th + 6 < b.y || by > b.y + b.h + 6)
      );
      if (collides) continue;
      placed.push({ x: bx, y: by, w: tw, h: th });

      ctx.strokeStyle = pal.labelBorder;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(item.x, item.y);
      ctx.lineTo(bx, by + th * 0.5);
      ctx.stroke();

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

    if (state.autoOrbit && !state.dragging) {
      state.camGoal.yaw += dt * (state.layoutMode === 'flow' ? 0.08 : 0.14);
    }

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

    const grad = ctx.createRadialGradient(
      state.width * 0.5, state.height * 0.46, 20,
      state.width * 0.5, state.height * 0.5, Math.max(state.width, state.height) * 0.72
    );
    grad.addColorStop(0, pal.bgInner);
    grad.addColorStop(1, pal.bgOuter);
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, state.width, state.height);

    const basis = buildCameraBasis();

    if (state.layoutMode === 'flow') {
      lastProjected = [];
      drawTokenTimeFlow(basis, pal, dt);
      return;
    }

    if (state.layoutMode === 'cube') {
      drawCubeWireframe(basis, pal);
    } else {
      drawStackArchitecture(basis, pal);
    }

    drawTwinBridges(basis, pal);
    drawPairArcs(basis, pal);

    // Draw subtle coordinate anchor tethers for fanned clusters so UI fanning isn't mistaken for physical spread
    if (state.layoutMode === 'stack') {
      ctx.strokeStyle = pal.tether;
      ctx.lineWidth = 0.7;
      for (const node of state.visibleNodes) {
        if (node.clusterIndex === 0) continue;
        const pN = project(node.x, node.y, node.z, basis);
        const pA = project(node.anchorX, node.anchorY, node.anchorZ, basis);
        if (pN && pA) {
          ctx.beginPath();
          ctx.moveTo(pA.x, pA.y);
          ctx.lineTo(pN.x, pN.y);
          ctx.stroke();
        }
      }
    }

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

    for (const item of projected) {
      const rec = item.node.record;
      const color = pal.cats[rec.category] || pal.cats.Other;
      const isSelected = rec.id === state.selectedId;
      const isHovered = state.hoveredNode === item.node;
      const depthFade = clamp(1.25 - item.z * 0.09, 0.42, 1);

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

      const sg = ctx.createRadialGradient(
        item.x - item.r * 0.32, item.y - item.r * 0.32, item.r * 0.1,
        item.x, item.y, item.r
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

      if (item.passed) {
        ctx.strokeStyle = pal.passedRing;
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.arc(item.x, item.y, item.r + 3.5, 0, Math.PI * 2);
        ctx.stroke();
      }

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
    for (let i = lastProjected.length - 1; i >= 0; i--) {
      const p = lastProjected[i];
      const hitR = Math.max(p.r + 5, 9);
      const dx = mx - p.x;
      const dy = my - p.y;
      if (dx * dx + dy * dy <= hitR * hitR) return { item: p, mx, my };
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
    if (state.layoutMode === 'flow') return;

    inspector.classList.remove('collapsed');
    drawerToggle.textContent = 'Hide';

    const node = state.nodes.find((n) => n.record.id === record.id);
    if (shouldFly && node) flyToNode(node, 3.2);

    const passed = isPassed(record);
    const twin = findCounterpart(record);
    const sites = record.intervention_sites || [];
    const isPair = sites.length > 1;
    const m = layerMeta(record);
    const opType = layerOperatorType(record.model, record.layer);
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
      : record.effect != null ? String(record.effect) : '—';
    const cohVal = record.score_axes?.coherence != null
      ? `${record.score_axes.coherence}/4`
      : `${Math.round(normalizedCoherence(record) * 100)}%`;

    let weightNote = '';
    if (MODEL_DEFAULTS[record.model]?.hybrid) {
      if (record.layer <= 2) weightNote = 'L0–L2: weights 100% shared between original & abliterated.';
      else if (record.layer <= 9) weightNote = 'L3–L9: attn/conv out_proj edited; MLP W2 still 100% shared.';
      else weightNote = 'L10–L15: both attn/conv out_proj and MLP W2 columns edited.';
    }

    inspectorBody.innerHTML = `
      <div class="detail-badges">
        <span class="badge">${esc(record.model)}</span>
        <span class="badge">${esc(coordTitle)}</span>
        <span class="badge">${opType === 'CONV' ? 'CONV block (k=3)' : 'SELF-ATTN block'}</span>
        ${passed ? '<span class="badge passed">✓ Stability passed</span>' : ''}
        ${isPair ? '<span class="badge pair">⌒ Co-clamped pair</span>' : ''}
      </div>
      <h2 class="detail-title">${esc(record.label || coordTitle)}</h2>
      <p class="detail-summary">${esc(record.summary || record.intervention_description || 'Measured intervention record.')}</p>

      <div class="block-diagram">
        <div>resid (${m.dModel}) → norm → <span class="block-type${opType === 'CONV' ? ' conv' : ''}">${opType === 'CONV' ? 'SHORT-CONV' : 'SELF-ATTN'}</span> → + → norm → SwiGLU (${m.mlpWidth}) → <span class="hook-pill">HOOK N${record.neuron}</span> → W2 → +</div>
        ${weightNote ? `<div style="margin-top:5px;">${esc(weightNote)}</div>` : ''}
      </div>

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
        Coordinate note: X shows permutation-invariant MLP index (not semantic similarity). Pair arcs indicate co-clamped experiments, not direct synaptic wires.<br>
        ID: ${esc(record.id)}
      </div>
    `;

    document.getElementById('flySelectedBtn')?.addEventListener('click', () => flyToNode(node, 2.75));
    if (twin) document.getElementById('jumpTwinBtn')?.addEventListener('click', () => selectRecord(twin, true));
    inspectorBody.querySelectorAll('[data-sibling-id]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const target = state.allRecords.find((r) => r.id === btn.dataset.siblingId);
        if (target) selectRecord(target, false);
      });
    });

    const pairs = await loadPairs(record);
    if (state.selectedId !== record.id || state.layoutMode === 'flow') return;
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
    if (state.layoutMode === 'flow') state.layoutMode = 'stack';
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
    if (target) selectRecord(target, true);
  }

  // --- Event wiring ---
  modelPills.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-family]');
    if (!btn) return;
    state.familyId = btn.dataset.family;
    state.camGoal.tx = 0; state.camGoal.ty = 0; state.camGoal.tz = 0; state.camGoal.dist = 5.1;
    updateLayoutAndFilter();
  });

  categoryFilter.addEventListener('change', () => { state.category = categoryFilter.value; updateLayoutAndFilter(); });
  searchInput.addEventListener('input', () => { state.search = searchInput.value.trim(); updateLayoutAndFilter(); });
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

  function switchLayoutMode(nextMode) {
    state.layoutMode = nextMode;
    if (nextMode === 'flow') {
      state.camGoal = { yaw: 0.32, pitch: 0.22, dist: 4.9, tx: 0.05, ty: -0.05, tz: 0 };
      state.autoOrbit = false;
      document.getElementById('camOrbit').classList.remove('active');
    } else {
      state.camGoal = { yaw: 0.62, pitch: 0.28, dist: 5.1, tx: 0, ty: 0, tz: 0 };
    }
    updateLayoutAndFilter();
  }

  modeStackBtn.addEventListener('click', () => switchLayoutMode('stack'));
  modeCubeBtn.addEventListener('click', () => switchLayoutMode('cube'));
  modeFlowBtn.addEventListener('click', () => switchLayoutMode('flow'));

  flowCheckpoint.addEventListener('change', () => { state.flow.checkpoint = flowCheckpoint.value; updateChromeForMode(); });
  flowModeSelect.addEventListener('change', () => { state.flow.mode = flowModeSelect.value; updateChromeForMode(); });
  flowBranchSelect.addEventListener('change', () => { state.flow.branch = Number(flowBranchSelect.value); updateChromeForMode(); });
  flowHistorySelect.addEventListener('change', () => { state.flow.history = flowHistorySelect.value; updateChromeForMode(); });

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
    if (state.layoutMode === 'flow') {
      state.camGoal = { yaw: 0.32, pitch: 0.22, dist: 4.9, tx: 0.05, ty: -0.05, tz: 0 };
      state.autoOrbit = false;
      document.getElementById('camOrbit').classList.remove('active');
    } else {
      state.camGoal = { yaw: 0.62, pitch: 0.28, dist: 5.1, tx: 0, ty: 0, tz: 0 };
      state.autoOrbit = true;
      document.getElementById('camOrbit').classList.add('active');
    }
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
      const opType = layerOperatorType(r.model, r.layer);
      const coord = sites.length > 1
        ? sites.map((s) => `L${s.layer} N${s.neuron}`).join(' + ')
        : `L${r.layer} N${r.neuron} (${opType})`;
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
    document.getElementById('camReset').click();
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

      // Lazy-load live persistence outcomes if hosted alongside evidence/
      fetch('evidence/lfm-inquiry-20261128-v1/review-only-20261129-v1/03-state-and-token-history/outcomes.json')
        .then((r) => (r.ok ? r.json() : null))
        .then((data) => {
          if (data) {
            state.persistenceData = data;
            if (state.layoutMode === 'flow') updateChromeForMode();
          }
        })
        .catch(() => {});

      state.allRecords = catalogue.records || [];
      state.nodes = state.allRecords.map((record) => ({
        record,
        x: 0, y: 0, z: 0,
        goalX: 0, goalY: 0, goalZ: 0,
        anchorX: 0, anchorY: 0, anchorZ: 0,
        clusterIndex: 0, clusterSize: 1,
        visible: false, initialized: false,
      }));

      renderModelPills();
      updateLayoutAndFilter();

      const initial = state.allRecords.find(
        (r) => r.id === 'lfm-depth-20261127-v1-01-confirm-p9-original-L2-N3420'
      );
      if (initial) selectRecord(initial, false);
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
