#!/usr/bin/env node
/**
 * Playwright visual, interactive, CSP, and presentation reviewer for Video Buddy guides.
 * Resolves `playwright` or `playwright-core` from `PLAYWRIGHT_MODULE`, `NODE_PATH`,
 * or existing local cache without adding node_modules to the repository.
 * Optional env vars:
 *   PLAYWRIGHT_MODULE  Absolute path or package name for playwright/playwright-core
 *   CHROME_BIN         Absolute path to a Chrome/Chromium executable
 *
 * Usage:
 *   node tools/review_guides_pw.mjs --round 1 [--only slug1,slug2]
 */

import { createServer } from "node:http";
import { existsSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { extname, join, normalize, relative, resolve } from "node:path";

const require = createRequire(import.meta.url);
const ROOT = resolve(process.cwd());
const DOCS_DIR = join(ROOT, "docs");
const GUIDES_DIR = join(DOCS_DIR, "guides");

function parseArgs(argv) {
  const opts = { round: "1", only: null };
  for (let i = 0; i < argv.length; i += 1) {
    if (argv[i] === "--round" && argv[i + 1]) {
      opts.round = argv[i + 1];
      i += 1;
    } else if (argv[i] === "--only" && argv[i + 1]) {
      opts.only = new Set(argv[i + 1].split(",").map((s) => s.trim()).filter(Boolean));
      i += 1;
    }
  }
  return opts;
}

function loadPlaywright() {
  const candidates = [
    process.env.PLAYWRIGHT_MODULE,
    "playwright",
    "playwright-core",
    "C:\\Users\\uosmi\\AppData\\Local\\npm-cache\\_npx\\e41f203b7505f1fb\\node_modules\\playwright-core",
    "D:\\code\\ebb-analyzer\\node_modules\\playwright-core",
    "D:\\code\\web-puzzle-slicer\\tools\\node_modules\\playwright-core",
  ].filter(Boolean);
  for (const mod of candidates) {
    try {
      const pw = require(mod);
      if (pw?.chromium) {
        console.log(`Loaded Playwright from: ${mod}`);
        return pw;
      }
    } catch {
      // try next candidate
    }
  }
  throw new Error("Could not locate playwright or playwright-core in NODE_PATH or local cache.");
}

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
  ".gif": "image/gif",
  ".json": "application/json; charset=utf-8",
  ".woff2": "font/woff2",
  ".ico": "image/x-icon",
};

function isDepotHtml(absPath) {
  try {
    const txt = readFileSync(absPath, "utf8");
    return txt.includes('class="gd-page"') || txt.includes("assets/theme.css");
  } catch {
    return false;
  }
}

function startStaticServer() {
  return new Promise((resolveServer) => {
    const server = createServer((req, res) => {
      const rawPath = (req.url || "/").split("?")[0].split("#")[0];
      if (rawPath === "/favicon.ico") {
        res.writeHead(204);
        res.end();
        return;
      }
      let relPath = decodeURIComponent(rawPath).replace(/^\/+/, "");
      if (!relPath) relPath = "guides/index.html";
      const filePath = normalize(join(DOCS_DIR, relPath));
      if (!filePath.startsWith(DOCS_DIR) || !existsSync(filePath) || !statSync(filePath).isFile()) {
        res.writeHead(404, { "Content-Type": "text/plain" });
        res.end("Not found");
        return;
      }
      const ext = extname(filePath).toLowerCase();
      const headers = {
        "Content-Type": MIME[ext] || "application/octet-stream",
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
      };
      if (ext === ".html" && isDepotHtml(filePath)) {
        headers["Content-Security-Policy"] =
          "sandbox allow-scripts; default-src 'self'; frame-ancestors 'none'";
      }
      res.writeHead(200, headers);
      res.end(readFileSync(filePath));
    });
    server.listen(0, "127.0.0.1", () => {
      const addr = server.address();
      resolveServer({ server, baseUrl: `http://127.0.0.1:${addr.port}` });
    });
  });
}

