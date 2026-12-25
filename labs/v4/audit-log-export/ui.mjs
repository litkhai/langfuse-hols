// ui.mjs — the browser side of the Python steps: one signed-in Chromium context per account. The steps
// start it and talk to it, one JSON command per stdin line, one JSON reply per stdout line:
//   {"as":"admin","name":"export-save","path":"/organization/…","height":1900,
//    "do":[["fill","Region","auto"],["select","Storage Provider","S3 Compatible Storage"],
//          ["set","Export enabled",true],["shot","filled in"],["click","Save"]],"reload":true}
// It opens `path` (when given), runs `do` in order, takes a screenshot, and with "reload" reloads the page
// and takes another. confirm() dialogs are accepted and their text goes into the message.
//
// Every screenshot is masked before it is written: emails, Langfuse keys and the access key fields are
// pixelated on a canvas in memory, so the unmasked image never reaches the disk.
//
// PLAYWRIGHT = path of playwright's index.mjs when the package is not installed next to this file.
import { readdirSync, writeFileSync } from "node:fs";
import { createInterface } from "node:readline";

const { chromium } = await import(process.env.PLAYWRIGHT ?? "playwright");
const WEB = process.env.LAB_WEB;
const OUT = process.env.LAB_SHOTS;
const browser = await chromium.launch();
const pages = {};
const dialogs = {};
let seq = Math.max(0, ...readdirSync(OUT).map((f) => parseInt(f, 10) || 0));
const canvasPage = await (await browser.newContext()).newPage();
const context = { viewport: { width: 1440, height: 1000 }, colorScheme: "light", timezoneId: "UTC", locale: "en-US" };

async function login(name, { email, password }) {
  const page = await (await browser.newContext(context)).newPage();
  dialogs[name] = [];
  page.on("dialog", async (d) => { dialogs[name].push(d.message()); await d.accept(); });
  await page.goto(`${WEB}/auth/sign-in`);
  await page.getByPlaceholder("jsdoe@example.com").fill(email);
  await page.locator('input[type="password"]').fill(password);
  await page.keyboard.press("Enter");
  await page.waitForURL((u) => !u.pathname.startsWith("/auth"), { timeout: 60000 });
  pages[name] = page;
}

async function settle(page) {
  await page.waitForLoadState("networkidle", { timeout: 15000 }).catch(() => {});
  await page.waitForTimeout(1200);
}

const secretRects = (page) => page.evaluate(() => {
  const secret = /[\w.+-]+@[\w-]+(\.[\w-]+)+|\b[ps]k-lf-[\w.*-]+/g;
  const rects = [];
  const add = (r) => { if (r.width && r.height) rects.push([r.x - 2, r.y - 1, r.width + 4, r.height + 2]); };
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walk.nextNode(); n; n = walk.nextNode())
    for (const m of n.data.matchAll(secret)) {
      const range = document.createRange();
      range.setStart(n, m.index);
      range.setEnd(n, m.index + m[0].length);
      // Text cut off by an overflow container is masked only where it shows.
      let clip = null;
      for (let e = n.parentElement; e && !clip; e = e.parentElement)
        if (getComputedStyle(e).overflowX !== "visible") clip = e.getBoundingClientRect();
      for (const r of range.getClientRects()) {
        const right = Math.min(r.right, clip?.right ?? r.right);
        if (right > r.x) add({ x: r.x, y: r.y, width: right - r.x, height: r.height });
      }
    }
  for (const el of document.querySelectorAll("input, textarea"))
    if (["accessKeyId", "secretAccessKey"].includes(el.name) || new RegExp(secret.source).test(el.value)) add(el.getBoundingClientRect());
  return rects;
});

async function snap(page, who, name) {
  const png = (await page.screenshot()).toString("base64");
  const jpg = await canvasPage.evaluate(async ([src, rects]) => {
    const img = new Image();
    img.src = `data:image/png;base64,${src}`;
    await img.decode();
    const c = Object.assign(document.createElement("canvas"), { width: img.width, height: img.height });
    const g = c.getContext("2d");
    g.drawImage(img, 0, 0);
    for (const [x, y, w, h] of rects) {
      const small = Object.assign(document.createElement("canvas"), { width: Math.max(1, Math.round(w / 9)), height: Math.max(1, Math.round(h / 9)) });
      small.getContext("2d").drawImage(c, x, y, w, h, 0, 0, small.width, small.height);
      g.imageSmoothingEnabled = false;
      g.drawImage(small, 0, 0, small.width, small.height, x, y, w, h);
    }
    return c.toDataURL("image/jpeg", 0.75).split(",")[1];
  }, [png, await secretRects(page)]);
  const file = `${String(++seq).padStart(3, "0")}-${who}-${name}.jpg`;
  writeFileSync(`${OUT}/${file}`, Buffer.from(jpg, "base64"));
  return file;
}

