const puppeteer = require("G:/APPS/编程/C++教程/mobile/node_modules/puppeteer-core");
(async () => {
  const browser = await puppeteer.launch({
    executablePath: process.env.CHROME_PATH || "C:/Program Files/Google/Chrome/Application/chrome.exe",
    headless: "new", args: ["--no-sandbox"]
  });
  const page = await browser.newPage();
  // 打印所有请求头
  page.on("request", r => {
    if (r.url().includes("stdlib")) {
      console.log("[REQ]", r.method(), r.url().slice(-45));
      console.log("  headers:", JSON.stringify(r.headers()).slice(0, 300));
    }
  });
  page.on("response", r => {
    if (r.url().includes("stdlib")) console.log("[RESP]", r.status(), r.url().slice(-45));
  });
  await page.goto("http://127.0.0.1:18082/", { waitUntil: "networkidle2", timeout: 60000 });
  await new Promise(r => setTimeout(r, 1000));
  const r = await page.evaluate(async () => {
    const resp = await fetch("pyodide/python_stdlib.zip");
    const text = await resp.text();
    return { status: resp.status, type: resp.type, len: text.length };
  });
  console.log("fetch result:", JSON.stringify(r));
  await browser.close();
})();