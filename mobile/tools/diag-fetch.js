const puppeteer = require("G:/APPS/编程/C++教程/mobile/node_modules/puppeteer-core");
(async () => {
  const browser = await puppeteer.launch({
    executablePath: process.env.CHROME_PATH || "C:/Program Files/Google/Chrome/Application/chrome.exe",
    headless: "new", args: ["--no-sandbox"]
  });
  const page = await browser.newPage();
  // 记录所有网络请求与失败
  page.on("requestfailed", r => console.log("[FAILED]", r.url().slice(-60), r.failure().errorText));
  page.on("response", r => { if (r.status() >= 400) console.log("[HTTP]", r.status(), r.url().slice(-60)); });
  page.on("console", m => { if (m.type() === "error") console.log("[console]", m.text().slice(0,120)); });
  await page.goto("http://127.0.0.1:18081/", { waitUntil: "networkidle2", timeout: 60000 });
  await new Promise(r => setTimeout(r, 1500));
  // 手动 fetch stdlib 看状态
  const r = await page.evaluate(async () => {
    const resp = await fetch("pyodide/python_stdlib.zip");
    return { status: resp.status, ok: resp.ok, len: (await resp.arrayBuffer()).byteLength };
  });
  console.log("stdlib fetch:", JSON.stringify(r));
  await browser.close();
})();