// What the page says: confirm() text, toasts, status and alert regions, banners, then the status block.
async function said(page, who) {
  const seen = await page.evaluate(() => {
    const out = [];
    const push = (t) => { t = (t ?? "").replace(/\s+/g, " ").trim(); if (t && t.length < 600 && !out.includes(t)) out.push(t); };
    document.querySelectorAll('[data-sonner-toast], [role="alert"], [role="status"]').forEach((e) => push(e.innerText));
    const main = document.querySelector("main") ?? document.body;
    const text = main.innerText.replace(/[ \t]+/g, " ");
    for (const re of [/Access denied\n+[^\n]+/, /Last export failed\n+[^\n]+/, /Data exported up to\n+[^\n]+/, /Next export[^\n]*\n+[^\n]+/i,
                      /Scheduled audit log export\n+(Active|Queued|Pending|Running|Disabled|Error|Idle)[^\n]*/i]) push(text.match(re)?.[0]);
    // Nothing of the above: name the page that opened, by its first headings.
    if (!out.length) push([...main.querySelectorAll("h1, h2, h3, h4")].map((e) => e.innerText.trim()).filter(Boolean).slice(0, 4).join(" / ") || document.title);
    return out;
  });
  return [...dialogs[who].splice(0).map((d) => `confirm: ${d}`), ...seen].join(" · ");
}

async function run(page, [what, label, value]) {
  const field = page.getByLabel(label, { exact: true }).first();
  if (what === "fill") await field.fill(value);
  else if (what === "select") {
    await field.click();
    await page.getByRole("option", { name: value }).first().click();
  } else if (what === "set") {
    await field.waitFor();
    const on = (await field.getAttribute("aria-checked")) ?? (await field.getAttribute("data-state")) ?? String(await field.isChecked());
    if (["true", "checked"].includes(on) !== value) await field.click();
  } else if (what === "click") await page.getByRole("button", { name: label, exact: true }).first().click();
  else if (what === "link") await page.getByRole("link", { name: label }).first().click();
  else if (what === "wait") await page.getByText(label).first().waitFor({ timeout: value ?? 30000 });
  else throw new Error(`unknown action ${what}`);
  await page.waitForTimeout(300);
}

for (const [name, a] of Object.entries(JSON.parse(process.env.LAB_ACCOUNTS))) await login(name, a);
console.log(JSON.stringify({ ok: true }));

for await (const line of createInterface({ input: process.stdin })) {
  const c = JSON.parse(line);
  const page = pages[c.as];
  const shots = [];
  const shoot = async (what) => {
    const at = new Date().toISOString().slice(11, 19);
    const message = await said(page, c.as);
    shots.push({ at, what, message, file: await snap(page, c.as, `${c.name}-${what.replace(/\W+/g, "-")}`) });
  };
  try {
    await page.setViewportSize({ width: 1440, height: c.height ?? 1000 });
    if (c.path) { await page.goto(WEB + c.path); await settle(page); }
    for (const step of c.do ?? []) {
      if (step[0] === "shot") await shoot(step[1]);
      else await run(page, step);
    }
    if (c.do?.length) await settle(page);
    await shoot(c.do?.length ? "after" : "opened");
    if (c.reload) { await page.reload(); await settle(page); await shoot("reloaded"); }
    const text = (await page.locator("body").innerText()).replace(/[ \t]+/g, " ");
    const url = page.url().replace(WEB, "");
    if (c.leave !== false) await page.goto("about:blank"); // no background refetches between steps
    console.log(JSON.stringify({ ok: true, shots, url, text }));
  } catch (err) {
    const file = await snap(page, c.as, `${c.name}-error`).catch(() => null);
    console.log(JSON.stringify({ ok: false, error: `${String(err).slice(0, 500)} (${file})` }));
  }
}
await browser.close();
