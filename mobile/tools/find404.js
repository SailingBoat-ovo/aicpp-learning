const puppeteer = require("G:/APPS/编程/C++教程/mobile/node_modules/puppeteer-core");
(async () => {
  const browser = await puppeteer.launch({
    executablePath: process.env.CHROME_PATH || "C:/Program Files/Google/Chrome/Application/chrome.exe",
    headless: "new", args: ["--no-sandbox"]
  });
  const page = await browser.newPage();
  page.on("requestfailed", r => console.log("FAILED:", r.url(), r.failure().errorText));
  page.on("response", r => { if (r.status() >= 400) console.log("HTTP", r.status(), r.url()); });
  await page.goto("http://127.0.0.1:18080/", { waitUntil: "networkidle2" });
  await new Promise(r => setTimeout(r, 1200));
  await browser.close();
})();