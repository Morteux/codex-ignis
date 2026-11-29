// Final data delivery (T1405): writes data/final/<rulesetId>/ from the current simulator and tech tree data.
//   node tools/extract/deliver_final_data.mjs           writes the delivery
//   node tools/extract/deliver_final_data.mjs --check   exits 1 if the delivery is not up to date
// Output:
//   manifest.json        game version, every data collection of js/data-version.js (file, version, verification,
//                        sources), the SHA-256 of each delivered data file (LF line endings, so a CRLF checkout gives
//                        the same hash) and the report the review used (reports/<rulesetId>/summary.json)
//   simulator-data.json  every simulator data value in one file (tools/extract/dump_simulator_data.mjs)
// Nothing in js/ is changed.
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
const check = process.argv.includes("--check");
const dv = await import(pathToFileURL(join(root, "js", "data-version.js")).href);
const ruleset = dv.CURRENT_RULESET_ID;
const outDir = join(root, "data", "final", ruleset);

const text = (rel) => readFileSync(join(root, rel), "utf8").replace(/\r\n/g, "\n");
const sha256 = (rel) => createHash("sha256").update(text(rel)).digest("hex");

const generated = JSON.parse(text(`data/generated/${ruleset}/manifest.json`));
const collections = {};
const files = new Set();
for (const [id, c] of Object.entries(dv.DATA_COLLECTIONS)) {
  collections[id] = { file: c.file, tool: c.tool || "planet-sim", rulesetId: c.rulesetId || ruleset, verification: c.verification, sources: c.sources };
  files.add(c.file);
}
// Data modules the collections do not name (they hold data of several collections or lists used by them).
for (const extra of ["js/body-type-data.js", "js/job-swap-data.js", "js/build-time-data.js", "js/living-standard-data.js", "js/civic-rules.js", "js/data-version.js"]) {
  if (existsSync(join(root, extra))) files.add(extra);
}
const report = `reports/${ruleset}/summary.json`;
const manifest = {
  rulesetId: ruleset,
  gameVersion: generated.gameVersion,
  extractedOn: generated.date,
  extractorOutput: `data/generated/${ruleset}/`,
  review: { report, sha256: sha256(report), decisions: "DECISIONS_TO_REVIEW.md (T1402, T1403)" },
  verificationSummary: { "planet-sim": dv.verificationSummary(), "tech-tree": dv.verificationSummary("tech-tree") },
  collections,
  files: Object.fromEntries([...files].sort().map((rel) => [rel, sha256(rel)])),
  simulatorData: "simulator-data.json"
};

const dump = execFileSync(process.execPath, [join(root, "tools", "extract", "dump_simulator_data.mjs")], { cwd: root, encoding: "utf8", maxBuffer: 64 * 1024 * 1024 });
const outputs = {
  "manifest.json": JSON.stringify(manifest, null, 1) + "\n",
  "simulator-data.json": JSON.stringify(JSON.parse(dump)) + "\n"
};

if (check) {
  const stale = Object.entries(outputs).filter(([name, body]) => {
    const path = join(outDir, name);
    return !existsSync(path) || readFileSync(path, "utf8").replace(/\r\n/g, "\n") !== body;
  }).map(([name]) => name);
  console.log(stale.length ? `stale: ${stale.join(", ")} (run node tools/extract/deliver_final_data.mjs)` : "up to date");
  process.exit(stale.length ? 1 : 0);
}
mkdirSync(outDir, { recursive: true });
for (const [name, body] of Object.entries(outputs)) writeFileSync(join(outDir, name), body);
console.log(`written to data/final/${ruleset}/: ${Object.keys(manifest.files).length} data files, ${Object.keys(collections).length} collections`);
