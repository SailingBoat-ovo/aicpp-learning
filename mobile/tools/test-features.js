const puppeteer = require("G:/APPS/编程/C++教程/mobile/node_modules/puppeteer-core");
(async () => {
  const browser = await puppeteer.launch({
    executablePath: process.env.CHROME_PATH || "C:/Program Files/Google/Chrome/Application/chrome.exe",
    headless: "new", args: ["--no-sandbox", "--wasm"]
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 390, height: 844, isMobile: true });
  const errors = [];
  page.on("pageerror", e => errors.push("PAGEERROR: " + e.message));

  await page.goto("http://127.0.0.1:18081/", { waitUntil: "networkidle2", timeout: 60000 });
  await new Promise(r => setTimeout(r, 1200));

  // ============ 1. Python + Pyodide 真实执行 ============
  console.log("=== [1] Pyodide 执行 Python ===");
  // 打开 python 第0课
  await page.evaluate(async () => {
    App.state.lang = "python";
    App.state.course = null;
    App.go("lessons");
  });
  await new Promise(r => setTimeout(r, 1500));
  const pyFirst = await page.evaluate(() => {
    App.openLesson ? null : null;
    // 直接调内部：通过点击第一个 lesson-item
    document.querySelector(".lesson-item").click();
    return document.querySelector(".appbar__title").textContent;
  });
  await new Promise(r => setTimeout(r, 800));
  // 填入正确代码并检查（第0课 print("小明")）
  await page.evaluate(() => {
    document.querySelector("#code-editor").value = 'print("小明")';
    document.querySelector("#btn-check").click();
  });
  // Pyodide 首次加载需要时间
  let pyResult = null;
  for (let i = 0; i < 40; i++) {
    await new Promise(r => setTimeout(r, 1000));
    pyResult = await page.evaluate(() => {
      const r = document.querySelector(".result");
      return r ? r.textContent : null;
    });
    if (pyResult && !pyResult.includes("启动内置")) break;
  }
  console.log("Python 执行结果:", pyResult);

  // ============ 2. 无编译器模式（C++ 为例）============
  console.log("=== [2] 我没编译器模式 ===");
  await page.evaluate(() => {
    App.state.lang = "cpp";
    App.state.course = null;
    App.go("lessons");
  });
  await new Promise(r => setTimeout(r, 1200));
  await page.evaluate(() => document.querySelector(".lesson-item").click());
  await new Promise(r => setTimeout(r, 600));
  const hasToggle = await page.evaluate(() => !!document.querySelector("#btn-nocompiler"));
  console.log("无编译器按钮存在:", hasToggle);
  // 点击切换
  await page.evaluate(() => document.querySelector("#btn-nocompiler").click());
  await new Promise(r => setTimeout(r, 500));
  const afterToggle = await page.evaluate(() => ({
    pasteAreaGone: !document.querySelector("#output-editor"),
    toggleText: document.querySelector("#btn-nocompiler").textContent,
    editorValue: document.querySelector("#code-editor").value.slice(0, 50)
  }));
  console.log("切换后:", JSON.stringify(afterToggle));
  // 写入正确代码：第0课 输出"小明" -> cout << "小明";
  await page.evaluate(() => {
    document.querySelector("#code-editor").value =
      '#include <iostream>\nusing namespace std;\nint main() { cout << "小明"; return 0; }';
    document.querySelector("#btn-check").click();
  });
  await new Promise(r => setTimeout(r, 800));
  const cppResult = await page.evaluate(() =>
    (document.querySelector(".result") || {}).textContent || "(无结果)");
  console.log("C++ 特征判定结果:", cppResult.slice(0, 80));

  // ============ 3. 多语言任务 ============
  console.log("=== [3] 多语言任务 ===");
  // 找一节有 multilang_task 的课（python 第2课"输入"相关）
  const ml = await page.evaluate(() => {
    // 重新进入 python 课程列表
    App.state.lang = "python"; App.state.course = null;
    // 直接调用内部渲染不了 private fn，改从课程 JSON 检查
    return fetch("/data/python.json").then(r => r.json()).then(d => {
      const withTask = d.lessons.filter(l => l.multilang_task);
      return { count: withTask.length, sample: withTask[0] ? {
        lesson: withTask[0].name,
        task: withTask[0].multilang_task.task,
        langs: Object.keys(withTask[0].multilang_task.codes)
      } : null };
    });
  });
  console.log("多语言任务统计:", JSON.stringify(ml, null, 2));

  console.log("=== ERRORS ===", errors.length ? errors.join("\n") : "none");
  await browser.close();
})().catch(e => { console.error("FATAL", e); process.exit(1); });