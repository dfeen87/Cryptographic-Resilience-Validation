
/* ============================================================================
 * 1. CANONICAL JSON (RFC-8785-STYLE) & PURE-JS FIPS 180-4 SHA-256
 * ============================================================================ */
function canonicalizeJSON(value) {
  if (value === null) return 'null';
  const t = typeof value;
  if (t === 'boolean') return value ? 'true' : 'false';
  if (t === 'number') {
    if (!Number.isFinite(value)) return 'null';
    return Object.is(value, -0) ? '0' : String(value);
  }
  if (t === 'string') return JSON.stringify(value);
  if (Array.isArray(value)) {
    return '[' + value.map(v => canonicalizeJSON(v === undefined ? null : v)).join(',') + ']';
  }
  if (t === 'object') {
    const keys = Object.keys(value).filter(k => value[k] !== undefined).sort();
    return '{' + keys.map(k => JSON.stringify(k) + ':' + canonicalizeJSON(value[k])).join(',') + '}';
  }
  return 'null';
}

function sha256Hex(str) {
  const utf8 = new TextEncoder().encode(str);
  const K = new Uint32Array([
    0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
    0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
    0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
    0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
    0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
    0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
    0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
    0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2
  ]);
  const H = new Uint32Array([
    0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19
  ]);
  const bitLen = utf8.length * 8;
  const padLen = ((utf8.length + 9 + 63) & ~63);
  const buf = new Uint8Array(padLen);
  buf.set(utf8);
  buf[utf8.length] = 0x80;
  const view = new DataView(buf.buffer);
  view.setUint32(padLen - 8, Math.floor(bitLen / 0x100000000), false);
  view.setUint32(padLen - 4, bitLen >>> 0, false);

  const W = new Uint32Array(64);
  for (let off = 0; off < padLen; off += 64) {
    for (let i = 0; i < 16; i++) W[i] = view.getUint32(off + i * 4, false);
    for (let i = 16; i < 64; i++) {
      const s0 = ((W[i-15] >>> 7) | (W[i-15] << 25)) ^ ((W[i-15] >>> 18) | (W[i-15] << 14)) ^ (W[i-15] >>> 3);
      const s1 = ((W[i-2] >>> 17) | (W[i-2] << 15)) ^ ((W[i-2] >>> 19) | (W[i-2] << 13)) ^ (W[i-2] >>> 10);
      W[i] = (W[i-16] + s0 + W[i-7] + s1) >>> 0;
    }
    let a = H[0], b = H[1], c = H[2], d = H[3], e = H[4], f = H[5], g = H[6], h = H[7];
    for (let i = 0; i < 64; i++) {
      const S1 = ((e >>> 6) | (e << 26)) ^ ((e >>> 11) | (e << 21)) ^ ((e >>> 25) | (e << 7));
      const ch = (e & f) ^ (~e & g);
      const t1 = (h + S1 + ch + K[i] + W[i]) >>> 0;
      const S0 = ((a >>> 2) | (a << 30)) ^ ((a >>> 13) | (a << 19)) ^ ((a >>> 22) | (a << 10));
      const maj = (a & b) ^ (a & c) ^ (b & c);
      const t2 = (S0 + maj) >>> 0;
      h = g; g = f; f = e; e = (d + t1) >>> 0;
      d = c; c = b; b = a; a = (t1 + t2) >>> 0;
    }
    H[0]=(H[0]+a)>>>0; H[1]=(H[1]+b)>>>0; H[2]=(H[2]+c)>>>0; H[3]=(H[3]+d)>>>0;
    H[4]=(H[4]+e)>>>0; H[5]=(H[5]+f)>>>0; H[6]=(H[6]+g)>>>0; H[7]=(H[7]+h)>>>0;
  }
  return Array.from(H).map(x => x.toString(16).padStart(8, '0')).join('');
}

/* ============================================================================
 * 2. PURE DETERMINISTIC CRVKernel (SINGLE SOURCE OF TRUTH)
 * ============================================================================ */
