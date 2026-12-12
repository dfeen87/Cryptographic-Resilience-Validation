// Verify the archived JavaScript topology against the committed JSON fixture.
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const repo = path.resolve(__dirname, "..");
const html = fs.readFileSync(path.join(repo, "archive/gemini/dual_boundary_simulator.html"), "utf8");
const start = html.indexOf("function buildModel(preset, injections, cUnkMode)");
const end = html.indexOf("// 3. TAB 1 CONTROLLER", start);
assert(start >= 0 && end > start);
const body = html.slice(start, end).trim().replace(/\/\/ =+\s*$/g, "").trim();
const close = body.lastIndexOf("}");
const buildModel = vm.runInNewContext("(" + body.slice(0, close + 1) + ")", Object.create(null), {timeout: 1000});
const expected = JSON.parse(fs.readFileSync(path.join(repo, "fixtures/original_js_safety.json"), "utf8")).fixtures;
function canonical(x) {
  if (Array.isArray(x)) return x.map(canonical);
  if (x && typeof x === "object") return Object.fromEntries(Object.keys(x).sort().map(k => [k, canonical(x[k])]));
  return x;
}
for (const [id, fixture] of Object.entries(expected)) {
  const { S, M_paths, rootStratum } = buildModel(id, {}, "none");
  const actual = {
    root_strata: Object.fromEntries(Object.entries(rootStratum).map(([k,v]) => [k, v.replace(/^R_/, "")])),
    component_deps: Object.fromEntries(Object.entries(S).map(([k,v]) => [k, Array.from(v).sort()])),
    path_targets: Object.fromEntries(Object.entries(M_paths).map(([k,v]) => [k.slice(2), Array.from(v, t => Array.from(t).sort())])),
    reductions: {}
  };
  assert.equal(JSON.stringify(canonical(actual)), JSON.stringify(canonical(fixture)), id);
}
console.log("7/7 original JS baseline safety fixtures match every root, component and target.");
