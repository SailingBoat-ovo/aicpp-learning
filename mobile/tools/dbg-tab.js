const puppeteer = require("G:/APPS/编程/C++教程/mobile/node_modules/puppeteer-core");
(async () => {
  const b = await puppeteer.launch({executablePath:process.env.CHROME_PATH || "C:/Program Files/Google/Chrome/Application/chrome.exe", headless:"new", args:["--no-sandbox"]});
  const p = await b.newPage();
  await p.goto("http://127.0.0.1:18080/", {waitUntil:"networkidle2"});
  await new Promise(r=>setTimeout(r,900));
  const r = await p.evaluate(() => {
    const before = {
      route: App.state.route,
      tabHidden: document.querySelector("#tabbar").classList.contains("hidden")
    };
    // 直接进 lesson 但 lesson 为 null 会跳回
    App.go("lesson");
    const after = {
      route: App.state.route,
      tabHidden: document.querySelector("#tabbar").classList.contains("hidden"),
      tabClass: document.querySelector("#tabbar").className
    };
    return {before, after};
  });
  console.log(JSON.stringify(r, null, 2));
  await b.close();
})();