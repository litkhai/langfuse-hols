// 16-screens.mjs — the UI side of 16-budgets.py (#112): one signed-in browser context per account,
// kept for the whole run, so every step is seen by admin, alice and bob (and carol from b7 on) on a
// freshly loaded page. 16-budgets.py starts it and talks to it; it is not run on its own.
//
// Protocol: one JSON command per stdin line, one JSON reply per stdout line.
//   {"cmd":"login","as":"carol","email":…,"password":…}         sign in one more account
//   {"cmd":"shot","step":"b01-key-budget","views":{"admin":["users","keys"],"alice":["keys"]}}
//   {"cmd":"reset","as":"admin","tab":"users","row":"Bob","step":…}  Reset budget from the row menu ("dry":true: Cancel)
//   {"cmd":"edit","as":"alice","tab":"keys","row":"alice-warn","step":…}  open Edit budget, shoot, close
//   {"cmd":"traces","as":"admin","tab":"users","row":"Bob","step":…}  Show traces from the row menu
//   {"cmd":"mail","step":…,"ids":[…]}                                 Mailpit inbox and the given messages
//   {"cmd":"row","as":…,"view":"guardrails","row":"<regex>","step":…}  click a row, shoot what opens (#134)
// Each shot goes to results/budgets/screens/<nn>-<step>-<account>-<view>.jpg (1440 wide, light, UTC),
// and the reply carries the text of every table row the page showed, for the step log.
//
// PLAYWRIGHT = path of playwright's index.mjs. LAB_ACCOUNTS = {"admin":{email,password},…}.
import { mkdirSync } from "node:fs";
import { createInterface } from "node:readline";

const { chromium } = await import(process.env.PLAYWRIGHT ?? "playwright");
const WEB = process.env.LAB_WEB ?? "http://localhost:13000";
const MAILPIT = process.env.LAB_MAILPIT ?? "http://localhost:18025";
const ORG = process.env.LAB_ORG;
const here = new URL(".", import.meta.url).pathname;
// LAB_SCREENS_DIR: another results folder (18-screens.py uses results/rerun/screens).
const OUT = process.env.LAB_SCREENS_DIR ?? `${here}results/budgets/screens`;
mkdirSync(OUT, { recursive: true });

const VIEWS = {
  users: "ai-gateway/budgets",
  keys: "ai-gateway/budgets?tab=apiKeys",
  apikeys: "ai-gateway/api-keys",
  overview: "ai-gateway",
  models: "ai-gateway/models",
  // 22-guardrails.py and 23-groups.py (#134)
  guardrails: "ai-gateway/guardrails",
  groups: "settings/groups",
  groupbudgets: "ai-gateway/budgets?tab=groups",
};
// A view that starts with "/" is a path on the web host (18-screens.py: project traces, settings).
const viewUrl = (view) => (view.startsWith("/") ? `${WEB}${view}` : `${WEB}/organization/${ORG}/${VIEWS[view]}`);
const viewName = (view) => (view.startsWith("/") ? view.split("?")[0].split("/").filter(Boolean).slice(-2).join("-") : view);
const browser = await chromium.launch();
const pages = {};
let seq = Number(process.env.LAB_SHOT_START ?? 0);

async function login(name, email, password) {
  // ignoreHTTPSErrors: the Helm step serves the UI with the lab's self-signed CA.
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, colorScheme: "light", timezoneId: "UTC", ignoreHTTPSErrors: true });
  const page = await ctx.newPage();
  await page.goto(`${WEB}/auth/sign-in`);
  await page.getByPlaceholder("jsdoe@example.com").fill(email);
  await page.locator('input[type="password"]').fill(password);
  await page.keyboard.press("Enter");
  await page.waitForURL((u) => !u.pathname.startsWith("/auth"), { timeout: 30000 });
  pages[name] = page;
}

async function settle(page) {
  await page.waitForLoadState("networkidle").catch(() => {});
  await page.waitForTimeout(1200);
}

async function rows(page) {
  return page.locator("table tbody tr").evaluateAll((trs) =>
    trs.map((tr) => [...tr.querySelectorAll("td")].map((td) => td.innerText.replace(/\s+/g, " ").trim()).filter(Boolean).join(" | ")));
}

async function snap(page, step, who, view, fullPage = true) {
  seq += 1;
  const file = `${String(seq).padStart(3, "0")}-${step}-${who}-${view}.jpg`;
  await page.screenshot({ path: `${OUT}/${file}`, type: "jpeg", quality: 70, fullPage });
  return file;
}

async function open(who, view) {
  const page = pages[who];
  await page.goto(viewUrl(view));
  await settle(page);
  return page;
}

async function rowMenu(page, row) {
  const tr = page.getByRole("row", { name: new RegExp(`\\b${row}\\b`) }).first();
  await tr.getByRole("button", { name: "Open actions menu" }).click();
  await page.getByRole("menuitem").first().waitFor();
}

