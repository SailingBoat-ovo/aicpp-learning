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

  // 学习页时 tabbar 应隐藏
  await page.evaluate(() => App.go("lesson"));
  const tabHidden = await page.evaluate(() =>
    document.querySelector("#tabbar").classList.contains("hidden"));
  console.log("[4a] tabbar hidden in lesson:", tabHidden);

  // 返回课程列表
  await page.evaluate(() => App.go("lessons"));
  await new Promise(r => setTimeout(r, 600));

  // 统计页
  await page.click('.tabbar__item[data-route="stats"]');
  await new Promise(r => setTimeout(r, 700));
  let stats = await page.evaluate(() => ({
    appbar: document.querySelector(".appbar__title").textContent,
    nums: Array.from(document.querySelectorAll(".stat-card__num")).map(n => n.textContent),
    langRows: document.querySelectorAll(".card + .card .progress").length
  }));
  console.log("[4b] stats:", JSON.stringify(stats));

  // 设置页
  await page.click('.tabbar__item[data-route="settings"]');
  await new Promise(r => setTimeout(r, 700));
  const settings = await page.evaluate(() => ({
    appbar: document.querySelector(".appbar__title").textContent,
    inputs: document.querySelectorAll(".input").length,
    checkboxes: document.querySelectorAll('input[type="checkbox"]').length,
    labels: Array.from(document.querySelectorAll(".card__title")).map(x => x.textContent.trim())
  }));
  console.log("[5] settings:", JSON.stringify(settings, null, 2));

  // 测试保存设置
  await page.evaluate(() => {
    document.querySelector("#set-consent").checked = true;
    document.querySelector("#btn-save-settings").click();
  });
  await new Promise(r => setTimeout(r, 700));
  const consent = await page.evaluate(() => {
    const s = JSON.parse(localStorage.getItem("aicpp_settings") || "{}");
    return { adConsent: s.adConsent, adsInit: window.Ads.isInitialized(),
             bannerEl: !!document.querySelector("#ad-banner-slot") };
  });
  console.log("[6] consent saved & ads init:", JSON.stringify(consent));

  // 广告 API 测试
  const adTest = await page.evaluate(async () => {
    const r = {};
    r.provider = Ads.getConfig().provider;
    r.units = Object.keys(Ads.getUnits());
    Ads.showBanner({ position: "bottom" });
    r.bannerShown = !!document.querySelector("#ad-banner-slot");
    r.interstitial = Ads.showInterstitial();
    return r;
  });
  console.log("[7] ads API:", JSON.stringify(adTest));

  console.log("=== ERRORS ===", errors.length ? errors.join("\n") : "none");
  await page.screenshot({ path: "G:/APPS/编程/C++教程/mobile/docs/shot-settings.png" });
  await page.evaluate(() => App.go("lessons"));
  await new Promise(r => setTimeout(r, 800));
  await page.screenshot({ path: "G:/APPS/编程/C++教程/mobile/docs/shot-lessons.png" });
  await browser.close();
})().catch(e => { console.error("FATAL", e); process.exit(1); });