const puppeteer = require("G:/APPS/编程/C++教程/mobile/node_modules/puppeteer-core");
(async () => {
  const browser = await puppeteer.launch({
    executablePath: process.env.CHROME_PATH || "C:/Program Files/Google/Chrome/Application/chrome.exe",
    headless: "new", args: ["--no-sandbox"]
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 390, height: 844, deviceScaleFactor: 2, isMobile: true });
  const errors = [];
  page.on("pageerror", e => errors.push("PAGEERROR: " + e.message));

  await page.goto("http://127.0.0.1:18080/", { waitUntil: "networkidle2" });
  await new Promise(r => setTimeout(r, 1000));

  // ---- 1. 切换语言到 Python ----
  const chips = await page.$$(".chip");
  await chips[1].click();  // Python
  await new Promise(r => setTimeout(r, 1200));
  let state = await page.evaluate(() => ({
    appbar: document.querySelector(".appbar__title").textContent,
    lessons: document.querySelectorAll(".lesson-item").length,
    active: document.querySelector(".chip--active").textContent
  }));
  console.log("[1] switch to Python:", JSON.stringify(state));

  // ---- 2. 进入第一课 ----
  const first = await page.$(".lesson-item");
  await first.click();
  await new Promise(r => setTimeout(r, 800));
  state = await page.evaluate(() => ({
    appbar: document.querySelector(".appbar__title").textContent,
    hasEditor: !!document.querySelector("#code-editor"),
    editorValue: (document.querySelector("#code-editor") || {}).value,
    hasConcept: !!document.querySelector(".concept"),
    hasExample: !!document.querySelector(".example"),
    stepLabel: (document.querySelector(".stepbar__label") || {}).textContent,
    buttons: Array.from(document.querySelectorAll(".btn")).map(b => b.textContent.trim())
  }));
  console.log("[2] open lesson:", JSON.stringify(state, null, 2));

  // ---- 3. 输入代码并检查（Python 第一课期望输出"小明"）----
  await page.evaluate(() => {
    const ed = document.querySelector("#code-editor");
    ed.value = 'print("小明")';
  });
  await page.click("#btn-check");
  await new Promise(r => setTimeout(r, 800));
  const result = await page.evaluate(() => {
    const r = document.querySelector(".result");
    return { cls: r ? r.className : null, text: r ? r.textContent.slice(0, 120) : null };
  });
  console.log("[3] check result:", JSON.stringify(result));

  // ---- 4. 底部 tab 切换 ----
  await page.click('.tabbar__item[data-route="stats"]');
  await new Promise(r => setTimeout(r, 600));
  const stats = await page.evaluate(() => ({
    appbar: document.querySelector(".appbar__title").textContent,
    nums: Array.from(document.querySelectorAll(".stat-card__num")).map(n => n.textContent)
  }));
  console.log("[4] stats tab:", JSON.stringify(stats));

  await page.click('.tabbar__item[data-route="settings"]');
  await new Promise(r => setTimeout(r, 600));
  const settings = await page.evaluate(() => ({
    appbar: document.querySelector(".appbar__title").textContent,
    inputs: Array.from(document.querySelectorAll(".input")).length,
    switches: Array.from(document.querySelectorAll('input[type="checkbox"]')).length
  }));
  console.log("[5] settings tab:", JSON.stringify(settings));

  console.log("=== ERRORS ===", errors.length ? errors.join("\n") : "none");
  await page.screenshot({ path: "G:/APPS/编程/C++教程/mobile/docs/shot-settings.png" });
  await browser.close();
})().catch(e => { console.error("FATAL", e); process.exit(1); });