const handlers = {
  async login(c) {
    await login(c.as, c.email, c.password);
    return {};
  },
  async shot(c) {
    const shots = [];
    for (const [who, views] of Object.entries(c.views)) {
      for (const view of views) {
        const page = await open(who, view);
        shots.push({ who, view, url: page.url().replace(WEB, ""), file: await snap(page, c.step, who, viewName(view)), rows: await rows(page) });
      }
    }
    return { shots };
  },
  async reset(c) {
    const page = await open(c.as, c.tab);
    const shots = [];
    await rowMenu(page, c.row);
    shots.push({ who: c.as, view: "menu", file: await snap(page, c.step, c.as, "menu", false) });
    await page.getByRole("menuitem", { name: "Reset budget" }).click();
    const dialog = page.getByRole("dialog");
    await dialog.waitFor();
    await page.waitForTimeout(500); // the dialog fades in
    shots.push({ who: c.as, view: "dialog", file: await snap(page, c.step, c.as, "reset-dialog", false), text: (await dialog.innerText()).replace(/\s+/g, " ") });
    if (c.dry) {
      // Look only: Cancel, nothing is reset.
      await dialog.getByRole("button", { name: "Cancel" }).click();
      return { shots };
    }
    await dialog.getByRole("button", { name: "Reset budget" }).click();
    await dialog.waitFor({ state: "hidden", timeout: 15000 });
    await settle(page);
    await page.reload();
    await settle(page);
    shots.push({ who: c.as, view: c.tab, file: await snap(page, c.step, c.as, `${c.tab}-after-reset`), rows: await rows(page) });
    return { shots };
  },
  async edit(c) {
    const page = await open(c.as, c.tab);
    await rowMenu(page, c.row);
    await page.getByRole("menuitem", { name: "Edit budget" }).click();
    const dialog = page.getByRole("dialog");
    await dialog.waitFor();
    await page.waitForTimeout(500);
    const file = await snap(page, c.step, c.as, "edit-dialog", false);
    const text = (await dialog.innerText()).replace(/\s+/g, " ");
    const checks = await dialog.locator('[role="checkbox"]').evaluateAll((els) =>
      els.map((el) => ({ label: (el.getAttribute("aria-label") || el.closest("label")?.innerText || el.parentElement?.innerText || "").trim(),
                         checked: el.getAttribute("aria-checked") ?? String(el.checked) })));
    await page.keyboard.press("Escape");
    return { shots: [{ who: c.as, view: "edit-dialog", file, text, checks }] };
  },
  async traces(c) {
    const page = await open(c.as, c.tab);
    await rowMenu(page, c.row);
    await page.getByRole("menuitem", { name: "Show traces" }).click();
    await page.waitForURL((u) => u.pathname.includes("/traces"), { timeout: 30000 });
    await settle(page);
    await page.waitForTimeout(2000);
    return { shots: [{ who: c.as, view: "traces", url: page.url().replace(WEB, ""), file: await snap(page, c.step, c.as, "traces", false), rows: await rows(page) }] };
  },
  // {"cmd":"row","as":"admin","view":"guardrails","row":"pii-redact","step":…}  click a table row, shoot what opens (#134)
  async row(c) {
    const page = await open(c.as, c.view);
    await page.getByRole("row", { name: new RegExp(c.row) }).first().click();
    await settle(page);
    await page.waitForTimeout(800);
    const dialog = page.getByRole("dialog");
    const text = (await dialog.count()) ? (await dialog.first().innerText()).replace(/\s+/g, " ") : (await page.locator("main").last().innerText()).replace(/\s+/g, " ");
    return { shots: [{ who: c.as, view: `${c.view}-${c.row}`, url: page.url().replace(WEB, ""), file: await snap(page, c.step, c.as, `${c.view}-row`, false), text }] };
  },
  async mail(c) {
    const page = pages.mail ?? (pages.mail = await (await browser.newContext({ viewport: { width: 1440, height: 900 }, colorScheme: "light", timezoneId: "UTC" })).newPage());
    await page.goto(MAILPIT);
    await settle(page);
    const shots = [{ who: "mailpit", view: "inbox", file: await snap(page, c.step, "mailpit", "inbox", false) }];
    for (const id of c.ids ?? []) {
      await page.goto(`${MAILPIT}/view/${id}`);
      await settle(page);
      await page.waitForTimeout(1000);
      shots.push({ who: "mailpit", view: id, file: await snap(page, c.step, "mailpit", `message-${shots.length}`) });
    }
    return { shots };
  },
};

for (const [name, a] of Object.entries(JSON.parse(process.env.LAB_ACCOUNTS))) await login(name, a.email, a.password);
console.log(JSON.stringify({ ready: Object.keys(pages) }));

for await (const line of createInterface({ input: process.stdin })) {
  if (!line.trim()) continue;
  const c = JSON.parse(line);
  try {
    console.log(JSON.stringify({ ok: true, ...(await handlers[c.cmd](c)) }));
  } catch (err) {
    const page = pages[c.as];
    const file = page ? await snap(page, c.step ?? "error", c.as, "error", false).catch(() => null) : null;
    console.log(JSON.stringify({ ok: false, error: String(err).slice(0, 400), file }));
  }
}
await browser.close();
