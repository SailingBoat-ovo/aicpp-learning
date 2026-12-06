const puppeteer = require("G:/APPS/编程/C++教程/mobile/node_modules/puppeteer-core");
(async () => {
  const browser = await puppeteer.launch({
    executablePath: process.env.CHROME_PATH || "C:/Program Files/Google/Chrome/Application/chrome.exe",
    headless: "new", args: ["--no-sandbox"]
  });
  const page = await browser.newPage();
  page.on("console", m => console.log("[console]", m.type(), m.text().slice(0, 200)));
  page.on("pageerror", e => console.log("[pageerror]", e.message.slice(0, 200)));
  await page.goto("http://127.0.0.1:18081/", { waitUntil: "networkidle2", timeout: 60000 });
  await new Promise(r => setTimeout(r, 2000));
  try {
    const r = await page.evaluate(async () => {
      const py = await window.loadPyodide({ indexURL: "pyodide/" });
      const out = py.runPython('print("hello from pyodide")');
      return "OK: " + out;
    });
    console.log("RESULT:", r);
  } catch (e) {
    console.log("LOAD FAIL:", e.message.slice(0, 300));
  }
  await browser.close();
})();