function collectPages(onlySet) {
  const pages = [];
  function walk(dir) {
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
      const full = join(dir, entry.name);
      if (entry.isDirectory()) {
        if (entry.name === "companion" || entry.name === "assets" || entry.name === "evidence") continue;
        walk(full);
      } else if (entry.isFile() && entry.name.endsWith(".html")) {
        pages.push(full);
      }
    }
  }
  walk(GUIDES_DIR);
  const statusFile = join(DOCS_DIR, "status.html");
  if (existsSync(statusFile)) pages.push(statusFile);
  pages.sort();
  return pages
    .map((abs) => {
      const rel = relative(DOCS_DIR, abs).replace(/\\/g, "/");
      const slug = rel
        .replace(/\.html$/, "")
        .replace(/^guides\//, "")
        .replace(/\//g, "__");
      return { abs, rel, slug, isDepot: isDepotHtml(abs) };
    })
    .filter((p) => !onlySet || onlySet.has(p.slug) || onlySet.has(p.rel));
}

const SHOT_ALLOWLIST = new Set([
  "meta-muse-video-2-workflow__guide",
  "threejs-ai-build-cost-and-architecture__guide",
  "agent-sandboxes-and-context-ownership__guide",
  "proposals__2026-12-23",
  "index",
  "status",
  // Representative legacy baseline guides
  "claude-blender-workflow__guide",
  "agent-code-review-and-invariants__guide",
  "native-browser__guide",
]);

function hasIssue(rec) {
  return (
    rec.consoleErrors.length > 0 ||
    rec.pageErrors.length > 0 ||
    rec.httpErrors.length > 0 ||
    rec.brokenImages.length > 0 ||
    rec.overflow > 1 ||
    rec.overlappingControls.length > 0 ||
    rec.interactiveFailures.length > 0 ||
    rec.textIssues.length > 0
  );
}

async function auditPageViewport(browser, baseUrl, item, vp, shotsDir, forceShot) {
  const context = await browser.newContext({ viewport: vp, deviceScaleFactor: 1 });
  const page = await context.newPage();
  page.setDefaultTimeout(6000);

  const consoleErrors = [];
  const pageErrors = [];
  const httpErrors = [];

  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(msg.text().slice(0, 240));
  });
  page.on("pageerror", (err) => {
    pageErrors.push(String(err).slice(0, 240));
  });
  page.on("response", (res) => {
    if (res.status() >= 400 && res.url().startsWith(baseUrl)) {
      httpErrors.push(`${res.status()} ${res.url().slice(baseUrl.length)}`);
    }
  });

  const url = `${baseUrl}/${item.rel}`;
  await page.goto(url, { waitUntil: "load" });
  // Wait briefly for deferred scripts and eager images
  await page.waitForTimeout(250);

  // Trigger lazy images to load without slow scrolling across 50k+ px hubs
  await page.evaluate(async () => {
    const imgs = Array.from(document.querySelectorAll("img"));
    for (const img of imgs) {
      img.loading = "eager";
    }
    const maxScroll = Math.min(document.documentElement.scrollHeight, 12000);
    for (let y = 0; y <= maxScroll; y += 900) {
      window.scrollTo(0, y);
      await new Promise((r) => setTimeout(r, 20));
    }
    window.scrollTo(0, 0);
  });
  await page.waitForLoadState("networkidle").catch(() => {});
  await page.waitForTimeout(200);

  const domAudit = await page.evaluate(() => {
    const docOverflow = document.documentElement.scrollWidth - window.innerWidth;
    const bodyOverflow = document.body ? document.body.scrollWidth - window.innerWidth : 0;
    const overflow = Math.max(0, docOverflow, bodyOverflow);

    const brokenImages = [];
    const distortedImages = [];
    for (const img of document.querySelectorAll("img")) {
      const style = window.getComputedStyle(img);
      if (style.display === "none" || style.visibility === "hidden") continue;
      if (!img.complete || img.naturalWidth === 0) {
        brokenImages.push(img.getAttribute("src") || "<no-src>");
        continue;
      }
      const r = img.getBoundingClientRect();
      if (r.width >= 60 && r.height >= 40) {
        const natRatio = img.naturalWidth / img.naturalHeight;
        const renRatio = r.width / r.height;
        const diff = Math.abs(renRatio - natRatio) / natRatio;
        if (diff > 0.18 && style.objectFit !== "cover" && style.objectFit !== "contain") {
          distortedImages.push(
            `${img.getAttribute("src")} nat=${natRatio.toFixed(2)} ren=${renRatio.toFixed(2)}`
          );
        }
      }
    }

    // Check overlapping prompt-box button vs summary text on mobile/desktop
    const overlappingControls = [];
    for (const box of document.querySelectorAll(".prompt-box")) {
      const btn = box.querySelector("button");
      const sum = box.querySelector("summary");
      if (btn && sum) {
        const br = btn.getBoundingClientRect();
        const sr = sum.getBoundingClientRect();
        if (br.width > 0 && sr.height > 0 && br.right > sr.right + 4) {
          overlappingControls.push("prompt-box button exceeds summary right edge");
        }
        const sumStyle = window.getComputedStyle(sum);
        const padRight = parseFloat(sumStyle.paddingRight || "0");
        if (br.width > 0 && padRight < br.width + 12) {
          overlappingControls.push(`prompt-box summary paddingRight (${padRight}px) < button width (${Math.round(br.width)}px)`);
        }
      }
    }

    // Check presentation & text hygiene
    const textIssues = [];
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    const mdRx = /(\*\*[^*\n]{2,}\*\*|(?<!\S)`[^`\n]{2,}`(?!\S)|\{\{[^}]+\}\})/;
    let node;
    while ((node = walker.nextNode())) {
      const parent = node.parentElement;
      if (!parent) continue;
      const tag = parent.tagName.toLowerCase();
      if (["script", "style", "code", "pre", "textarea"].includes(tag)) continue;
      if (parent.closest("code, pre, script, style, textarea")) continue;
      const t = node.textContent || "";
      const m = t.match(mdRx);
      if (m) {
        textIssues.push(`raw token ${JSON.stringify(m[0].slice(0, 40))} in <${tag}>`);
        if (textIssues.length >= 5) break;
      }
    }

    for (const h of document.querySelectorAll("h1, h2, h3")) {
      if (!h.textContent?.trim()) textIssues.push(`empty <${h.tagName.toLowerCase()}>`);
    }

    // Body font size check
    const bodyFs = parseFloat(window.getComputedStyle(document.body).fontSize || "16");
    if (bodyFs < 14) textIssues.push(`small body font-size: ${bodyFs}px`);

    // Check duplicate IDs
    const idCounts = new Map();
    for (const el of document.querySelectorAll("[id]")) {
      idCounts.set(el.id, (idCounts.get(el.id) || 0) + 1);
    }
    for (const [id, c] of idCounts.entries()) {
      if (c > 1) textIssues.push(`duplicate id="#${id}" (${c})`);
    }

    // Check sticky header covering hash target
    let stickyCover = null;
    const subbar = document.querySelector(".gd-subbar");
    if (subbar) {
      const sPos = window.getComputedStyle(subbar).position;
      const sH = subbar.getBoundingClientRect().height;
      if (sPos === "sticky" && sH > 130) {
        stickyCover = `sticky .gd-subbar height=${Math.round(sH)}px`;
      }
    }

    // Gather offending horizontal overflow elements (helpful diagnostics!)
    const offenders = [];
    if (overflow > 1) {
      for (const el of document.querySelectorAll("*")) {
        const r = el.getBoundingClientRect();
        if (r.right > window.innerWidth + 2 && r.width > 10) {
          const st = window.getComputedStyle(el);
          if (st.position === "fixed" || st.display === "none") continue;
          const parentClipped = el.closest(".table-wrap, pre, .diff-panel, .mini-code");
          if (parentClipped) {
            const pr = parentClipped.getBoundingClientRect();
            const pst = window.getComputedStyle(parentClipped);
            if ((pst.overflowX === "auto" || pst.overflowX === "scroll" || pst.overflowX === "hidden") && pr.right <= window.innerWidth + 2) {
              continue;
            }
          }
          offenders.push(`${el.tagName.toLowerCase()}${el.className && typeof el.className === "string" ? "." + el.className.trim().split(/\s+/).slice(0, 2).join(".") : ""}(r=${Math.round(r.right)})`);
          if (offenders.length >= 6) break;
        }
      }
    }

    return {
      title: document.title,
      overflow,
      offenders,
      scrollHeight: document.documentElement.scrollHeight,
      brokenImages,
      distortedImages,
      overlappingControls,
      textIssues,
      stickyCover,
      imageCount: document.querySelectorAll("img").length,
      detailsCount: document.querySelectorAll("details").length,
      sceneBtnCount: document.querySelectorAll("[data-set-scene]").length,
      filterBtnCount: document.querySelectorAll("[data-hub-filter]").length,
      copyBtnCount: document.querySelectorAll(".prompt-box button").length,
      hasNavTabs: document.querySelectorAll('[role="tab"]').length,
    };
  });

  // Exercise interactive controls
  const interactiveFailures = [];
  if (domAudit.sceneBtnCount > 0) {
    const ids = await page.evaluate(() =>
      Array.from(new Set(Array.from(document.querySelectorAll("[data-set-scene]")).map((b) => b.dataset.setScene)))
    );
    for (const sid of ids) {
      const btn = page.locator(`[data-set-scene="${sid}"]`).first();
      await btn.click();
      await page.waitForTimeout(40);
      const state = await page.evaluate((target) => {
        const stage = document.getElementById("sim-stage");
        const activeBtn = document.querySelector(`[data-set-scene="${target}"]`);
        const live = document.getElementById("sim-live");
        const visibleScene = document.querySelector(`.sim-scene[data-scene-id="${target}"]`);
        return {
          stageScene: stage?.dataset?.scene,
          pressed: activeBtn?.getAttribute("aria-pressed"),
          liveText: live?.textContent?.trim(),
          sceneDisplay: visibleScene ? window.getComputedStyle(visibleScene).display : "missing",
        };
      }, sid);
      if (state.stageScene !== sid || state.pressed !== "true" || state.sceneDisplay === "none") {
        interactiveFailures.push(`scene ${sid}: ${JSON.stringify(state)}`);
      }
    }
    // Reset to first scene
    if (ids[0]) await page.locator(`[data-set-scene="${ids[0]}"]`).first().click();
  }

  if (domAudit.filterBtnCount > 0) {
    const filters = await page.evaluate(() =>
      Array.from(document.querySelectorAll("[data-hub-filter]")).map((b) => b.dataset.hubFilter)
    );
    for (const f of filters) {
      await page.locator(`[data-hub-filter="${f}"]`).first().click();
      await page.waitForTimeout(30);
      const st = await page.evaluate((target) => {
        const btn = document.querySelector(`[data-hub-filter="${target}"]`);
        const visible = Array.from(document.querySelectorAll("[data-group]")).filter((el) => !el.hidden).length;
        const status = document.getElementById("filter-status")?.textContent?.trim() || "";
        return { pressed: btn?.getAttribute("aria-pressed"), visible, status };
      }, f);
      if (st.pressed !== "true" || (f !== "all" && st.visible === 0)) {
        interactiveFailures.push(`filter ${f}: ${JSON.stringify(st)}`);
      }
    }
    await page.locator('[data-hub-filter="all"]').first().click();
  }

  if (domAudit.copyBtnCount > 0) {
    const copyBtn = page.locator(".prompt-box button").first();
    await copyBtn.click();
    await page.waitForTimeout(80);
    const statusText = await page.evaluate(
      () => document.querySelector(".prompt-box .copy-status")?.textContent?.trim() || ""
    );
    if (!statusText) {
      interactiveFailures.push("copy button clicked but .copy-status remained empty");
    }
  }

  // Test status.html tabs
  if (domAudit.hasNavTabs > 0 && item.slug === "status") {
    const tabIds = await page.evaluate(() =>
      Array.from(document.querySelectorAll('[role="tab"]')).map((t) => t.id)
    );
    for (const tid of tabIds) {
      await page.locator(`#${tid}`).click();
      await page.waitForTimeout(60);
      const sel = await page.locator(`#${tid}`).getAttribute("aria-selected");
      if (sel !== "true") interactiveFailures.push(`tab #${tid} not selected`);
    }
    if (tabIds[0]) await page.locator(`#${tabIds[0]}`).click();
  }

  const record = {
    rel: item.rel,
    slug: item.slug,
    isDepot: item.isDepot,
    viewport: `${vp.width}x${vp.height}`,
    consoleErrors,
    pageErrors,
    httpErrors,
    ...domAudit,
    interactiveFailures,
    shots: [],
  };

  // Capture screenshots AFTER resetting scroll to top so sticky bars sit cleanly
  if (forceShot || hasIssue(record)) {
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.waitForTimeout(80);
    const tag = `${item.slug}_${vp.width}`;
    const foldPath = join(shotsDir, `${tag}_fold.png`);
    await page.screenshot({ path: foldPath, fullPage: false, timeout: 15000 });
    record.shots.push(relative(ROOT, foldPath).replace(/\\/g, "/"));
    if (forceShot) {
      if (domAudit.scrollHeight > 25000) {
        await page.evaluate(() => window.scrollTo(0, 660));
        await page.waitForTimeout(80);
        const midPath = join(shotsDir, `${tag}_mid.png`);
        await page.screenshot({ path: midPath, fullPage: false, timeout: 15000 });
        record.shots.push(relative(ROOT, midPath).replace(/\\/g, "/"));
        await page.evaluate(() => window.scrollTo(0, 0));
      } else {
        const fullPath = join(shotsDir, `${tag}_full.png`);
        await page.screenshot({ path: fullPath, fullPage: true, timeout: 15000 });
        record.shots.push(relative(ROOT, fullPath).replace(/\\/g, "/"));
      }
    }
    // Capture interactive state shot on desktop Depot pages
    if (forceShot && item.isDepot && vp.width === 1440 && domAudit.sceneBtnCount >= 2) {
      await page.locator('[data-set-scene="s2"]').first().click();
      await page.evaluate(() => window.scrollTo(0, 0));
      await page.waitForTimeout(80);
      const interPath = join(shotsDir, `${tag}_stage2.png`);
      await page.screenshot({ path: interPath, fullPage: false });
      record.shots.push(relative(ROOT, interPath).replace(/\\/g, "/"));
    }
  }

  await context.close();
  return record;
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  const outDir = join(ROOT, ".scratch", "pw-review", `round-${opts.round}`);
  const shotsDir = join(outDir, "shots");
  mkdirSync(shotsDir, { recursive: true });

  const pw = loadPlaywright();
  const { server, baseUrl } = await startStaticServer();
  const pages = collectPages(opts.only);
  console.log(`Auditing ${pages.length} HTML page(s) from ${baseUrl} (round ${opts.round})...`);

  let browser;
  try {
    const chromeBin = process.env.CHROME_BIN;
    if (chromeBin && existsSync(chromeBin)) {
      browser = await pw.chromium.launch({ executablePath: chromeBin, headless: true });
      console.log("Browser: CHROME_BIN (headless)");
    } else {
      try {
        browser = await pw.chromium.launch({ channel: "chrome", headless: true });
        console.log("Browser: system Chrome (headless)");
      } catch {
        browser = await pw.chromium.launch({ headless: true });
        console.log("Browser: cached Playwright Chromium (headless)");
      }
    }

    const viewports = [
      { width: 1440, height: 900 },
      { width: 375, height: 812 },
    ];
    const results = [];
    for (const item of pages) {
      const forceShot = SHOT_ALLOWLIST.has(item.slug) || Boolean(opts.only);
      for (const vp of viewports) {
        const rec = await auditPageViewport(browser, baseUrl, item, vp, shotsDir, forceShot);
        results.push(rec);
        const flag = hasIssue(rec) ? "ISSUE" : "OK";
        if (flag === "ISSUE" || item.isDepot || item.slug === "index" || item.slug === "status") {
          console.log(
            `[${flag}] ${item.rel} (${rec.viewport}) ovf=${rec.overflow} img=${rec.imageCount}/${rec.brokenImages.length}bad con=${rec.consoleErrors.length} http=${rec.httpErrors.length} int=${rec.interactiveFailures.length} txt=${rec.textIssues.length}`
          );
        }
      }
    }

    const issueRecs = results.filter(hasIssue);
    const summary = {
      round: opts.round,
      totalPages: pages.length,
      totalChecks: results.length,
      cleanChecks: results.length - issueRecs.length,
      issueChecks: issueRecs.length,
      issuePages: Array.from(new Set(issueRecs.map((r) => r.rel))),
      depotIssuePages: Array.from(new Set(issueRecs.filter((r) => r.isDepot).map((r) => r.rel))),
      distortedImagePages: Array.from(
        new Set(results.filter((r) => r.distortedImages.length > 0).map((r) => r.rel))
      ),
      stickyIssues: results.filter((r) => r.stickyCover).map((r) => `${r.rel} ${r.viewport}: ${r.stickyCover}`),
      results,
    };
    const reportPath = join(outDir, "report.json");
    writeFileSync(reportPath, JSON.stringify(summary, null, 2), "utf8");
    console.log(`\nReport written: ${reportPath}`);
    console.log(
      `Summary: ${summary.cleanChecks}/${summary.totalChecks} clean | ${summary.issuePages.length} page(s) with issues (${summary.depotIssuePages.length} Depot)`
    );
  } finally {
    if (browser) await browser.close();
    server.close();
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