const CRVKernel = (() => {
  const ROOT_INFRA = ['HSM_VENDOR', 'CLOUD_KMS', 'ADMIN_CA', 'FIRMWARE_BUILD', 'RECOVERY_OPS', 'SIGNING_GATEWAY'];
  const STRAND_B_SIGNERS = ['B1', 'B2', 'B3'];

  function defaultEdges(n) {
    const safeN = Math.max(1, Math.min(12, Number.isSafeInteger(n) ? n : 7));
    const a = i => 'A' + ((i % safeN) + 1);
    return [
      ['HSM_VENDOR', a(0)], ['HSM_VENDOR', a(1)],
      ['CLOUD_KMS', a(2)], ['CLOUD_KMS', 'B1'],
      ['FIRMWARE_BUILD', 'HSM_VENDOR'],
      ['ADMIN_CA', 'SIGNING_GATEWAY'],
      ['RECOVERY_OPS', 'B2'], ['RECOVERY_OPS', 'B3']
    ];
  }

  function isNonNegativeSafeInt(v) {
    return typeof v === 'number' && Number.isSafeInteger(v) && v >= 0;
  }

  function validateInputs(state, tx) {
    const errors = [];
    if (!isNonNegativeSafeInt(tx.txWatermark) || !isNonNegativeSafeInt(state.lastAcceptedWatermark)) {
      errors.push('INVALID_WATERMARK_DOMAIN');
    }
    if (!isNonNegativeSafeInt(state.ledgerEpoch) || !isNonNegativeSafeInt(tx.txEpoch) || !isNonNegativeSafeInt(state.lastAcceptedEpoch)) {
      errors.push('INVALID_EPOCH_DOMAIN');
    }
    if (!isNonNegativeSafeInt(state.n) || !isNonNegativeSafeInt(state.f) || !isNonNegativeSafeInt(tx.strandAApprovals)) {
      errors.push('INVALID_QUORUM_DOMAIN');
    }
    if (!isNonNegativeSafeInt(state.deltaCsv) || !isNonNegativeSafeInt(state.tauDetect) ||
        !isNonNegativeSafeInt(state.tauSign) || !isNonNegativeSafeInt(state.tauMempool)) {
      errors.push('INVALID_TIMING_DOMAIN');
    }
    if (typeof tx.amountSats !== 'number' || !Number.isSafeInteger(tx.amountSats) ||
        tx.amountSats < 1 || tx.amountSats > 2100000000000000) {
      errors.push('INVALID_AMOUNT_SATS');
    }
    return { domainsValid: errors.length === 0, domainErrors: errors };
  }

  function computeTransitiveClosure(edges, directCompromised) {
    const adj = {};
    for (const [u, v] of edges) {
      if (!adj[u]) adj[u] = [];
      adj[u].push(v);
    }
    const visited = new Set(directCompromised);
    const queue = Array.from(visited);
    while (queue.length > 0) {
      const cur = queue.shift();
      for (const nxt of (adj[cur] || [])) {
        if (!visited.has(nxt)) {
          visited.add(nxt);
          queue.push(nxt);
        }
      }
    }
    return Array.from(visited).sort();
  }

  function classifyLayer1(keyExposed, crqcActive) {
    if (!keyExposed && !crqcActive) {
      return {
        code: 'L1_UNEXPOSED_CLASSICAL_BASELINE', exposed: false, bypassPossible: false, severity: 'ok',
        label: 'Unexposed On-Chain (Hash-Committed / P2MR) — CRQC Inactive'
      };
    }
    if (!keyExposed && crqcActive) {
      return {
        code: 'L1_UNEXPOSED_UNDER_ACTIVE_CRQC', exposed: false, bypassPossible: false, severity: 'warn',
        label: 'Unexposed On-Chain — CRQC Active (Migrate Before Spend)'
      };
    }
    if (keyExposed && !crqcActive) {
      return {
        code: 'L1_EXPOSED_LATENT_QUANTUM_RISK', exposed: true, bypassPossible: false, severity: 'warn',
        label: 'EXPOSED Classical Key — Latent Quantum Risk (CRQC Inactive)'
      };
    }
    return {
      code: 'L1_CONSENSUS_BYPASS_POSSIBLE', exposed: true, bypassPossible: true, severity: 'fail',
      label: 'EXPOSED Classical Key + Active CRQC — Direct Layer-1 Consensus Bypass (Sec 3.5 / Theorem T1)'
    };
  }

  // Exact cardinality-ordered minimum-cut starting strictly at k = 0 (empty subset [])
  function computeMinimumCut(state, mode) {
    const candidates = ROOT_INFRA;
    const baseDirect = state.directCompromised || [];
    const edges = state.edges || defaultEdges(state.n);
    const timingValid = isNonNegativeSafeInt(state.deltaCsv) && isNonNegativeSafeInt(state.tauDetect) &&
                        isNonNegativeSafeInt(state.tauSign) && isNonNegativeSafeInt(state.tauMempool);
    const clawbackSafe = timingValid && (state.tauDetect + state.tauSign + state.tauMempool < state.deltaCsv);

    function isBroken(extraSubset) {
      const eff = new Set(computeTransitiveClosure(edges, [...baseDirect, ...extraSubset]));
      let cEffA = 0;
      if (isNonNegativeSafeInt(state.n)) {
        for (let i = 1; i <= state.n; i++) if (eff.has('A' + i)) cEffA++;
      }
      const gwComp = eff.has('SIGNING_GATEWAY');
      const bComp = STRAND_B_SIGNERS.filter(b => eff.has(b)).length;
      const normalBroken = !isNonNegativeSafeInt(state.n) || !isNonNegativeSafeInt(state.f) ||
                           state.n <= 0 || (3 * cEffA + 2 * state.f >= state.n) || gwComp || bComp >= 2;
      const recoveryBroken = eff.has('RECOVERY_OPS') || !clawbackSafe;
      if (mode === 'normal') return normalBroken;
      if (mode === 'recovery') return recoveryBroken;
      return normalBroken && recoveryBroken;
    }

    // k = 0 check FIRST
    if (isBroken([])) {
      return { cardinality: 0, subset: [], alreadyBroken: true };
    }
    // k = 1 .. candidates.length
    for (let k = 1; k <= candidates.length; k++) {
      const combo = [];
      let found = null;
      function bt(start) {
        if (found) return;
        if (combo.length === k) {
          if (isBroken(combo)) found = { cardinality: k, subset: [...combo], alreadyBroken: false };
          return;
        }
        for (let i = start; i < candidates.length; i++) {
          combo.push(candidates[i]);
          bt(i + 1);
          combo.pop();
        }
      }
      bt(0);
      if (found) return found;
    }
    return { cardinality: candidates.length + 1, subset: [], alreadyBroken: false };
  }

  function revokeCredential(state, credId, epoch) {
    if (!isNonNegativeSafeInt(epoch)) {
      return { ok: false, status: 'INVALID_EPOCH_DOMAIN', nextState: state };
    }
    const existing = state.revocations[credId];
    if (existing) {
      return {
        ok: true,
        status: 'ALREADY_REVOKED_PRESERVED',
        credentialId: credId,
        originalEpoch: existing.revokedAtEpoch,
        attemptedEpoch: epoch,
        nextState: JSON.parse(JSON.stringify(state))
      };
    }
    const next = JSON.parse(JSON.stringify(state));
    next.revocations[credId] = { revokedAtEpoch: epoch, immutable: true };
    return { ok: true, status: 'REVOKED', credentialId: credId, originalEpoch: epoch, nextState: next };
  }

  function reinstateCredential(state, credId) {
    return { ok: false, error: 'NON_REINSTATEMENT_INVARIANT', credentialId: credId, nextState: state };
  }

  function advanceEpoch(state, nextEpoch, quorumAuthorized) {
    if (!isNonNegativeSafeInt(nextEpoch) || !quorumAuthorized || nextEpoch !== state.ledgerEpoch + 1) {
      return { ok: false, error: 'UNAUTHORIZED_EPOCH_ADVANCE', nextState: state };
    }
    const next = JSON.parse(JSON.stringify(state));
    next.ledgerEpoch = nextEpoch;
    return { ok: true, nextState: next };
  }

  function evaluate(state, tx, mutations = {}) {
    const { domainsValid, domainErrors } = validateInputs(state, tx);
    const edges = state.edges || defaultEdges(state.n);
    const directComp = state.directCompromised || [];

    const effectiveCompromised = mutations.M2_DROP_DEPENDENCY_CLOSURE
      ? Array.from(new Set(directComp)).sort()
      : computeTransitiveClosure(edges, directComp);
    const effSet = new Set(effectiveCompromised);

    let cDirectA = 0, cEffA = 0;
    const directSet = new Set(directComp);
    if (isNonNegativeSafeInt(state.n)) {
      for (let i = 1; i <= state.n; i++) {
        if (directSet.has('A' + i)) cDirectA++;
        if (effSet.has('A' + i)) cEffA++;
      }
    }
    const gatewayEffectiveCompromised = effSet.has('SIGNING_GATEWAY');

    const qStar = (isNonNegativeSafeInt(state.n) && isNonNegativeSafeInt(state.f))
      ? Math.max(1, state.n - cEffA - state.f)
      : 1;

    // Strand A Predicates
    const quorumFeasible = mutations.M1_DROP_QUORUM_BOUND
      ? (isNonNegativeSafeInt(state.n) && state.n > 0)
      : (isNonNegativeSafeInt(state.n) && isNonNegativeSafeInt(state.f) && state.n > 0 && (3 * cEffA + 2 * state.f < state.n));
    const strandAPqAttestationValid = tx.strandAPqAttestationValid === true;
    const approvalsSufficient = isNonNegativeSafeInt(tx.strandAApprovals) && isNonNegativeSafeInt(state.n) &&
                                tx.strandAApprovals >= qStar && tx.strandAApprovals <= state.n;
    const contextBound = tx.contextBound === true;
    const epochMatches = mutations.M3_DROP_EPOCH_WATERMARK_GUARD
      ? true
      : (isNonNegativeSafeInt(tx.txEpoch) && isNonNegativeSafeInt(state.ledgerEpoch) && tx.txEpoch === state.ledgerEpoch);
    const watermarkAdvances = mutations.M3_DROP_EPOCH_WATERMARK_GUARD
      ? true
      : (domainsValid && ((tx.txEpoch > state.lastAcceptedEpoch) ||
         (tx.txEpoch === state.lastAcceptedEpoch && tx.txWatermark > state.lastAcceptedWatermark)));
    const credentialActive = mutations.M4_DROP_REVOCATION_GUARD
      ? true
      : !Object.prototype.hasOwnProperty.call(state.revocations || {}, tx.credentialId);

    const strandAAuth = quorumFeasible && strandAPqAttestationValid && approvalsSufficient &&
                        contextBound && epochMatches && watermarkAdvances && credentialActive;

    // Strand B Predicates
    const strandBSigValid = mutations.M5_DROP_GATEWAY_AND_STRAND_B ? true : (tx.strandBSigValid === true);
    const strandBPolicyPreserved = tx.strandBPolicyPreserved === true;
    const amountValid = !domainErrors.includes('INVALID_AMOUNT_SATS');
    const gatewayEnforcementIntact = mutations.M5_DROP_GATEWAY_AND_STRAND_B ? true : !gatewayEffectiveCompromised;
    const clawbackTimingSafe = mutations.M6_DROP_CLAWBACK_TIMING_BOUND
      ? true
      : (!domainErrors.includes('INVALID_TIMING_DOMAIN') &&
         (state.tauDetect + state.tauSign + state.tauMempool < state.deltaCsv));

    const strandBAuth = strandBSigValid && strandBPolicyPreserved && amountValid && gatewayEnforcementIntact;

    const txAccepted = domainsValid && strandAAuth && strandBAuth;

    // Failing Predicate Codes
    const failingPredicates = [...domainErrors];
    if (!quorumFeasible) failingPredicates.push('QUORUM_INFEASIBLE');
    if (!strandAPqAttestationValid) failingPredicates.push('STRAND_A_PQ_ATTESTATION_INVALID');
    if (!approvalsSufficient) failingPredicates.push('STRAND_A_APPROVALS_INSUFFICIENT');
    if (!contextBound) failingPredicates.push('CONTEXT_BINDING_FAILED');
    if (!epochMatches) failingPredicates.push('EPOCH_MISMATCH');
    if (!watermarkAdvances) failingPredicates.push('WATERMARK_NOT_STRICTLY_ADVANCING');
    if (!credentialActive) failingPredicates.push('CREDENTIAL_REVOKED');
    if (!strandBSigValid) failingPredicates.push('STRAND_B_SIG_INVALID');
    if (!strandBPolicyPreserved) failingPredicates.push('STRAND_B_POLICY_VIOLATION');
    if (!gatewayEnforcementIntact) failingPredicates.push('GATEWAY_COMPROMISED_ENFORCEMENT_FAILURE');
    if (!clawbackTimingSafe) failingPredicates.push('CLAWBACK_TIMING_UNSAFE');

    // Axis 1: Custody Containment
    let custodyVerdict = 'CONTAINED';
    if (!gatewayEnforcementIntact) custodyVerdict = 'CUSTODY_ENFORCEMENT_FAILURE';
    else if (!quorumFeasible && cEffA > cDirectA) custodyVerdict = 'DEPENDENCY_COLLAPSE';
    else if (!quorumFeasible) custodyVerdict = 'QUORUM_BROKEN';
    else if (!clawbackTimingSafe) custodyVerdict = 'RECOVERY_TIMING_UNSAFE';

    // Axis 3: Layer-1 Exposure
    const layer1 = classifyLayer1(!!state.keyExposed, !!state.crqcActive);

    // Minimum Cuts (k=0 inclusive)
    const minCutNormal = computeMinimumCut(state, 'normal');
    const minCutRecovery = computeMinimumCut(state, 'recovery');
    const minCutCombined = computeMinimumCut(state, 'combined');

    return {
      domainsValid,
      effectiveCompromised,
      cDirectA,
      cEffA,
      qStar,
      gatewayEffectiveCompromised,
      predicates: {
        quorumFeasible, strandAPqAttestationValid, approvalsSufficient, contextBound,
        epochMatches, watermarkAdvances, credentialActive, strandAAuth,
        strandBSigValid, strandBPolicyPreserved, amountValid, gatewayEnforcementIntact,
        clawbackTimingSafe, strandBAuth
      },
      failingPredicates,
      verdicts: {
        custody: custodyVerdict,
        txAccepted,
        layer1
      },
      minCuts: {
        normal: minCutNormal,
        recovery: minCutRecovery,
        combined: minCutCombined
      }
    };
  }

  function validateMonteCarloConfig(cfg) {
    const errors = [];
    if (!isNonNegativeSafeInt(cfg.seed) || cfg.seed > 4294967295) errors.push('INVALID_MC_SEED');
    if (!isNonNegativeSafeInt(cfg.trials) || cfg.trials < 10 || cfg.trials > 50000) errors.push('INVALID_MC_TRIALS');
    if (!isNonNegativeSafeInt(cfg.deltaCsv)) errors.push('INVALID_MC_DELTA_CSV');
    for (const pk of ['pCongestion', 'pPinning', 'pGatewayDegraded']) {
      const v = cfg[pk];
      if (typeof v !== 'number' || !Number.isFinite(v) || v < 0 || v > 1) errors.push('INVALID_MC_PROB_' + pk.toUpperCase());
    }
    for (const dk of ['detectBase', 'signBase', 'mempoolBase', 'congestionSpike', 'pinningDelay', 'gatewayDelay']) {
      const v = cfg[dk];
      if (typeof v !== 'number' || !Number.isFinite(v) || v < 0) errors.push('INVALID_MC_DELAY_' + dk.toUpperCase());
    }
    return { valid: errors.length === 0, errors };
  }

  function mulberry32(seed) {
    let a = seed >>> 0;
    return function() {
      a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function runMonteCarlo(cfg) {
    const v = validateMonteCarloConfig(cfg);
    if (!v.valid) return { valid: false, errors: v.errors };
    const rng = mulberry32(cfg.seed);
    const delays = [];
    let failures = 0;
    for (let i = 0; i < cfg.trials; i++) {
      const u1 = rng(), u2 = rng(), u3 = rng(), u4 = rng();
      let total = cfg.detectBase + cfg.signBase + cfg.mempoolBase + (u1 * 10);
      if (u2 < cfg.pCongestion) total += cfg.congestionSpike;
      if (u3 < cfg.pPinning) total += cfg.pinningDelay;
      if (u4 < cfg.pGatewayDegraded) total += cfg.gatewayDelay;
      delays.push(total);
      if (total >= cfg.deltaCsv) failures++;
    }
    const sorted = [...delays].sort((a, b) => a - b);
    const pFail = failures / cfg.trials;
    const z = 1.95996;
    const denom = 1 + (z * z) / cfg.trials;
    const center = (pFail + (z * z) / (2 * cfg.trials)) / denom;
    const half = (z * Math.sqrt((pFail * (1 - pFail) + (z * z) / (4 * cfg.trials)) / cfg.trials)) / denom;
    return {
      valid: true,
      config: cfg,
      failures,
      trials: cfg.trials,
      failureRate: Number(pFail.toFixed(6)),
      wilson95: [Number(Math.max(0, center - half).toFixed(6)), Number(Math.min(1, center + half).toFixed(6))],
      p50: Number(sorted[Math.floor(cfg.trials * 0.50)].toFixed(3)),
      p95: Number(sorted[Math.floor(cfg.trials * 0.95)].toFixed(3)),
      p99: Number(sorted[Math.floor(cfg.trials * 0.99)].toFixed(3)),
      delays
    };
  }

  return {
    ROOT_INFRA, STRAND_B_SIGNERS, defaultEdges, isNonNegativeSafeInt,
    validateInputs, computeTransitiveClosure, classifyLayer1, computeMinimumCut,
    revokeCredential, reinstateCredential, advanceEpoch, evaluate,
    validateMonteCarloConfig, mulberry32, runMonteCarlo
  };
})();

/* ============================================================================
 * 3. REAL-KERNEL EXECUTABLE MUTATION SEARCH ENGINE (M1–M6)
 * ============================================================================ */
const MUTATION_SPECS = [
  { id: 'M1_DROP_QUORUM_BOUND', title: 'M1: Drop Byzantine Quorum Bound (3c_eff + 2f < n)', target: 'txAccepted' },
  { id: 'M2_DROP_DEPENDENCY_CLOSURE', title: 'M2: Drop BFS Transitive Dependency Closure', target: 'txAccepted' },
  { id: 'M3_DROP_EPOCH_WATERMARK_GUARD', title: 'M3: Drop Epoch-Match & Watermark Strict-Advance', target: 'txAccepted' },
  { id: 'M4_DROP_REVOCATION_GUARD', title: 'M4: Drop Credential Revocation Check', target: 'txAccepted' },
  { id: 'M5_DROP_GATEWAY_AND_STRAND_B', title: 'M5: Drop Signing Gateway & Strand B Signature Check', target: 'txAccepted' },
  { id: 'M6_DROP_CLAWBACK_TIMING_BOUND', title: 'M6: Drop Clawback Timing Bound (tau_total < deltaCsv)', target: 'clawbackTimingSafe' }
];

function baseNominalPair() {
  const s = {
    n: 7, f: 1, pqAlgo: 'FIPS-204-ML-DSA',
    ledgerEpoch: 4, lastAcceptedEpoch: 4, lastAcceptedWatermark: 7,
    deltaCsv: 144, tauDetect: 8, tauSign: 14, tauMempool: 18,
    keyExposed: false, crqcActive: false,
    directCompromised: [],
    edges: CRVKernel.defaultEdges(7),
    revocations: { 'CRED-PQ-001': { revokedAtEpoch: 1, immutable: true } }
  };
  const tx = {
    txEpoch: 4, txWatermark: 8, credentialId: 'CRED-PQ-004',
    strandAPqAttestationValid: true, strandAApprovals: 6, contextBound: true,
    strandBSigValid: true, strandBPolicyPreserved: true, amountSats: 12500000
  };
  return { s, tx };
}

function searchMutationWitness(mutSpec) {
  const mutId = mutSpec.id;
  let evaluationsCount = 0;
  const candidates = [];

  // Systematically generate bounded candidate (state, tx) instances
  if (mutId === 'M1_DROP_QUORUM_BOUND') {
    for (let f = 1; f <= 4; f++) {
      const { s, tx } = baseNominalPair();
      s.f = f; s.directCompromised = ['A1', 'A2']; tx.strandAApprovals = 7;
      candidates.push({ s, tx });
    }
  } else if (mutId === 'M2_DROP_DEPENDENCY_CLOSURE') {
    for (const root of CRVKernel.ROOT_INFRA) {
      const { s, tx } = baseNominalPair();
      s.f = 1; s.directCompromised = [root]; tx.strandAApprovals = 6;
      candidates.push({ s, tx });
    }
    const { s, tx } = baseNominalPair();
    s.f = 1; s.directCompromised = ['FIRMWARE_BUILD', 'CLOUD_KMS']; tx.strandAApprovals = 6;
    candidates.push({ s, tx });
  } else if (mutId === 'M3_DROP_EPOCH_WATERMARK_GUARD') {
    for (const wm of [7, 6]) {
      const { s, tx } = baseNominalPair();
      tx.txWatermark = wm;
      candidates.push({ s, tx });
    }
  } else if (mutId === 'M4_DROP_REVOCATION_GUARD') {
    for (const cid of ['CRED-PQ-004', 'CRED-PQ-001']) {
      const { s, tx } = baseNominalPair();
      tx.credentialId = cid;
      candidates.push({ s, tx });
    }
  } else if (mutId === 'M5_DROP_GATEWAY_AND_STRAND_B') {
    const p1 = baseNominalPair(); p1.s.directCompromised = ['SIGNING_GATEWAY']; candidates.push(p1);
    const p2 = baseNominalPair(); p2.tx.strandBSigValid = false; candidates.push(p2);
  } else if (mutId === 'M6_DROP_CLAWBACK_TIMING_BOUND') {
    for (const mem of [20, 80, 130]) {
      const { s, tx } = baseNominalPair();
      s.tauMempool = mem;
      candidates.push({ s, tx });
    }
  }

  for (const { s, tx } of candidates) {
    const baseline = CRVKernel.evaluate(s, tx, {});
    const mutated = CRVKernel.evaluate(s, tx, { [mutId]: true });
    evaluationsCount += 2;
    const isWitness = (mutSpec.target === 'clawbackTimingSafe')
      ? (!baseline.predicates.clawbackTimingSafe && mutated.predicates.clawbackTimingSafe)
      : (!baseline.verdicts.txAccepted && mutated.verdicts.txAccepted);
    if (isWitness) {
      return {
        mutationId: mutId,
        killed: true,
        evaluationsCount,
        witnessState: s,
        witnessTx: tx,
        baselineResult: {
          txAccepted: baseline.verdicts.txAccepted,
          custody: baseline.verdicts.custody,
          clawbackTimingSafe: baseline.predicates.clawbackTimingSafe,
          failingPredicates: baseline.failingPredicates
        },
        mutatedResult: {
          txAccepted: mutated.verdicts.txAccepted,
          custody: mutated.verdicts.custody,
          clawbackTimingSafe: mutated.predicates.clawbackTimingSafe,
          failingPredicates: mutated.failingPredicates
        }
      };
    }
  }
  return { mutationId: mutId, killed: false, evaluationsCount, witnessState: null, witnessTx: null };
}

/* ============================================================================
 * 4. 14-VECTOR DIFFERENTIAL TEST SUITE (COVERING ALL 10 P0+P1 DEFECTS)
 * ============================================================================ */
function buildDifferentialVectors() {
  const mk = (id, defect, mutateFn, expectFn) => {
    const { s, tx } = baseNominalPair();
    mutateFn(s, tx);
    const res = CRVKernel.evaluate(s, tx, {});
    return {
      id, defect, state: s, tx,
      expected: {
        custody: res.verdicts.custody,
        txAccepted: res.verdicts.txAccepted,
        layer1Code: res.verdicts.layer1.code,
        cEffA: res.cEffA,
        gatewayCompromised: res.gatewayEffectiveCompromised,
        minCutNormal: res.minCuts.normal.cardinality,
        minCutRecovery: res.minCuts.recovery.cardinality,
        minCutCombined: res.minCuts.combined.cardinality,
        failingPredicates: res.failingPredicates
      },
      passed: expectFn(res)
    };
  };

  return [
    mk('V01', 'Nominal Conjunctive Pass', () => {}, r => r.verdicts.txAccepted && r.verdicts.custody === 'CONTAINED'),
    mk('V02', 'P0: Missing Strand A PQ Attestation (Quorum Feasible)', (s, tx) => { tx.strandAPqAttestationValid = false; }, r => r.predicates.quorumFeasible && !r.verdicts.txAccepted),
    mk('V03', 'P0: Missing Strand B Signature (Quorum Feasible)', (s, tx) => { tx.strandBSigValid = false; }, r => r.predicates.quorumFeasible && !r.verdicts.txAccepted),
    mk('V04', 'P0: Zero-Cardinality Cut k=0 (2f >= n)', (s) => { s.f = 4; }, r => r.minCuts.normal.cardinality === 0 && r.minCuts.normal.alreadyBroken),
    mk('V05', 'P0: Direct Compromised Signing Gateway', (s) => { s.directCompromised = ['SIGNING_GATEWAY']; }, r => !r.verdicts.txAccepted && r.verdicts.custody === 'CUSTODY_ENFORCEMENT_FAILURE'),
    mk('V06', 'P0: Transitive Compromised Gateway (via ADMIN_CA)', (s) => { s.directCompromised = ['ADMIN_CA']; }, r => r.gatewayEffectiveCompromised && !r.verdicts.txAccepted),
    mk('V07', 'P0: Invalid Negative Watermark (-1)', (s, tx) => { tx.txWatermark = -1; }, r => !r.domainsValid && !r.verdicts.txAccepted && r.failingPredicates.includes('INVALID_WATERMARK_DOMAIN')),
    mk('V08', 'P0: Invalid Float Watermark (8.5)', (s, tx) => { tx.txWatermark = 8.5; }, r => !r.domainsValid && !r.verdicts.txAccepted),
    mk('V09', 'P0: Invalid Unsafe Integer Watermark (2^53)', (s, tx) => { tx.txWatermark = 9007199254740992; }, r => !r.domainsValid && !r.verdicts.txAccepted),
    mk('V10', 'P0: Invalid Amount Sats (0)', (s, tx) => { tx.amountSats = 0; }, r => !r.domainsValid && r.failingPredicates.includes('INVALID_AMOUNT_SATS')),
    mk('V11', 'P0: Revoked Credential Rejected', (s, tx) => { tx.credentialId = 'CRED-PQ-001'; }, r => !r.verdicts.txAccepted && r.failingPredicates.includes('CREDENTIAL_REVOKED')),
    mk('V12', 'P0: Exposed Classical Key + CRQC Inactive (Latent Risk)', (s) => { s.keyExposed = true; s.crqcActive = false; }, r => r.verdicts.layer1.code === 'L1_EXPOSED_LATENT_QUANTUM_RISK' && r.verdicts.layer1.exposed === true),
    mk('V13', 'P0: Exposed Classical Key + CRQC Active (Sec 3.5 / Thm T1)', (s) => { s.keyExposed = true; s.crqcActive = true; }, r => r.verdicts.layer1.code === 'L1_CONSENSUS_BYPASS_POSSIBLE' && r.verdicts.layer1.bypassPossible === true),
    mk('V14', 'P0: Transitive Dependency Collapse (FIRMWARE_BUILD + CLOUD_KMS)', (s) => { s.directCompromised = ['FIRMWARE_BUILD', 'CLOUD_KMS']; }, r => r.cEffA === 3 && r.verdicts.custody === 'DEPENDENCY_COLLAPSE')
  ];
}

/* ============================================================================
 * 5. EMBEDDED ZERO-DEPENDENCY PYTHON 3 INDEPENDENT VERIFIER
 * ============================================================================ */
function getPythonVerifierSource() {
  return `#!/usr/bin/env python3
"""
CRV Phase 17C — Independent Zero-Dependency Python 3 Verifier (v2.0)
Independently re-implements CRVKernel, re-validates all 6 real-kernel mutation witnesses
(NEVER trusting exported 'killed' flags), re-executes all 14 differential vectors,
validates Monte Carlo config & mulberry32 parity, and checks canonical SHA-256 receipts.

Usage: python3 crv_diff_verify.py crv_phase17c_evidence.json
"""
import hashlib, json, math, sys
from itertools import combinations

ROOT_INFRA = ["HSM_VENDOR", "CLOUD_KMS", "ADMIN_CA", "FIRMWARE_BUILD", "RECOVERY_OPS", "SIGNING_GATEWAY"]
STRAND_B_SIGNERS = ["B1", "B2", "B3"]
MAX_SAFE_INT = 9007199254740991

def canonical_json(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def is_nonneg_safe_int(v):
    return isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= MAX_SAFE_INT

def validate_inputs(state, tx):
    errors = []
    if not is_nonneg_safe_int(tx.get("txWatermark")) or not is_nonneg_safe_int(state.get("lastAcceptedWatermark")):
        errors.append("INVALID_WATERMARK_DOMAIN")
    if not is_nonneg_safe_int(state.get("ledgerEpoch")) or not is_nonneg_safe_int(tx.get("txEpoch")) or not is_nonneg_safe_int(state.get("lastAcceptedEpoch")):
        errors.append("INVALID_EPOCH_DOMAIN")
    if not is_nonneg_safe_int(state.get("n")) or not is_nonneg_safe_int(state.get("f")) or not is_nonneg_safe_int(tx.get("strandAApprovals")):
        errors.append("INVALID_QUORUM_DOMAIN")
    if not all(is_nonneg_safe_int(state.get(k)) for k in ("deltaCsv", "tauDetect", "tauSign", "tauMempool")):
        errors.append("INVALID_TIMING_DOMAIN")
    amt = tx.get("amountSats")
    if not isinstance(amt, int) or isinstance(amt, bool) or amt < 1 or amt > 2100000000000000:
        errors.append("INVALID_AMOUNT_SATS")
    return len(errors) == 0, errors

def bfs_closure(edges, direct):
    adj = {}
    for u, v in edges:
        adj.setdefault(u, []).append(v)
    visited = set(direct)
    q = list(visited)
    while q:
        cur = q.pop(0)
        for nxt in adj.get(cur, []):
            if nxt not in visited:
                visited.add(nxt)
                q.append(nxt)
    return sorted(visited)

def classify_l1(key_exposed, crqc_active):
    if not key_exposed and not crqc_active:
        return "L1_UNEXPOSED_CLASSICAL_BASELINE"
    if not key_exposed and crqc_active:
        return "L1_UNEXPOSED_UNDER_ACTIVE_CRQC"
    if key_exposed and not crqc_active:
        return "L1_EXPOSED_LATENT_QUANTUM_RISK"
    return "L1_CONSENSUS_BYPASS_POSSIBLE"

def compute_min_cut(state, mode):
    edges = state["edges"]
    base = state.get("directCompromised", [])
    timing_ok = all(is_nonneg_safe_int(state.get(k)) for k in ("deltaCsv", "tauDetect", "tauSign", "tauMempool"))
    claw_safe = timing_ok and (state["tauDetect"] + state["tauSign"] + state["tauMempool"] < state["deltaCsv"])

    def is_broken(extra):
        eff = set(bfs_closure(edges, list(base) + list(extra)))
        c_eff = sum(1 for i in range(1, state["n"] + 1) if f"A{i}" in eff) if is_nonneg_safe_int(state.get("n")) else 0
        gw_comp = "SIGNING_GATEWAY" in eff
        b_comp = sum(1 for b in STRAND_B_SIGNERS if b in eff)
        norm_broken = (not is_nonneg_safe_int(state.get("n")) or not is_nonneg_safe_int(state.get("f")) or
                       state["n"] <= 0 or (3 * c_eff + 2 * state["f"] >= state["n"]) or gw_comp or b_comp >= 2)
        rec_broken = ("RECOVERY_OPS" in eff) or (not claw_safe)
        if mode == "normal": return norm_broken
        if mode == "recovery": return rec_broken
        return norm_broken and rec_broken

    for k in range(0, len(ROOT_INFRA) + 1):
        for comb in combinations(ROOT_INFRA, k):
            if is_broken(comb):
                return k
    return len(ROOT_INFRA) + 1

def py_evaluate(state, tx, mutations=None):
    mutations = mutations or {}
    domains_valid, domain_errors = validate_inputs(state, tx)
    edges = state["edges"]
    direct = state.get("directCompromised", [])
    eff = sorted(set(direct)) if mutations.get("M2_DROP_DEPENDENCY_CLOSURE") else bfs_closure(edges, direct)
    eff_set = set(eff)
    direct_set = set(direct)
    c_direct_a = sum(1 for i in range(1, state["n"] + 1) if f"A{i}" in direct_set) if is_nonneg_safe_int(state.get("n")) else 0
    c_eff_a = sum(1 for i in range(1, state["n"] + 1) if f"A{i}" in eff_set) if is_nonneg_safe_int(state.get("n")) else 0
    gw_comp = "SIGNING_GATEWAY" in eff_set
    q_star = max(1, state["n"] - c_eff_a - state["f"]) if (is_nonneg_safe_int(state.get("n")) and is_nonneg_safe_int(state.get("f"))) else 1

    quorum_feasible = (is_nonneg_safe_int(state.get("n")) and state["n"] > 0) if mutations.get("M1_DROP_QUORUM_BOUND") else (
        is_nonneg_safe_int(state.get("n")) and is_nonneg_safe_int(state.get("f")) and state["n"] > 0 and (3 * c_eff_a + 2 * state["f"] < state["n"])
    )
    pq_valid = tx.get("strandAPqAttestationValid") is True
    approvals_ok = is_nonneg_safe_int(tx.get("strandAApprovals")) and is_nonneg_safe_int(state.get("n")) and q_star <= tx["strandAApprovals"] <= state["n"]
    ctx_bound = tx.get("contextBound") is True
    ep_match = True if mutations.get("M3_DROP_EPOCH_WATERMARK_GUARD") else (is_nonneg_safe_int(tx.get("txEpoch")) and is_nonneg_safe_int(state.get("ledgerEpoch")) and tx["txEpoch"] == state["ledgerEpoch"])
    wm_adv = True if mutations.get("M3_DROP_EPOCH_WATERMARK_GUARD") else (domains_valid and (tx["txEpoch"] > state["lastAcceptedEpoch"] or (tx["txEpoch"] == state["lastAcceptedEpoch"] and tx["txWatermark"] > state["lastAcceptedWatermark"])))
    cred_active = True if mutations.get("M4_DROP_REVOCATION_GUARD") else (tx.get("credentialId") not in state.get("revocations", {}))
    strand_a_auth = quorum_feasible and pq_valid and approvals_ok and ctx_bound and ep_match and wm_adv and cred_active

    sb_sig = True if mutations.get("M5_DROP_GATEWAY_AND_STRAND_B") else (tx.get("strandBSigValid") is True)
    sb_pol = tx.get("strandBPolicyPreserved") is True
    amt_ok = "INVALID_AMOUNT_SATS" not in domain_errors
    gw_ok = True if mutations.get("M5_DROP_GATEWAY_AND_STRAND_B") else (not gw_comp)
    claw_ok = True if mutations.get("M6_DROP_CLAWBACK_TIMING_BOUND") else ("INVALID_TIMING_DOMAIN" not in domain_errors and (state["tauDetect"] + state["tauSign"] + state["tauMempool"] < state["deltaCsv"]))
    strand_b_auth = sb_sig and sb_pol and amt_ok and gw_ok
    tx_accepted = domains_valid and strand_a_auth and strand_b_auth

    custody = "CONTAINED"
    if not gw_ok: custody = "CUSTODY_ENFORCEMENT_FAILURE"
    elif not quorum_feasible and c_eff_a > c_direct_a: custody = "DEPENDENCY_COLLAPSE"
    elif not quorum_feasible: custody = "QUORUM_BROKEN"
    elif not claw_ok: custody = "RECOVERY_TIMING_UNSAFE"

    return {
        "custody": custody, "txAccepted": tx_accepted, "clawbackTimingSafe": claw_ok,
        "layer1Code": classify_l1(bool(state.get("keyExposed")), bool(state.get("crqcActive"))),
        "cEffA": c_eff_a, "gatewayCompromised": gw_comp,
        "minCutNormal": compute_min_cut(state, "normal"),
        "minCutRecovery": compute_min_cut(state, "recovery"),
        "minCutCombined": compute_min_cut(state, "combined")
    }

def mulberry32_next(a):
    a = (a + 0x6D2B79F5) & 0xFFFFFFFF
    t = ((a ^ (a >> 15)) * (1 | a)) & 0xFFFFFFFF
    t = (t + (((t ^ (t >> 7)) * (61 | t)) & 0xFFFFFFFF)) ^ t
    t &= 0xFFFFFFFF
    return a, ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0

def verify_monte_carlo(mc):
    cfg = mc["config"]
    assert is_nonneg_safe_int(cfg["seed"]) and cfg["seed"] <= 4294967295
    assert is_nonneg_safe_int(cfg["trials"]) and 10 <= cfg["trials"] <= 50000
    assert is_nonneg_safe_int(cfg["deltaCsv"])
    a = cfg["seed"] & 0xFFFFFFFF
    failures = 0
    for _ in range(cfg["trials"]):
        a, u1 = mulberry32_next(a); a, u2 = mulberry32_next(a)
        a, u3 = mulberry32_next(a); a, u4 = mulberry32_next(a)
        tot = cfg["detectBase"] + cfg["signBase"] + cfg["mempoolBase"] + u1 * 10.0
        if u2 < cfg["pCongestion"]: tot += cfg["congestionSpike"]
        if u3 < cfg["pPinning"]: tot += cfg["pinningDelay"]
        if u4 < cfg["pGatewayDegraded"]: tot += cfg["gatewayDelay"]
        if tot >= cfg["deltaCsv"]: failures += 1
    assert failures == mc["failures"], f"MC failures mismatch: py={failures} js={mc['failures']}"

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 crv_diff_verify.py crv_phase17c_evidence.json")
        sys.exit(2)
    with open(sys.argv[1], "r", encoding="utf-8") as fh:
        bundle = json.load(fh)

    assert sha256_hex("abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    exp_sha = bundle["receipt"]["canonicalExportSha256"]
    actual_sha = sha256_hex(canonical_json(bundle["record"]))
    assert actual_sha == exp_sha, f"Receipt SHA-256 mismatch: {actual_sha} != {exp_sha}"
    print(f"[OK] Canonical SHA-256 receipt verified: {actual_sha}")

    rec = bundle["record"]
    # 1. Independently verify all 6 mutation witnesses (NEVER trust killed flags)
    for m in rec["mutationAudit"]:
        mid = m["mutationId"]
        base_py = py_evaluate(m["witnessState"], m["witnessTx"], {})
        mut_py = py_evaluate(m["witnessState"], m["witnessTx"], {mid: True})
        if mid == "M6_DROP_CLAWBACK_TIMING_BOUND":
            assert not base_py["clawbackTimingSafe"] and mut_py["clawbackTimingSafe"], f"{mid} witness invalid!"
        else:
            assert not base_py["txAccepted"] and mut_py["txAccepted"], f"{mid} witness invalid!"
        print(f"[OK] Independently verified counterexample witness for {mid}")

    # 2. Independently verify all 14 differential vectors
    for v in rec["differentialVectors"]:
        py_res = py_evaluate(v["state"], v["tx"], {})
        exp = v["expected"]
        for k in ("custody", "txAccepted", "layer1Code", "cEffA", "gatewayCompromised", "minCutNormal", "minCutRecovery", "minCutCombined"):
            assert py_res[k] == exp[k], f"{v['id']} mismatch on {k}: py={py_res[k]} js={exp[k]}"
        print(f"[OK] {v['id']}: parity exact ({py_res['custody']} / tx={py_res['txAccepted']} / {py_res['layer1Code']})")

    # 3. Independently verify Monte Carlo config + mulberry32
    verify_monte_carlo(rec["monteCarlo"])
    print(f"[OK] Monte Carlo mulberry32 exact parity verified (failures={rec['monteCarlo']['failures']}/{rec['monteCarlo']['trials']})")
    print("ALL INDEPENDENT PYTHON VERIFICATION CHECKS PASSED (EXIT 0).")

if __name__ == "__main__":
    main()
`;
}

/* ============================================================================
 * 6. APPLICATION STATE & UI CONTROLLER
 * ============================================================================ */

const fs=require('fs');
const cfg={seed:17071,trials:50000,deltaCsv:144,pCongestion:.20,pPinning:.10,pGatewayDegraded:.05,detectBase:8,signBase:14,mempoolBase:12,congestionSpike:36,pinningDelay:60,gatewayDelay:48};
const vectors=buildDifferentialVectors(), mutations=MUTATION_SPECS.map(searchMutationWitness);
const summarize=({delays,...r})=>r;
const mc=[72,96,120,144,168,192].map(deltaCsv=>summarize(CRVKernel.runMonteCarlo({...cfg,deltaCsv})));
mc.push(summarize(CRVKernel.runMonteCarlo({...cfg,pCongestion:.6,pPinning:.4,pGatewayDegraded:.2})));
const {s,tx}=baseNominalPair();
const checks={};
function check(name,fn){const {s,tx}=baseNominalPair();fn(s,tx);checks[name]=CRVKernel.evaluate(s,tx);}
check('recovery_compromised',s=>s.directCompromised=['RECOVERY_OPS']);
check('B2_B3_compromised',s=>s.directCompromised=['B2','B3']);
check('unknown_credential',(s,t)=>t.credentialId='UNKNOWN');
check('missing_credential',(s,t)=>delete t.credentialId);
check('blank_credential',(s,t)=>t.credentialId='');
check('timing_deadline',s=>s.deltaCsv=40);
check('invalid_amount',(s,t)=>t.amountSats=-5);
check('topology_n13',s=>{s.n=13;s.edges=CRVKernel.defaultEdges(13)});
check('invalid_last_epoch',s=>s.lastAcceptedEpoch=5);
const rev=CRVKernel.revokeCredential(s,'CRED-PQ-001',4);
const advance=CRVKernel.advanceEpoch({...s,directCompromised:['SIGNING_GATEWAY'],f:4},5,true);
const badMC=[{seed:-1},{trials:9},{pPinning:1.1},{deltaCsv:-1},{detectBase:-1},{detectBase:1e308,signBase:1e308}].map(p=>{let r=CRVKernel.runMonteCarlo({...cfg,trials:10,...p});return {patch:p,result:summarize(r)}});
const hashes=['','abc','a'.repeat(55),'a'.repeat(56),'a'.repeat(64),'a'.repeat(1000),'量子🔒'].map(x=>[x,sha256Hex(x)]);
const py=getPythonVerifierSource();
const kernelSource=Object.values(CRVKernel).map(v=>typeof v==='function'?v.toString():canonicalizeJSON(v)).join('\n');
const record={schema:'crv-phase17c-evidence-v2.0',doi:'10.5281/zenodo.25250528',activeScenario:{state:s,tx,evaluation:CRVKernel.evaluate(s,tx)},mutationAudit:mutations,differentialVectors:vectors,monteCarlo:summarize(CRVKernel.runMonteCarlo({...cfg,trials:2000})),sourceHashes:{crvKernelSourceSha256:sha256Hex(kernelSource),pythonVerifierSourceSha256:sha256Hex(py)}};
const bundle={record,receipt:{canonicalExportSha256:sha256Hex(canonicalizeJSON(record)),nistAbcSelfTest:sha256Hex('abc')}};
fs.writeFileSync('/mnt/data/crv_v2_bundled_verifier.py',py);
fs.writeFileSync('/mnt/data/crv_v2_evidence.json',JSON.stringify(bundle,null,2));
fs.writeFileSync('/mnt/data/crv_v2_kernel_source.txt',kernelSource);
console.log(JSON.stringify({vectors,mutations,mc,checks,rev,advance,badMC,hashes}));
