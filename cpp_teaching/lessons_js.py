# -*- coding: utf-8 -*-
# JavaScript 基础课程

lessons_js = [
    {
        "id": 0,
        "name": '第一个JavaScript程序',
        "phase": '第1阶段：JS基础入门',
        "steps": [
            {
                "concept": 'JavaScript 是网页的脚本语言，也可用 Node.js 运行在服务端。\n\n输出方式：\n  console.log()    控制台输出（Node 与浏览器通用）\n  alert()          浏览器弹窗\n  document.write() 写入页面\n\nNode 运行：node main.js',
                "example": 'console.log("Hello, World!");\nconsole.log("你好", "JavaScript");',
                "exercise": {
                    "description": '输出 Hello, World!',
                    "template": 'console.log();\n',
                    "sample_input": '',
                    "sample_output": 'Hello, World!',
                },
            },
            {
                "concept": '变量声明：\n\n  let  x = 1;    // 块级作用域，可重新赋值\n  const y = 2;   // 常量，不可重新赋值\n  var  z = 3;    // 函数作用域（旧写法，避免使用）\n\n命名：小驼峰 camelCase，区分大小写。',
                "example": 'let name = "小明";\nconst age = 18;\nname = "小红";\nconsole.log(name);\nconsole.log(age);',
                "exercise": {
                    "description": '声明 let 变量 city 为 "北京"，并输出。',
                    "template": 'let city = ;\nconsole.log(city);\n',
                    "sample_input": '',
                    "sample_output": '北京',
                },
            },
        ],
    },
    {
        "id": 1,
        "name": '数据类型与转换',
        "phase": '第1阶段：JS基础入门',
        "steps": [
            {
                "concept": 'JavaScript 数据类型：\n\n  原始类型：number、string、boolean、null、undefined、symbol、bigint\n  引用类型：object（数组、函数、普通对象都是 object）\n\ntypeof 运算符查看类型。\n注意：JS 是动态类型语言，变量类型可变。',
                "example": 'let a = 42;\nlet b = 3.14;\nlet c = "文本";\nlet d = true;\nlet e = null;\nlet f;\nconsole.log(typeof a);\nconsole.log(typeof c);\nconsole.log(typeof d);\nconsole.log(typeof f);\nconsole.log(typeof e);',
                "exercise": {
                    "description": '依次输出 42、"hi"、true 的类型。',
                    "template": 'console.log(typeof );',
                    "sample_input": '',
                    "sample_output": 'number\nstring\nboolean',
                },
            },
            {
                "concept": '类型转换：\n\n  显式：Number("123")、String(123)、Boolean(0)\n  隐式："1" + 2 => "12"，"3" * "4" => 12\n  parseInt / parseFloat 解析数字前缀\n\n  判断 NaN：Number.isNaN(x)',
                "example": 'console.log(Number("123"));\nconsole.log("1" + 2);\nconsole.log("3" * "4");\nconsole.log(parseInt("42px"));\nconsole.log(Number.isNaN(NaN));',
                "exercise": {
                    "description": '把字符串 "3.14" 转换为数字并乘以 2 输出。',
                    "template": 'const s = "3.14";\nconsole.log();\n',
                    "sample_input": '',
                    "sample_output": '6.28',
                },
            },
        ],
    },
    {
        "id": 2,
        "name": '运算符与字符串',
        "phase": '第1阶段：JS基础入门',
        "steps": [
            {
                "concept": '运算符：\n\n  算术 + - * / % **\n  比较 == 松散相等（会类型转换）、=== 严格相等（推荐）\n  逻辑 && || !\n  空值合并 ??\n  可选链 ?.\n\n  三元：cond ? a : b',
                "example": 'console.log(1 == "1");\nconsole.log(1 === "1");\nconsole.log(null ?? "默认值");\nconst user = { name: "小明" };\nconsole.log(user?.name);\nconsole.log(user?.address?.city);',
                "exercise": {
                    "description": '输出 0 和 "0" 的严格相等结果。',
                    "template": 'console.log();\n',
                    "sample_input": '',
                    "sample_output": 'false',
                },
            },
            {
                "concept": '字符串模板与常用方法：\n\n  模板字符串：`你好 ${name}`\n  length、toUpperCase()、toLowerCase()\n  trim()、includes()、indexOf()\n  slice(a,b)、split()、replace()、repeat()\n  padStart / padEnd',
                "example": 'const name = "小明";\nconst age = 18;\nconsole.log(`我叫${name}，今年${age}岁`);\nconsole.log("abc".toUpperCase());\nconsole.log(" a b ".trim());\nconsole.log("a,b,c".split(","));\nconsole.log("5".padStart(3, "0"));\nconsole.log("hello".slice(1, 3));',
                "exercise": {
                    "description": '用模板字符串输出 "1 + 2 = 3"。',
                    "template": 'const a = 1, b = 2;\nconsole.log();\n',
                    "sample_input": '',
                    "sample_output": '1 + 2 = 3',
                },
            },
        ],
    },
    {
        "id": 3,
        "name": '条件与循环',
        "phase": '第2阶段：控制流程',
        "steps": [
            {
                "concept": '条件语句：\n\n  if (cond) { } else if (cond) { } else { }\n\n  switch (x) {\n      case 1: ...; break;\n      default: ...;\n  }\n\n  // 假值：false, 0, "", null, undefined, NaN',
                "example": 'const score = 85;\nif (score >= 90) {\n  console.log("优秀");\n} else if (score >= 60) {\n  console.log("及格");\n} else {\n  console.log("不及格");\n}',
                "exercise": {
                    "description": '判断 85 分：>=90 优秀，>=60 及格，否则不及格。',
                    "template": 'const score = 85;\n',
                    "sample_input": '',
                    "sample_output": '及格',
                },
            },
            {
                "concept": '循环：\n\n  for (let i = 0; i < n; i++) { }\n  while (cond) { }\n  do { } while (cond);\n\n  遍历数组：for (const x of arr) { }\n  遍历对象：for (const k in obj) { }\n\n  arr.forEach(x => { })\n\n  break / continue',
                "example": 'for (let i = 1; i <= 5; i++) {\n  process.stdout.write(i + " ");\n}\nconsole.log();\nconst arr = [3, 1, 4];\nfor (const x of arr) {\n  process.stdout.write(x + " ");\n}\nconsole.log();',
                "exercise": {
                    "description": '用 for 循环输出 1 到 5（空格分隔）。',
                    "template": 'for (let i = 1; i <= 5; i++) {\n  \n}\n',
                    "sample_input": '',
                    "sample_output": '1 2 3 4 5',
                },
            },
        ],
    },
    {
        "id": 4,
        "name": '数组',
        "phase": '第3阶段：数组与对象',
        "steps": [
            {
                "concept": '数组是 JS 最常用的数据结构。\n\n  const a = [1, 2, 3];\n  a.push(4)          末尾添加\n  a.pop()            末尾删除\n  a.unshift(0)       开头添加\n  a.shift()          开头删除\n  a.length           长度\n  a.includes(x)      是否包含\n  a.indexOf(x)       下标\n  a.join("-")        连接成字符串\n  a.slice(1, 3)      截取（不改原数组）\n  a.splice(i, n)     删除/插入（改原数组）',
                "example": 'const a = [1, 2, 3];\na.push(4);\nconsole.log(a);\nconsole.log(a.length);\nconsole.log(a.includes(2));\nconsole.log(a.join("-"));\nconsole.log(a.slice(1, 3));',
                "exercise": {
                    "description": '定义数组 [5, 2, 8]，输出长度和包含 2 的结果。',
                    "template": 'const a = [5, 2, 8];\nconsole.log();\n',
                    "sample_input": '',
                    "sample_output": '3\ntrue',
                },
            },
            {
                "concept": '高阶数组方法（重点）：\n\n  map(x => ...)       映射\n  filter(x => ...)    过滤\n  reduce((acc,x) => .., init)  归约\n  find / findIndex    查找\n  some / every        存在/全部\n  sort((a,b) => a-b)  排序\n  flat()              展平',
                "example": 'const nums = [1, 2, 3, 4, 5];\nconsole.log(nums.map(x => x * 2));\nconsole.log(nums.filter(x => x % 2 === 0));\nconsole.log(nums.reduce((s, x) => s + x, 0));\nconsole.log(nums.some(x => x > 4));\nconst sorted = [...nums].sort((a, b) => b - a);\nconsole.log(sorted);',
                "exercise": {
                    "description": '用 filter 和 map：从 [1,2,3,4,5] 取偶数并平方，输出数组。',
                    "template": 'const nums = [1,2,3,4,5];\nconsole.log();\n',
                    "sample_input": '',
                    "sample_output": '[ 4, 16 ]',
                },
            },
        ],
    },
    {
        "id": 5,
        "name": '对象与JSON',
        "phase": '第3阶段：数组与对象',
        "steps": [
            {
                "concept": '对象是键值对集合。\n\n  const user = { name: "小明", age: 18 };\n  user.name / user["name"]\n  user.email = "a@b.com"   新增\n  delete user.age            删除\n\n  解构：const { name, age } = user;\n  展开：const copy = { ...user, age: 20 };\n\n  Object.keys / values / entries',
                "example": 'const user = { name: "小明", age: 18 };\nconsole.log(user.name);\nconsole.log(Object.keys(user));\nconst { name, age } = user;\nconsole.log(name, age);\nconst copy = { ...user, age: 20 };\nconsole.log(copy.age);\nfor (const [k, v] of Object.entries(user)) {\n  console.log(k + "=" + v);\n}',
                "exercise": {
                    "description": '定义对象 {name:"Tom", age:20}，解构出 name 并输出。',
                    "template": 'const user = { name: "Tom", age: 20 };\nconsole.log();\n',
                    "sample_input": '',
                    "sample_output": 'Tom',
                },
            },
            {
                "concept": 'JSON 序列化与解析：\n\n  JSON.stringify(obj)      对象 -> 字符串\n  JSON.parse(str)          字符串 -> 对象\n\n深拷贝常用：JSON.parse(JSON.stringify(obj)) 或 structuredClone()',
                "example": 'const obj = { name: "小明", tags: ["a", "b"] };\nconst s = JSON.stringify(obj);\nconsole.log(s);\nconst back = JSON.parse(s);\nconsole.log(back.name);\nconsole.log(back.tags[1]);',
                "exercise": {
                    "description": '把对象 {a:1} 转成 JSON 字符串并输出。',
                    "template": 'const o = { a: 1 };\nconsole.log();\n',
                    "sample_input": '',
                    "sample_output": '{"a":1}',
                },
            },
        ],
    },
    {
        "id": 6,
        "name": '函数',
        "phase": '第4阶段：函数与异步',
        "steps": [
            {
                "concept": '三种函数写法：\n\n  function add(a, b) { return a + b; }   声明\n  const add = function(a, b) { ... };    表达式\n  const add = (a, b) => a + b;           箭头函数\n\n  默认参数：function f(x = 1) {}\n  剩余参数：function f(...args) {}\n\n  箭头函数没有自己的 this。',
                "example": 'function add(a, b) {\n  return a + b;\n}\nconst mul = (a, b) => a * b;\nfunction greet(name = "访客", ...rest) {\n  console.log("你好", name, rest);\n}\nconsole.log(add(1, 2));\nconsole.log(mul(3, 4));\ngreet("小明", "额外");',
                "exercise": {
                    "description": '用箭头函数编写 square(n) 返回 n 的平方，输出 square(5)。',
                    "template": 'const square = ;\nconsole.log(square(5));\n',
                    "sample_input": '',
                    "sample_output": '25',
                },
            },
        ],
    },
    {
        "id": 7,
        "name": '作用域与闭包',
        "phase": '第4阶段：函数与异步',
        "steps": [
            {
                "concept": '作用域：\n\n  var   函数作用域\n  let   块级作用域\n  const 块级作用域、不可重新赋值\n\n闭包：函数记住其定义时的词法环境。\n\n  function counter() {\n      let n = 0;\n      return () => ++n;\n  }',
                "example": 'function counter() {\n  let n = 0;\n  return () => ++n;\n}\nconst c = counter();\nconsole.log(c());\nconsole.log(c());\nconsole.log(c());\nfunction createAdder(x) {\n  return (y) => x + y;\n}\nconst add5 = createAdder(5);\nconsole.log(add5(10));',
                "exercise": {
                    "description": '用闭包实现计数器：连续调用两次，输出 1 和 2。',
                    "template": 'function makeCounter() {\n  \n}\nconst c = makeCounter();\nconsole.log(c());\nconsole.log(c());\n',
                    "sample_input": '',
                    "sample_output": '1\n2',
                },
            },
        ],
    },
    {
        "id": 8,
        "name": '异步编程 Promise',
        "phase": '第4阶段：函数与异步',
        "steps": [
            {
                "concept": 'JS 是单线程异步模型。\n\n  回调函数 -> Promise -> async/await\n\n  const p = new Promise((resolve, reject) => {\n      resolve(1);\n  });\n  p.then(v => ...).catch(e => ...).finally(() => ...);\n\n  Promise.all([p1, p2])     全部成功\n  Promise.race([p1, p2])    最先完成\n  Promise.allSettled()      全部结束',
                "example": 'const p = new Promise((resolve) => {\n  setTimeout(() => resolve(42), 10);\n});\np.then(v => {\n  console.log("收到:" + v);\n  return v * 2;\n}).then(v2 => {\n  console.log("翻倍:" + v2);\n});\nconsole.log("同步先执行");',
                "exercise": {
                    "description": '创建一个 Promise，10ms 后 resolve(7)，then 中输出该值。',
                    "template": 'const p = new Promise((resolve) => {\n  \n});\np.then(v => console.log(v));\n',
                    "sample_input": '',
                    "sample_output": '7',
                },
            },
        ],
    },
    {
        "id": 9,
        "name": 'async / await',
        "phase": '第4阶段：函数与异步',
        "steps": [
            {
                "concept": 'async/await 是 Promise 的语法糖：\n\n  async function main() {\n      const v = await somePromise();\n      console.log(v);\n  }\n\n  async 函数总是返回 Promise。\n  错误处理用 try/catch。',
                "example": 'function delay(ms, v) {\n  return new Promise(r => setTimeout(() => r(v), ms));\n}\nasync function main() {\n  const a = await delay(10, "A");\n  const b = await delay(10, "B");\n  console.log(a + b);\n  try {\n    await Promise.reject(new Error("出错了"));\n  } catch (e) {\n    console.log("捕获:" + e.message);\n  }\n}\nmain();',
                "exercise": {
                    "description": '用 async/await：await 一个 resolve(99) 的 Promise 并输出。',
                    "template": 'async function main() {\n  \n}\nmain();\n',
                    "sample_input": '',
                    "sample_output": '99',
                },
            },
        ],
    },
    {
        "id": 10,
        "name": '类与原型',
        "phase": '第5阶段：面向对象',
        "steps": [
            {
                "concept": 'ES6 class 语法：\n\n  class Animal {\n      constructor(name) { this.name = name; }\n      speak() { console.log(this.name); }\n      static create(n) { return new Animal(n); }\n      get label() { return "[" + this.name + "]"; }\n  }\n  class Dog extends Animal {\n      constructor(n) { super(n); }\n      speak() { super.speak(); console.log("汪"); }\n  }\n\nJS 底层是原型链继承。',
                "example": 'class Animal {\n  constructor(name) { this.name = name; }\n  speak() { console.log(this.name + "发出声音"); }\n}\nclass Dog extends Animal {\n  constructor(name) { super(name); }\n  speak() { console.log(this.name + "汪汪叫"); }\n}\nnew Animal("动物").speak();\nnew Dog("旺财").speak();',
                "exercise": {
                    "description": '定义类 Person，有 name 属性和 greet() 输出 "你好,XXX"。',
                    "template": 'class Person {\n  constructor(name) {\n    \n  }\n  greet() {\n    \n  }\n}\nnew Person("小明").greet();\n',
                    "sample_input": '',
                    "sample_output": '你好,小明',
                },
            },
        ],
    },
    {
        "id": 11,
        "name": '模块化与错误处理',
        "phase": '第5阶段：面向对象',
        "steps": [
            {
                "concept": '模块化：\n\n  // math.js\n  export function add(a, b) { return a + b; }\n  export default class Calc {}\n\n  // main.js\n  import Calc, { add } from "./math.js";\n\nNode 中使用 CommonJS：require / module.exports\n\n错误处理：\n  try { } catch (e) { } finally { }\n  throw new Error("消息");',
                "example": 'function divide(a, b) {\n  if (b === 0) throw new Error("除数不能为0");\n  return a / b;\n}\ntry {\n  console.log(divide(10, 2));\n  console.log(divide(1, 0));\n} catch (e) {\n  console.log("错误:" + e.message);\n} finally {\n  console.log("结束");\n}',
                "exercise": {
                    "description": '编写函数 safeDiv(a,b)，b 为 0 时抛出异常，用 try/catch 捕获并输出错误信息。',
                    "template": 'function safeDiv(a, b) {\n  \n}\ntry {\n  safeDiv(1, 0);\n} catch (e) {\n  console.log(e.message);\n}\n',
                    "sample_input": '',
                    "sample_output": '除数不能为0',
                },
            },
        ],
    },
]

PHASES_JS = ['第1阶段：JS基础入门', '第2阶段：控制流程', '第3阶段：数组与对象', '第4阶段：函数与异步', '第5阶段：面向对象']
