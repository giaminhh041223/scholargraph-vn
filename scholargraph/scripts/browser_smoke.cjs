// Run against a local ScholarGraph server with Playwright and Microsoft Edge.
const assert = require("node:assert/strict");
const { chromium } = require("playwright");

async function main() {
  const origin = process.argv[2] || "http://127.0.0.1:8000";
  const browser = await chromium.launch({ channel: "msedge", headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 1280, height: 840 } });
    page.setDefaultTimeout(180000);
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));

    await page.goto(origin);
    await page.locator("#q").fill("diabetes");
    await page.locator("#title-filter").fill("diabet");
    await page.locator("#top_k").fill("2");
    await page.getByRole("button", { name: "Tìm kiếm" }).click();
    const titles = page.locator("#results h3");
    await titles.first().waitFor();
    assert.equal(await titles.count(), 2);
    assert((await titles.allTextContents()).every(text => text.toLowerCase().includes("diabet")));
    await page.locator("#results a").first().click();
    await page.locator("#detail:visible #related .card").first().waitFor();
    assert.equal(await page.locator("#related .card").count(), 5);

    await page.setViewportSize({ width: 375, height: 812 });
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await page.locator("#title-filter").fill("zzxqvnevermatches");
    await page.getByRole("button", { name: "Tìm kiếm" }).click();
    await page.waitForFunction(() => document.querySelector("#status").textContent.includes("Không có kết quả"));
    assert(await page.locator("#detail").isHidden());
    await page.locator("#link-public-search").click();
    await page.locator("#public-search-form").waitFor();
    await page.goBack();
    await page.locator('a[href="/graph"]').click();
    await page.locator("#graph-svg").waitFor({ state: "attached" });
    assert.deepEqual(errors, []);
    console.log("PASS desktop/mobile: filtered search, details, recommendations, empty state and navigation");
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
