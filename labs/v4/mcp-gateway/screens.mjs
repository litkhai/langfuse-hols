// screens.mjs — the browser side of the lab. lablib.Run starts it; it is not run on its own.
// One signed-in context per account. One JSON command per stdin line, one JSON reply per stdout line:
//   {"as":"alice","path":"/…","do":[["click","Save"],…],"file":"03-01-alice-x","reload":true,"dir":…}
// Screenshots: 1440x1000, light, UTC. Each reply lists the boxes of email addresses and keys on the
// page; lablib.pixelate() covers them before the file is kept.
//
// PLAYWRIGHT = path of playwright's index.mjs. LAB_ACCOUNTS = {"owner":{email,password},…}.
import { createInterface } from "node:readline";

const { chromium } = await import(process.env.PLAYWRIGHT ?? "playwright");
const WEB = process.env.LAB_WEB;
const browser = await chromium.launch();
const pages = {};

async function page(who) {
  if (pages[who]) return pages[who];
  const { email, password } = JSON.parse(process.env.LAB_ACCOUNTS)[who];
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 1000 }, colorScheme: "light", timezoneId: "UTC" });
  const p = await ctx.newPage();
  await p.goto(`${WEB}/auth/sign-in`);
  await p.getByPlaceholder("jsdoe@example.com").fill(email);
  await p.locator('input[type="password"]').fill(password);
  await p.keyboard.press("Enter");
  await p.waitForURL((u) => !u.pathname.startsWith("/auth"), { timeout: 30000 });
  return (pages[who] = p);
}

async function settle(p) {
  await p.waitForLoadState("networkidle", { timeout: 15000 }).catch(() => {});
  await p.waitForTimeout(1200);
}

const boxes = (p) =>
  p.evaluate(() => {
    const secret = /[\w.+-]+@[\w-]+(\.[\w-]+)+|(sk-lf-|lf-gw|lf_gw|ghp_)[\w-]*(…|\.{3})?[\w-]*/g;
    const out = [];
    const add = (r) => r.width && r.height && out.push([r.x, r.y, r.width, r.height]);
    const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let n = walk.nextNode(); n; n = walk.nextNode())
      for (const m of n.data.matchAll(secret)) {
        const range = document.createRange();
        range.setStart(n, m.index);
        range.setEnd(n, m.index + m[0].length);
        for (const r of range.getClientRects()) add(r);
      }
    for (const el of document.querySelectorAll("input,textarea")) if (el.value.match(secret)) add(el.getBoundingClientRect());
    return out;
  });

const act = {
  click: (p, name, role = "button", exact = true) => p.getByRole(role, { name, exact }).first().click(),
  text: (p, t) => p.getByText(t, { exact: true }).first().click(),
  fill: (p, label, value) => p.getByRole("textbox", { name: label, exact: true }).first().fill(value),
  hint: (p, placeholder, value) => p.getByPlaceholder(placeholder).first().fill(value),
  focus: (p, name) => p.getByRole("combobox", { name, exact: true }).first().focus(),
  css: (p, selector) => p.locator(selector).first().click(),
  press: (p, key) => p.keyboard.press(key),
  type: (p, value) => p.keyboard.type(value, { delay: 15 }),
  wait: (p, ms) => p.waitForTimeout(ms),
  gone: (p) => p.getByRole("dialog").first().waitFor({ state: "hidden", timeout: 20000 }),
  url: (p, part) => p.waitForURL((u) => u.href.includes(part), { timeout: 20000 }),
};

console.log("ready");
for await (const line of createInterface({ input: process.stdin })) {
  if (!line.trim()) continue;
  const c = JSON.parse(line);
  const reply = { ok: true, shots: [], url: "", text: "" };
  let p;
  const snap = async (suffix) => {
    const file = `${c.file}${suffix}.webp`;
    const found = await boxes(p);
    // Playwright writes PNG here; pixelate() reads it and stores WebP under the same name.
    const { writeFile } = await import("node:fs/promises");
    await writeFile(`${c.dir}/${file}`, await p.screenshot());
    reply.shots.push({ file, boxes: found });
  };
  try {
    p = await page(c.as);
    if (c.path) await p.goto(WEB + c.path);
    await settle(p);
    for (const [name, ...args] of c.do) {
      if (name === "snap") await snap(`-${args[0]}`);
      else await act[name](p, ...args);
      await p.waitForTimeout(350);
    }
    if (c.do.length) await settle(p);
    await snap("");
    if (c.reload) {
      await p.reload();
      await settle(p);
      await snap("-reloaded");
    }
  } catch (err) {
    reply.ok = false;
    reply.error = String(err).slice(0, 500);
    if (p) await snap("-error").catch(() => {});
  }
  if (p) {
    reply.url = p.url().replace(WEB, "");
    reply.text = await p.locator("body").innerText().catch(() => "");
    const toast = await p.locator('[data-sonner-toast], [role="alert"]').allInnerTexts().catch(() => []);
    reply.said = toast.join(" ").replace(/\s+/g, " ").trim();
  }
  console.log(JSON.stringify(reply));
}
await browser.close();
