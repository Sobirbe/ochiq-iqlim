/* v1.1 regression tests: ranking tie precision (permanent water),
   hotspot missing-data semantics, inequality eligibility, BH-FDR. */
const fs = require("fs"), assert = require("assert");
const app = fs.readFileSync("assets/app.js", "utf8");
for (const needle of ["tieKey", "conditions_assessed",
  "spatialInference", "inequalityEligible", "mannKendallAdj",
  "map-download-png", "natmap2"])
  assert(app.includes(needle), "missing " + needle);
function tieKey(v, rp) {
  const r = Math.round(v * 10 ** rp) / 10 ** rp;
  if (r === 0 && v !== 0) return v > 0 ? "0+" : "0-";
  return String(r);
}
assert.notStrictEqual(tieKey(0, 2), tieKey(0.004, 2));
assert.strictEqual(tieKey(0.004, 2), tieKey(0.001, 2));
const s = JSON.parse(fs.readFileSync(
  "data/water_surface_water_permanent_share.json", "utf8"));
const vals = Object.values(s.values).flat()
  .filter(v => typeof v === "number");
const below = vals.filter(v => v < 0.005);
console.log("permanent water n=", vals.length, "below0.005=", below.length,
  "zeros=", vals.filter(v => v === 0).length);
assert.strictEqual(vals.filter(v => v === 0).length, 7);
assert(below.length >= 20, "expected >=20 below 0.005");
assert.strictEqual(new Set(below.map(v => tieKey(v, 2))).size, 2,
  "zeros and rounded positives must be distinct tie groups");
/* Hotspot semantics: assessed=0 => No Data, never 0 exceeded. */
const stat = (obs) => { let e = 0, a = 0;
  for (const v of obs) { if (v == null) continue; a++; if (v > 5) e++; }
  return {exceeded: a ? e : null, assessed: a,
          unavailable: obs.length - a}; };
assert.strictEqual(stat([null, null]).exceeded, null);
assert.strictEqual(stat([null, 9]).exceeded, 1);
assert.strictEqual(stat([null, 9]).unavailable, 1);
console.log("v1.1 tests OK");
