#!/usr/bin/env node
/**
 * TWP perf — measure the signature performance budget on a live page and gate on it.
 *
 * Reuses the SAME Playwright you already install for verify.mjs — no extra dependency,
 * nothing new to break. It measures the lab-observable Core Web Vitals and the page
 * weight, then exits non-zero if a hard budget is blown so you can wire it into CI.
 *
 *   npm i -D playwright            # already needed by verify.mjs
 *   npx playwright install chromium
 *   node twp/perf.mjs http://localhost:3000 [path1 path2 ...]
 *
 * Env:
 *   TWP_THROTTLE=0   turn off the mid-tier mobile throttle (default on: 4x CPU, ~Fast-3G)
 *   TWP_DESKTOP=1    measure desktop (1280px, no throttle) instead of mobile
 *
 * NOTE on INP: INP is a *field* metric — it needs real user interactions and cannot be
 * measured honestly in a one-shot lab run. The locked budget (INP < 200ms) is validated
 * in production via RUM (see app-observability). Here, in the lab, we gate on **TBT**
 * (Total Blocking Time), Google's recommended lab proxy for INP, plus LCP and CLS which
 * ARE lab-measurable. So: LCP + CLS + TBT block here; INP is watched live in prod.
 */
import { chromium } from "playwright";

// ---- The budget (matches the ux-foundations locked decision) --------------------------
const BUDGET = {
  lcp: 2500,   // ms  — Largest Contentful Paint (good < 2.5s)
  cls: 0.1,    //     — Cumulative Layout Shift (good < 0.1)
  tbt: 200,    // ms  — Total Blocking Time, the lab proxy for INP < 200ms
  jsKB: 170,   // KB  — initial JS transfer (encoded); WARN only, never blocks
};

const base = process.argv[2] || "http://localhost:3000";
const paths = process.argv.slice(3).length ? process.argv.slice(3) : ["/"];
const desktop = process.env.TWP_DESKTOP === "1";
const throttle = process.env.TWP_THROTTLE !== "0" && !desktop;
const viewport = desktop ? { width: 1280, height: 900 } : { width: 390, height: 844 };

const browser = await chromium.launch();
let failed = 0;

// Collectors installed before navigation so the observers catch everything from the start.
const initScript = () => {
  window.__twp = { lcp: 0, cls: 0, longtasks: 0 };
  try {
    new PerformanceObserver((l) => {
      for (const e of l.getEntries()) window.__twp.lcp = e.renderTime || e.loadTime || e.startTime;
    }).observe({ type: "largest-contentful-paint", buffered: true });
  } catch {}
  try {
    new PerformanceObserver((l) => {
      for (const e of l.getEntries()) if (!e.hadRecentInput) window.__twp.cls += e.value;
    }).observe({ type: "layout-shift", buffered: true });
  } catch {}
  try {
    new PerformanceObserver((l) => {
      for (const e of l.getEntries()) window.__twp.longtasks += Math.max(0, e.duration - 50);
    }).observe({ type: "longtask", buffered: true });
  } catch {}
};

for (const path of paths) {
  const url = new URL(path, base).href;
  const context = await browser.newContext({
    viewport,
    deviceScaleFactor: desktop ? 1 : 2,
    isMobile: !desktop,
    userAgent: desktop ? undefined :
      "Mozilla/5.0 (Linux; Android 12) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Mobile Safari/537.36",
  });
  const page = await context.newPage();
  await page.addInitScript(initScript);

  // Mid-tier mobile emulation via CDP so the numbers mean something (off with TWP_THROTTLE=0).
  if (throttle) {
    const cdp = await context.newCDPSession(page);
    await cdp.send("Emulation.setCPUThrottlingRate", { rate: 4 });
    await cdp.send("Network.enable");
    await cdp.send("Network.emulateNetworkConditions", {
      offline: false, latency: 150, downloadThroughput: (1.6 * 1024 * 1024) / 8, uploadThroughput: (750 * 1024) / 8,
    });
  }

  // Tally JS transfer size from the network as it loads.
  let jsBytes = 0;
  page.on("response", async (res) => {
    try {
      const type = res.request().resourceType();
      if (type === "script") {
        const h = await res.allHeaders();
        const len = Number(h["content-length"]) || (await res.body().catch(() => Buffer.alloc(0))).length;
        jsBytes += len || 0;
      }
    } catch {}
  });

  await page.goto(url, { waitUntil: "networkidle", timeout: 60000 }).catch(() => {});
  await page.waitForTimeout(1500); // let LCP/CLS settle after idle
  const m = await page.evaluate(() => window.__twp || { lcp: 0, cls: 0, longtasks: 0 });

  const lcp = Math.round(m.lcp);
  const cls = Math.round(m.cls * 1000) / 1000;
  const tbt = Math.round(m.longtasks);
  const jsKB = Math.round(jsBytes / 1024);

  const mark = (v, b) => (v <= b ? "ok  " : "OVER");
  const anyOver = lcp > BUDGET.lcp || cls > BUDGET.cls || tbt > BUDGET.tbt;
  if (anyOver) failed = 1;

  console.log(`\n${url}  [${desktop ? "desktop" : throttle ? "mobile/throttled" : "mobile"}]`);
  console.log(`  LCP  ${lcp} ms       ${mark(lcp, BUDGET.lcp)}  (budget ${BUDGET.lcp})`);
  console.log(`  CLS  ${cls}          ${mark(cls, BUDGET.cls)}  (budget ${BUDGET.cls})`);
  console.log(`  TBT  ${tbt} ms       ${mark(tbt, BUDGET.tbt)}  (budget ${BUDGET.tbt}, lab proxy for INP)`);
  console.log(`  JS   ${jsKB} KB      ${jsKB <= BUDGET.jsKB ? "ok  " : "warn"}  (budget ${BUDGET.jsKB}, advisory)`);

  await context.close();
}

await browser.close();
console.log(
  failed
    ? `\nBudget blown. Fix LCP/CLS/TBT above before shipping (see ux-foundations performance row).`
    : `\nWithin budget. INP is validated live in prod via RUM (app-observability).`
);
process.exit(failed); // 1 if any Core Web Vital over budget, else 0
