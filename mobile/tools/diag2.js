const puppeteer = require("G:/APPS/编程/C++教程/mobile/node_modules/puppeteer-core");
(async () => {
  const browser = await puppeteer.launch({
    executablePath: process.env.CHROME_PATH || "C:/Program Files/Google/Chrome/Application/chrome.exe",
    headless: "new", args: ["--no-sandbox"]
  });
  const page = await browser.newPage();
  page.on("response", r => { if (r.status() >= 400) console.log("[HTTP]", r.status(), r.url().slice(-60)); });
  page.on("console", m => { if (m.type() === "error") console.log("[err]", m.text().slice(0,100)); });
  await page.goto("http://127.0.0.1:18082/", { waitUntil: "networkidle2", timeout: 60000 });
  await new Promise(r => setTimeout(r, 1500));
  const r = await page.evaluate(async () => {
    const resp = await fetch("pyodide/python_stdlib.zip");
    return { status: resp.status, ok: resp.ok, len: (await resp.arrayBuffer()).byteLength };
  });
  console.log("stdlib fetch:", JSON.stringify(r));
  // 完整加载 Pyodide 测试
  try {
    const out = await page.evaluate(async () => {
      const py = await window.loadPyodide({ indexURL: "pyodide/" });
      let captured = [];
      py.setStdout({ batched: s => captured.push(s) });
      py.runPython('print("hello from pyodide")\nprint(1+1)');
      return captured.join("\n");
    });
    console.log("PYODIDE RUN:", out);
  } catch (e) {
    console.log("LOAD FAIL:", String(e).slice(0, 200));
  }
  await browser.close();
})();