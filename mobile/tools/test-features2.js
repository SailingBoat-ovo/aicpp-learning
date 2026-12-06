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

  await page.goto("http://127.0.0.1:18081/", { waitUntil: "networkidle2", timeout: 60000 });
  await new Promise(r => setTimeout(r, 1200));

  // 1. Pyodide 可用性
  console.log("loadPyodide 存在:", await page.evaluate(() => typeof loadPyodide));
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
  for (let i = 0; i < 45; i++) {
    await new Promise(r => setTimeout(r, 1000));
    pyResult = await page.evaluate(() => {
      const r = document.querySelector(".result");
      return r ? r.textContent : null;
    });
    if (pyResult && !pyResult.includes("启动")) break;
  }
  console.log("Pyodide 结果:", pyResult);

  // 2. cpp 特征判定
  await page.evaluate(() => {
    App.state.lang = "cpp"; App.state.course = null; App.go("lessons");
  });
  await new Promise(r => setTimeout(r, 1200));
  await page.evaluate(() => document.querySelector(".lesson-item").click());
  await new Promise(r => setTimeout(r, 600));
  await page.evaluate(() => document.querySelector("#btn-nocompiler").click());
  await new Promise(r => setTimeout(r, 400));
  await page.evaluate(() => {
    document.querySelector("#code-editor").value =
      '#include <iostream>\nusing namespace std;\nint main() { cout << "小明"; return 0; }';
    document.querySelector("#btn-check").click();
  });
  await new Promise(r => setTimeout(r, 700));
  console.log("cpp 判定:", (await page.evaluate(() =>
    (document.querySelector(".result") || {}).textContent || "无")).slice(0, 70));

  // 3. 多语言任务端到端：完成一课触发
  const mlTest = await page.evaluate(() => {
    App.state.lang = "python"; App.state.course = null;
    return fetch("/data/python.json").then(r => r.json()).then(d => {
      const l = d.lessons.find(x => x.multilang_task);
      return l ? { name: l.name, hasTask: true, q: l.multilang_task.question.slice(0, 40) } : null;
    });
  });
  console.log("多语言任务样例:", JSON.stringify(mlTest));

  console.log("ERRORS:", errors.length ? errors.join("\n") : "none");
  await browser.close();
})().catch(e => { console.error("FATAL", e); process.exit(1); });