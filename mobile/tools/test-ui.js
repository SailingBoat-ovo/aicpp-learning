const puppeteer = require("G:/APPS/编程/C++教程/mobile/node_modules/puppeteer-core");
const CHROME = process.env.CHROME_PATH || "C:/Program Files/Google/Chrome/Application/chrome.exe";

(async () => {
  const browser = await puppeteer.launch({
    executablePath: CHROME,
    headless: "new",
    args: ["--no-sandbox", "--disable-dev-shm-usage"]
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 390, height: 844, deviceScaleFactor: 2, isMobile: true });

  const errors = [];
  page.on("console", m => { if (m.type() === "error") errors.push("CONSOLE: " + m.text()); });
  page.on("pageerror", e => errors.push("PAGEERROR: " + e.message));

  await page.goto("http://127.0.0.1:18080/", { waitUntil: "networkidle2", timeout: 30000 });
  await new Promise(r => setTimeout(r, 1500));

  const info = await page.evaluate(() => {
    return {
      title: document.title,
      appbar: (document.querySelector(".appbar__title") || {}).textContent,
      chips: Array.from(document.querySelectorAll(".chip")).map(c => c.textContent),
      activeChip: (document.querySelector(".chip--active") || {}).textContent,
      lessonCount: document.querySelectorAll(".lesson-item").length,
      phases: document.querySelectorAll(".phase").length,
      progressText: (document.querySelector(".card__meta") || {}).textContent,
      hasAds: typeof window.Ads !== "undefined",
      adsProvider: window.Ads ? window.Ads.getConfig().provider : null,
      tabs: Array.from(document.querySelectorAll(".tabbar__item")).map(t => t.textContent.trim())
    };
  });

  console.log("=== PAGE STATE ===");
  console.log(JSON.stringify(info, null, 2));
  console.log("=== ERRORS ===");
  console.log(errors.length ? errors.join("\n") : "none");

  await page.screenshot({ path: "G:/APPS/编程/C++教程/mobile/docs/shot-home.png" });
  console.log("screenshot saved");

  await browser.close();
})().catch(e => { console.error("FATAL", e); process.exit(1); });