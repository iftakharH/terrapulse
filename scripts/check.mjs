#!/usr/bin/env node
/**
 * Zero-dependency project checks.
 *
 *   node scripts/check.mjs
 *
 * Validates the climate series, the inline module's syntax, local asset
 * references and the files required by the deployment. Runs in CI on push.
 */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const failures = [];
const read = (p) => fs.readFileSync(path.join(root, p), "utf8");
const exists = (p) => fs.existsSync(path.join(root, p));

// 1. Climate data
let rows = [];
try {
  const data = JSON.parse(read("data/climate.json"));
  rows = Array.isArray(data.series) ? data.series : [];
  if (rows.length < 10) {
    failures.push(`climate data: expected 10+ rows, found ${rows.length}`);
  }
  const keys = ["co2", "temp", "ice", "forest"];
  rows.forEach((row, i) => {
    if (!Number.isFinite(row.year)) failures.push(`row ${i}: invalid year`);
    for (const key of keys) {
      if (!Number.isFinite(row[key])) failures.push(`row ${row.year}: invalid ${key}`);
    }
    if (i > 0 && row.year <= rows[i - 1].year) {
      failures.push(`climate rows must be strictly sorted (${row.year})`);
    }
  });
} catch (err) {
  failures.push(`climate data: ${err.message}`);
}

// 2. Inline module syntax
const html = read("index.html");
const moduleMatch = html.match(/<script type="module">([\s\S]*?)<\/script>/);
if (!moduleMatch) {
  failures.push("index.html: module script not found");
} else {
  const tmp = path.join(os.tmpdir(), `terrapulse-check-${process.pid}.mjs`);
  fs.writeFileSync(tmp, moduleMatch[1]);
  try {
    execFileSync(process.execPath, ["--check", tmp], { stdio: "pipe" });
  } catch (err) {
    failures.push("index.html: module syntax error\n" + String(err.stderr || err));
  } finally {
    fs.rmSync(tmp, { force: true });
  }
}

// 3. Local references from the HTML
const refs = new Set();
for (const match of html.matchAll(/(?:href|src)="\.\/([^"#?]+)"/g)) refs.add(match[1]);
for (const ref of refs) {
  if (!exists(ref)) failures.push(`missing local reference: ${ref}`);
}
if (!exists("data/climate.json")) failures.push("missing data/climate.json");

// 4. Deployment essentials
for (const file of [
  "_headers",
  "site.webmanifest",
  "robots.txt",
  "sitemap.xml",
  "404.html",
  "assets/og.jpg",
]) {
  if (!exists(file)) failures.push(`missing deployment file: ${file}`);
}
try {
  const manifest = JSON.parse(read("site.webmanifest"));
  for (const icon of manifest.icons || []) {
    const iconPath = icon.src.replace(/^\.\//, "");
    if (!exists(iconPath)) failures.push(`manifest icon missing: ${iconPath}`);
  }
} catch (err) {
  failures.push(`site.webmanifest: ${err.message}`);
}

if (failures.length) {
  console.error(`FAIL (${failures.length})`);
  for (const failure of failures) console.error(" - " + failure);
  process.exit(1);
}

console.log(
  `OK — ${rows.length} climate rows, ${refs.size} local references, ` +
    "manifest, sitemap and deployment files present."
);
