const puppeteer = require("G:/APPS/编程/C++教程/mobile/node_modules/puppeteer-core");
(async () => {
  const browser = await puppeteer.launch({
    executablePath: process.env.CHROME_PATH || "C:/Program Files/Google/Chrome/Application/chrome.exe",
    headless: false,
    args: ["--no-sandbox", "--window-size=400,700", "--window-position=3000,3000"]
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 390, height: 844, isMobile: true });
  page.on("response", r => { if (r.status() >= 400 || r.status() === 204)
    console.log("[HTTP]", r.status(), r.url().slice(-55)); });
  await page.goto("http://127.0.0.1:18082/", { waitUntil: "networkidle2", timeout: 60000 });
  await new Promise(r => setTimeout(r, 1500));
  const r = await page.evaluate(async () => {
    const resp = await fetch("pyodide/python_stdlib.zip");
    return { status: resp.status, len: (await resp.arrayBuffer()).byteLength };
  });
  console.log("stdlib fetch:", JSON.stringify(r));
  try {
    const out = await page.evaluate(async () => {
      const py = await window.loadPyodide({ indexURL: "pyodide/" });
      let captured = [];
      py.setStdout({ batched: s => captured.push(s) });
      py.runPython('print("hello from android")\nfor i in range(3): print(i*7)');
      return captured.join("\n");
    });
    console.log("PYODIDE RUN:", JSON.stringify(out));
  } catch (e) {
    console.log("FAIL:", String(e).slice(0, 150));
  }
  await browser.close();
})();