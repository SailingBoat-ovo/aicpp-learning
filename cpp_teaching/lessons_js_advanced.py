# -*- coding: utf-8 -*-
# JavaScript 进阶课程

lessons_js_advanced = [
    {
        "id": 20,
        "name": 'DOM 操作',
        "phase": '第6阶段：浏览器与Web开发',
        "steps": [
            {
                "concept": 'DOM 是文档对象模型，JS 通过它操作页面。\n\n  document.getElementById("id")\n  document.querySelector(".cls")    // 选择器\n  document.querySelectorAll("li")   // 返回 NodeList\n\n  el.textContent = "文本";\n  el.innerHTML = "<b>HTML</b>";\n  el.style.color = "red";\n  el.classList.add("active");\n  el.setAttribute("data-x", 1);',
                "example": '// 浏览器环境示例\nconst box = document.querySelector("#box");\nif (box) {\n  box.textContent = "Hello DOM";\n  box.style.color = "red";\n  box.classList.add("active");\n  const items = document.querySelectorAll("li");\n  console.log(items.length);\n} else {\n  console.log("未找到元素");\n}',
                "exercise": {
                    "description": '（浏览器题）用 querySelector 取得 #title 元素并修改其文本为 "新标题"。\n\n🖥 本题需要在浏览器（可在开发者工具的控制台里试）中运行，程序内只做代码提交记录；请在本地验证效果。',
                    "template": '// 浏览器中运行\nconst title = document.querySelector("#title");\n\n',
                    "sample_input": '',
                    "sample_output": '',
                    "manual": True,
                },
            },
        ],
    },
    {
        "id": 21,
        "name": '事件处理',
        "phase": '第6阶段：浏览器与Web开发',
        "steps": [
            {
                "concept": '事件监听：\n\n  el.addEventListener("click", (e) => { ... });\n\n常见事件：click、input、change、submit、keydown、mouseover、load\n\n  e.preventDefault()  阻止默认行为（如表单提交）\n  e.target           实际触发元素\n\n事件冒泡与捕获，可用 stopPropagation() 阻止冒泡。',
                "example": '// 浏览器环境示例\nconst btn = document.querySelector("#btn");\nif (btn) {\n  btn.addEventListener("click", (e) => {\n    console.log("按钮被点击", e.target.id);\n  });\n}\ndocument.addEventListener("keydown", (e) => {\n  console.log("按键:" + e.key);\n});',
                "exercise": {
                    "description": '（浏览器题）给 #btn 绑定 click 事件，点击时输出 "clicked"。\n\n🖥 本题需要在浏览器中运行，程序内只做代码提交记录；请在本地验证效果。',
                    "template": '// 浏览器中运行\nconst btn = document.querySelector("#btn");\n\n',
                    "sample_input": '',
                    "sample_output": '',
                    "manual": True,
                },
            },
        ],
    },
    {
        "id": 22,
        "name": 'fetch 与网络请求',
        "phase": '第6阶段：浏览器与Web开发',
        "steps": [
            {
                "concept": 'fetch 发起 HTTP 请求，返回 Promise：\n\n  fetch(url)\n      .then(r => r.json())\n      .then(data => console.log(data))\n      .catch(e => console.error(e));\n\n  // async 写法\n  const r = await fetch(url, {\n      method: "POST",\n      headers: { "Content-Type": "application/json" },\n      body: JSON.stringify({ a: 1 })\n  });\n  const data = await r.json();\n\n注意检查 r.ok 与状态码。',
                "example": 'async function getUser(id) {\n  try {\n    const r = await fetch("https://jsonplaceholder.typicode.com/users/" + id);\n    if (!r.ok) throw new Error("HTTP " + r.status);\n    const u = await r.json();\n    console.log(u.name);\n  } catch (e) {\n    console.log("请求失败:" + e.message);\n  }\n}\ngetUser(1);',
                "exercise": {
                    "description": '用 fetch 请求一个 URL 并解析 JSON，输出其中一个字段。\n\n🖥 本题需要在浏览器或 Node.js 18+（需联网）中运行，程序内只做代码提交记录；请在本地验证效果。',
                    "template": 'async function load() {\n  \n}\n',
                    "sample_input": '',
                    "sample_output": '',
                    "manual": True,
                },
            },
        ],
    },
    {
        "id": 23,
        "name": '本地存储与Canvas',
        "phase": '第6阶段：浏览器与Web开发',
        "steps": [
            {
                "concept": '本地存储：\n\n  localStorage.setItem("k", "v");\n  localStorage.getItem("k");\n  localStorage.removeItem("k");\n  sessionStorage  // 会话级\n\nCanvas 绘图：\n  const ctx = canvas.getContext("2d");\n  ctx.fillRect(x, y, w, h);\n  ctx.beginPath(); ctx.arc(...); ctx.fill();',
                "example": '// 浏览器环境示例\nlocalStorage.setItem("theme", "dark");\nconsole.log(localStorage.getItem("theme"));\n\nconst canvas = document.querySelector("canvas");\nif (canvas) {\n  const ctx = canvas.getContext("2d");\n  ctx.fillStyle = "blue";\n  ctx.fillRect(10, 10, 100, 50);\n}',
                "exercise": {
                    "description": '（浏览器题）用 localStorage 存一个键值对并读出来输出。\n\n🖥 本题需要在浏览器中运行，程序内只做代码提交记录；请在本地验证效果。',
                    "template": 'localStorage.setItem("name", "小明");\nconsole.log();\n',
                    "sample_input": '',
                    "sample_output": '',
                    "manual": True,
                },
            },
        ],
    },
    {
        "id": 24,
        "name": 'Node.js 文件与模块',
        "phase": '第7阶段：Node.js 与服务端',
        "steps": [
            {
                "concept": 'Node 内置模块：\n\n  const fs = require("fs");\n  fs.readFileSync("a.txt", "utf8");\n  fs.writeFileSync("b.txt", "内容");\n\n  const path = require("path");\n  path.join(__dirname, "a.txt");\n\n  const os = require("os");\n  os.platform();\n\nESM：import fs from "fs";',
                "example": 'const fs = require("fs");\nconst path = require("path");\nconst p = path.join(process.cwd(), "_demo.txt");\nfs.writeFileSync(p, "第一行\\n第二行", "utf8");\nconst text = fs.readFileSync(p, "utf8");\nconsole.log(text.split("\\n").length);\nconsole.log(text.split("\\n")[0]);\nfs.unlinkSync(p);',
                "exercise": {
                    "description": "用 fs 把两行文本写入临时文件，再读回来，输出行数。\n\n输出：2\n\n提示：require('os').tmpdir() 获取临时目录；readFileSync(...).trim().split('\\n').length",
                    "template": 'const fs = require("fs");\nconst p = "_tmp.txt";\n\n',
                    "sample_input": '',
                    "sample_output": '2',
                },
            },
        ],
    },
    {
        "id": 25,
        "name": '异步编程进阶',
        "phase": '第7阶段：Node.js 与服务端',
        "steps": [
            {
                "concept": '事件循环与任务队列：\n\n  宏任务：setTimeout、setInterval、I/O\n  微任务：Promise.then、queueMicrotask\n\n  执行顺序：同步 -> 微任务 -> 宏任务\n\n  并发控制：Promise.all、for await...of',
                "example": 'console.log("1");\nsetTimeout(() => console.log("4"), 0);\nPromise.resolve().then(() => console.log("3"));\nconsole.log("2");',
                "exercise": {
                    "description": '分析输出顺序：console.log("1")、Promise.then(输出3)、setTimeout(输出4)、console.log("2")。',
                    "template": 'console.log("1");\n\n',
                    "sample_input": '',
                    "sample_output": '1\n2\n3\n4',
                },
            },
        ],
    },
]

PHASES_JS_ADVANCED = ['第6阶段：浏览器与Web开发', '第7阶段：Node.js 与服务端']
