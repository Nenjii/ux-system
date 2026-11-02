#!/usr/bin/env node
/**
 * TWP verify — render a page at the signature breakpoints, screenshot each, and
 * run an axe-core accessibility pass. Stack-agnostic: point it at any URL your
 * dev server or preview is serving.
 *
 *   npm i -D playwright @axe-core/playwright   # once
 *   npx playwright install chromium            # once
 *   node twp/verify.mjs http://localhost:3000 [path1 path2 ...]
 *
 * Exits non-zero if any serious/critical a11y violations are found, so it can
 * gate a build. Screenshots land in ./twp-verify/.
 */
import { chromium } from "playwright";
// @axe-core/playwright has shipped AxeBuilder as a named AND a default export across
// versions; resolve both so this doesn't break on install regardless of version.
import * as axePkg from "@axe-core/playwright";
const AxeBuilder = axePkg.AxeBuilder ?? axePkg.default;
import { mkdirSync } from "node:fs";

const base = process.argv[2] || "http://localhost:3000";
const paths = process.argv.slice(3).length ? process.argv.slice(3) : ["/"];
const widths = [390, 768, 1280]; // phone / tablet / desktop — the 640px rule lives between the first two
const out = "twp-verify";
mkdirSync(out, { recursive: true });

const browser = await chromium.launch();
let worst = 0;

for (const path of paths) {
  const url = new URL(path, base).href;
  for (const width of widths) {
    // axe-core/playwright requires a page from an explicit context, not browser.newPage().
    const context = await browser.newContext({ viewport: { width, height: 900 } });
    const page = await context.newPage();
    await page.goto(url, { waitUntil: "networkidle" }).catch(() => {});
    const safe = path.replace(/[^\w]+/g, "_") || "root";
    await page.screenshot({ path: `${out}/${safe}_${width}.png`, fullPage: true });

    const { violations } = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
      .analyze();

    if (violations.length) {
      console.log(`\n${url} @ ${width}px — ${violations.length} issue(s):`);
      for (const v of violations) {
        const sev = v.impact || "minor";
        worst = Math.max(worst, { minor: 1, moderate: 2, serious: 3, critical: 4 }[sev] || 1);
        const where = v.nodes[0]?.target?.join(" ") ?? "";
        console.log(`  [${sev}] ${v.id} — ${v.help} — ${where}`);
        console.log(`        fix: ${v.helpUrl}`);
      }
    } else {
      console.log(`${url} @ ${width}px — clean`);
    }
    await context.close();
  }
}

await browser.close();
console.log(`\nScreenshots in ./${out}/. Review them against the signature audit.`);
process.exit(worst >= 3 ? 1 : 0); // fail the gate on serious/critical
