// 10-captures.mjs — Langfuse UI screenshots for search-bench (Playwright, Chromium, 1440 x 900, light, UTC).
// Signs in as the init user of _base/.env and runs a list of shots read as JSON from argv[2]:
//   [{"name":"01-traces","path":"/project/<pid>/traces","click":["text", …],"full":true,"wait":1500,"width":1440}, …]
// "click" items are clicked in order (exact visible text, first match) before the shot.
// Writes captures/<name>.png and prints one JSON line per shot: {name, url, title, text} (text = first 4,000
// characters of the page, for the step log). PLAYWRIGHT = path of playwright's index.mjs when it is not
// installed next to this file. 10-captures.py builds the list and calls this.
import { mkdirSync, readFileSync } from "node:fs";
const { chromium } = await import(process.env.PLAYWRIGHT ?? "playwright");

const H = process.env.LANGFUSE_HOST ?? "http://localhost:3000";
const OUT = process.env.CAPTURE_DIR ?? new URL("./captures/", import.meta.url).pathname;
mkdirSync(OUT, { recursive: true });
const shots = JSON.parse(readFileSync(process.argv[2], "utf8"));

const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, colorScheme: "light", timezoneId: "UTC" });
const page = await ctx.newPage();
await page.goto(`${H}/auth/sign-in`);
await page.getByPlaceholder("jsdoe@example.com").fill(process.env.LANGFUSE_INIT_USER_EMAIL);
await page.locator('input[type="password"]').fill(process.env.LANGFUSE_INIT_USER_PASSWORD);
await page.keyboard.press("Enter");
await page.waitForURL((u) => !u.pathname.startsWith("/auth"), { timeout: 30000 });

for (const s of shots) {
  const rec = { name: s.name };
  try {
    await page.setViewportSize({ width: s.width ?? 1440, height: 900 });
    if (s.path) await page.goto(H + s.path);
    await page.waitForLoadState("networkidle").catch(() => {});
    await page.waitForTimeout(s.wait ?? 1500);
    for (const c of s.click ?? []) {
      // a visible element with exactly this text (hidden duplicates, e.g. title spans, are skipped)
      await page.getByText(c, { exact: true }).locator("visible=true").first().click({ timeout: 8000 });
      await page.waitForLoadState("networkidle").catch(() => {});
      await page.waitForTimeout(1200);
    }
    await page.screenshot({ path: `${OUT}${s.name}.png`, fullPage: s.full ?? false });
    rec.url = page.url().replace(H, "");
    rec.title = await page.title();
    rec.text = (await page.locator("body").innerText()).replace(/\s+\n/g, "\n").slice(0, 4000);
  } catch (e) {
    rec.error = String(e).slice(0, 300);
  }
  console.log(JSON.stringify(rec));
}
await browser.close();
