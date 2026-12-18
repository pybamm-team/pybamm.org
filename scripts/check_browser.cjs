// Exercise the deployed URLs against local files. Never contact third parties.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { chromium } = require("playwright");

const root = path.resolve(process.argv[2] || "public");
const origin = "https://pybamm.org";

async function check(browser) {
  const page = await browser.newPage();
  page.setDefaultTimeout(5000);
  const errors = [];
  const searchRequests = [];
  const playerRequests = [];
  let blockingMetadata = false;
  page.on("pageerror", (error) => {
    // Pagefind 1.6 also reports the deliberately failed request from its worker.
    if (blockingMetadata && error.message === "Failed to load Pagefind metadata" &&
        error.stack?.includes("/pagefind/pagefind-worker.js")) return;
    errors.push(error.message);
  });
  await page.route("**/*", (route) => {
    const url = new URL(route.request().url());
    if (page.url() === origin + "/training/" && url.hostname.includes("youtube")) {
      playerRequests.push(url.href);
    }
    if (url.origin !== origin) return route.abort();
    if (url.pathname.startsWith("/pagefind/")) searchRequests.push(url.pathname);
    const file = path.join(root, url.pathname, url.pathname.endsWith("/") ? "index.html" : "");
    if (!fs.existsSync(file)) {
      errors.push("Missing " + url.pathname);
      return route.fulfill({ status: 404 });
    }
    return route.fulfill({ path: file });
  });

  const sitemap = fs.readFileSync(path.join(root, "sitemap.xml"), "utf8");
  const urls = [...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1]);
  assert.ok(urls.includes(origin + "/learn/"));
  for (const [width, colorScheme] of [[360, "light"], [1440, "dark"]]) {
    await page.setViewportSize({ width, height: 820 });
    await page.emulateMedia({ colorScheme });
    for (const url of [...urls, origin + "/404/"]) {
      await page.goto(url);
      await page.evaluate(() => document.fonts.ready);
      const html = page.locator("html");
      assert.equal(await html.getAttribute("data-theme"), colorScheme);
      assert.equal(await html.evaluate((el) => el.scrollWidth), width, url);
      if (url === origin + "/") await page.waitForSelector("#play");
      if (url === origin + "/battery-modelling/") {
        await page.waitForSelector("#explorer-rate:enabled");
      }
      if (url === origin + "/learn/") {
        const menu = page.locator("#menu-toggle");
        if (await menu.isVisible()) await menu.click();
        await page.locator("#site-links summary", { hasText: "Learn" }).click();
        const links = page.locator(".grouped-links");
        const featured = links.getByRole("group", { name: "Battery modelling" }).getByRole("link");
        assert.equal(await featured.count(), 3);
        for (const guide of await featured.all()) {
          const target = await guide.getAttribute("href");
          assert.ok(await page.locator(`.guide-list a[href="${target}"]`).isVisible(), target);
        }
        const notebooks = await links.getByText("Example notebooks").getAttribute("href");
        assert.equal(notebooks, await page.locator("#example-notebooks").getAttribute("href"));
        assert.match(notebooks, /^https:\/\/docs\.pybamm\.org\/en\/stable\//);
        await page.keyboard.press("Escape");
        assert.ok(await links.isHidden());
      }
      if (url === origin + "/training/") {
        const guide = page.locator('main a[href*="battery-modelling/"]');
        assert.ok(await guide.first().isVisible(), "Training should point beginners to the guide");
        assert.deepEqual(playerRequests, [], "YouTube loaded before selecting a recording");
        const recording = page.locator("a.recording").first();
        const dialog = page.locator("#recording-player");
        const frame = dialog.locator("iframe");
        const request = page.waitForRequest("https://www.youtube-nocookie.com/embed/**");
        await recording.press("Enter");
        await request;
        assert.equal(await dialog.locator("a").getAttribute("href"), await recording.getAttribute("href"));
        assert.equal(await frame.getAttribute("title"), await dialog.locator("strong").textContent());
        const box = await frame.boundingBox();
        assert.ok(box.width <= width && box.width >= Math.min(width * 0.85, 800));
        assert.ok(Math.abs(box.width * 9 / 16 - box.height) < 1);
        if (width < 500) await dialog.getByRole("button").click();
        else await page.keyboard.press("Escape");
        await frame.waitFor({ state: "detached" });
        assert.ok(await recording.evaluate((link) => document.activeElement === link));
        assert.equal(playerRequests.length, 1);
        playerRequests.length = 0;
      }
      if (url === origin + "/upgrade/") {
        const versions = page.locator("#common-updates-to-older-code + table tbody td:last-child");
        const singleLine = await versions.evaluateAll((cells) =>
          cells.length > 0 && cells.every((cell) => {
            const range = document.createRange();
            range.selectNodeContents(cell);
            return range.getClientRects().length === 1;
          })
        );
        assert.ok(singleLine, `Expected single-line versions in the Since column at ${width}px`);
      }
    }
  }
  assert.deepEqual(searchRequests, []);
  await page.goto(origin + "/");
  const header = page.locator(".site-nav .site-width");
  for (const width of [1001, 1181, 1241]) {
    await page.setViewportSize({ width, height: 820 });
    await page.evaluate(() => document.fonts.ready);
    assert.ok(await header.evaluate((el) => el.scrollWidth <= el.clientWidth),
      `Navigation exceeds the content width at ${width}px`);
  }
  const install = await page.locator(".install code").textContent();
  assert.equal(install, 'pip install "pybamm[plot,cite]"');
  // Record every argument locally, including any unintended event properties.
  await page.evaluate(() => {
    window.events = [];
    window.plausible = (...args) => window.events.push(args);
    document.addEventListener("click", (event) => {
      if (event.target.closest("a")) event.preventDefault();
    });
  });
  await page.locator("main").getByRole("link", { name: "Get started", exact: true }).click();
  const notebook = page.locator(".topics a.notebook").first();
  assert.match(await notebook.getAttribute("href"), /^https:\/\/docs\.pybamm\.org\/en\/stable\//);
  await notebook.click();
  await page.getByRole("button", { name: "Play", exact: true }).click();
  await page.getByRole("button", { name: "Pause" }).click();
  await page.locator("#ask-launch").click();
  await page.waitForFunction(() => window.events.length >= 4);
  await page.keyboard.press("Escape");
  assert.deepEqual(await page.evaluate(() => window.events), [
    ["Get started"], ["Open notebook"], ["Play simulation"], ["Open Ask PyBaMM"],
  ]);

  await page.goto(origin + "/learn/");
  await page.getByText(install, { exact: true }).first().waitFor();
  // Exercise the copy button without touching the developer's clipboard.
  await page.evaluate(() => {
    Object.defineProperty(navigator, "clipboard", {
      value: { writeText: async (text) => { window.copied = text; } },
    });
  });
  const example = page.locator(".highlight").first();
  await example.locator(".copy-code").click();
  assert.equal(await page.evaluate(() => window.copied), await example.locator("pre").textContent());

  await page.goto(origin + "/gsoc/2025/");
  const search = page.locator("#search-button");
  for (const asset of ["pagefind-ui.js", "pagefind.js", "pagefind-entry.json*"]) {
    blockingMetadata = asset === "pagefind-entry.json*";
    const request = "**/pagefind/" + asset;
    await page.route(request, (route) => route.abort(), { times: 1 });
    const failed = page.waitForRequest(request);
    await search.click();
    await failed;
    await page.getByText("Search could not load", { exact: false }).waitFor();
    blockingMetadata = false;
    await page.keyboard.press("Escape");
    await page.waitForSelector("#search-button:focus");
  }
  await search.click();
  const input = page.locator(".pagefind-ui__search-input");
  await page.waitForSelector(".pagefind-ui__search-input:focus");
  await input.fill("conference");
  const result = page.locator('.pagefind-ui__result-link[href="/conference/"]');
  await result.waitFor();
  await page.keyboard.press("Escape");
  await page.waitForSelector(".search-dialog", { state: "hidden" });
  await page.keyboard.press("ControlOrMeta+k");
  await page.waitForSelector(".pagefind-ui__search-input:focus");
  await input.fill("conference");
  await result.click();
  await page.waitForURL(origin + "/conference/");

  await page.setViewportSize({ width: 360, height: 820 });
  const menu = page.locator("#menu-toggle");
  await menu.click();
  await page.locator("#site-links summary").first().click();
  await page.keyboard.press("Escape");
  await page.keyboard.press("Escape");
  assert.equal(await menu.getAttribute("aria-expanded"), "false");
  await page.locator("#ask-launch").click();
  await page.waitForSelector(".ask-standalone:focus");
  await page.keyboard.press("Escape");
  await page.waitForSelector("#ask-panel", { state: "hidden" });

  // The mobile menu must start collapsed even before external scripts arrive.
  await page.route("**/*.js", (route) => route.abort());
  await page.goto(origin + "/");
  const links = page.locator("#site-links");
  assert.ok(await links.isHidden(), "Expanded navigation would push the page down");
  await menu.click();
  assert.ok(await links.isVisible());
  await page.goto(origin + "/training/");
  assert.ok(await page.locator("a.recording").first().isVisible());
  assert.match(await page.locator("a.recording").first().getAttribute("href"), /^https:\/\/www\.youtube\.com\/watch\?v=/);
  assert.equal(await page.locator("main iframe").count(), 0);
  assert.deepEqual(errors, []);
  console.log("Browser layout, simulations, code copying, search, menu and training video checks passed.");
}

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
  try {
    await check(browser);
  } finally {
    await browser.close();
  }
})().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
