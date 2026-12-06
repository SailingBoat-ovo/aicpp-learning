const puppeteer = require("G:/APPS/编程/C++教程/mobile/node_modules/puppeteer-core");
(async () => {
  const browser = await puppeteer.launch({
    executablePath: process.env.CHROME_PATH || "C:/Program Files/Google/Chrome/Application/chrome.exe",
    headless: "new", args: ["--no-sandbox"]
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 390, height: 844, isMobile: true });
  const errors = [];
  page.on("pageerror", e => errors.push("PAGEERROR: " + e.message));
  page.on("console", m => { if (m.type()==="error") errors.push("CONSOLE: " + m.text().slice(0,150)); });

  await page.goto("http://127.0.0.1:18081/", { waitUntil: "networkidle2", timeout: 60000 });
  await new Promise(r => setTimeout(r, 2000));
  console.log("loadPyodide:", await page.evaluate(() => typeof window.loadPyodide));

  await page.evaluate(() => {
    App.state.lang = "python"; App.state.course = null; App.go("lessons");
  });
  await new Promise(r => setTimeout(r, 1500));
  await page.evaluate(() => document.querySelector(".lesson-item").click());
  await new Promise(r => setTimeout(r, 700));
  await page.evaluate(() => {
    document.querySelector("#code-editor").value = 'print("小明")';
    document.querySelector("#btn-check").click();
  });
  let pyResult = null;
  for (let i = 0; i < 50; i++) {
    await new Promise(r => setTimeout(r, 1000));
    pyResult = await page.evaluate(() => {
      const r = document.querySelector(".result");
      return r ? r.textContent : null;
    });
    if (pyResult && !pyResult.includes("启动")) break;
  }
  console.log("Pyodide 最终结果:", pyResult);

  // 再测一次带 stdin 的
  console.log("ERRORS:", errors.length ? errors.join("\n").slice(0,300) : "none");
  await browser.close();
})().catch(e => { console.error("FATAL", e); process.exit(1); });