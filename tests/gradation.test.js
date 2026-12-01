// Node test cases for js/gradation.js (fill, blend, plant mass balance, defaults).
// Run from the repo root: node tests/gradation.test.js   (exit code 1 on failure)
"use strict";
const fs = require("fs");
const path = require("path");
const G = require(path.join(__dirname, "..", "js", "gradation.js"));

let failed = 0;
function check(cond, msg) {
  if (!cond) {
    failed += 1;
    console.error("FAIL: " + msg);
  }
}
function close(a, b, tol, msg) {
  check(Math.abs(a - b) <= tol, msg + " (got " + a + ", expected " + b + ")");
}

check(G.N === 18 && G.LAB.indexOf("No. 200") === 17, "sieve list has 18 labels ending at No. 200");

const P = new Array(G.N).fill(null);
const i4 = G.LAB.indexOf("No. 4");
const i8 = G.LAB.indexOf("No. 8");
P[i4] = 40;
P[i8] = 20;
const F = G.fill(P);
check(F[0] === 100, "sieves coarser than the first entered point fill at 100");
close(F[i4], 40, 1e-12, "entered No. 4 is preserved");
close(F[i8], 20, 1e-12, "entered No. 8 is preserved");
for (let i = 1; i < G.N; i++) {
  check(F[i] <= F[i - 1] + 1e-9, "filled passing is nonincreasing at " + G.LAB[i]);
}
const last = G.LAB.indexOf("No. 200");
const expectedTail = 20 * Math.pow(G.S[last] / G.S[i8], 0.5);
close(F[last], expectedTail, 1e-9, "finer than last entered point uses the square-root size decay");

const mass = G.toMass(F, 250);
close(G.sum(mass), 250, 1e-9, "toMass totals the requested tph");
G.toPass(mass).forEach((v, i) => close(v, F[i], 1e-9, "toPass o toMass roundtrip at " + G.LAB[i]));

const A = G.fill(G.DEF.materials[0].P);
const B = G.fill(G.DEF.materials[1].P);
const blend = G.blendP([{ P: A, pct: 50 }, { P: B, pct: 50 }]);
close(blend[i4], (A[i4] + B[i4]) / 2, 1e-9, "50/50 blend is the midpoint at No. 4");

const w = G.projSimplex([80, 80, 80]);
close(G.sum(w), 100, 1e-8, "projSimplex sums to 100");
check(w.every((x) => x >= -1e-12), "projSimplex stays non-negative");

const spec57 = G.DEF.specs["c33-57"];
const mid57 = G.fill(G.DEF.materials[0].P);
Object.keys(spec57.rows).forEach((lab) => {
  const r = spec57.rows[lab];
  const v = mid57[G.LAB.indexOf(lab)];
  check(v + 1e-9 >= r[0] && v - 1e-9 <= r[1], "Size No. 57 mid-band example stays inside " + lab);
});

const R = G.runPlant(G.DEF, G.DEF.materials);
const out = G.sum(Object.values(R.prods).map((p) => G.sum(p.m))) + G.sum(R.waste);
close(out, G.DEF.plant.tph, 0.05, "default plant conserves feed mass into products + waste");
check(R.warn.length === 0, "default plant closes without a warning");
check(R.prods.p1 && R.prods.p2, "default plant produces two stockpiles");

const opt = G.optimize(
  [G.fill(G.DEF.materials[3].P), G.fill(G.DEF.materials[1].P)],
  G.DEF.specs.faa209,
  true
);
close(G.sum(opt.w), 100, 0.05, "optimizer proportions sum to 100");
check(opt.skip.length === 0, "example pit-run + fine can be aimed at FAA P-209 (no skipped sieves)");

const src = fs.readFileSync(path.join(__dirname, "..", "js", "gradation.js"), "utf8");
const banned = [
  "KVE", "Kaw Valley", "Huber", "H25T0171", "Lab 2430", "GC Regional",
  "Taxiway", "Garden City", "cowork-logic", "kve-gradsim"
];
banned.forEach((s) => {
  check(!src.includes(s), "js/gradation.js still contains producer data: " + s);
});
G.DEF.materials.forEach((m) => {
  check(/^Example /i.test(m.name), "default material is not labeled as an example: " + m.name);
});

if (failed) {
  console.error(failed + " test(s) failed");
  process.exit(1);
}
console.log("gradation tests passed");
