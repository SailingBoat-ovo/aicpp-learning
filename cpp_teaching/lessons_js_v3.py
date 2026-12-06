# -*- coding: utf-8 -*-
# JavaScript v3 课程

lessons_js_v3 = [
    {
        "id": 30,
        "name": 'ES6+ 现代特性',
        "phase": '第8阶段：现代JS与工程化',
        "steps": [
            {
                "concept": 'ES6+ 重要特性：\n\n  解构赋值、展开运算符\n  模板字符串\n  默认参数、剩余参数\n  箭头函数\n  class\n  模块 import/export\n  可选链 ?. 与 空值合并 ??\n  Promise / async\n\n  ES2023+：Array.findLast、Object.groupBy、structuredClone',
                "example": 'const arr = [1, 2, 3];\nconst [a, ...rest] = arr;\nconsole.log(a, rest);\nconst obj = { x: 1, y: 2 };\nconst { x, ...others } = obj;\nconsole.log(x, others);\nconst merged = { ...obj, z: 3 };\nconsole.log(merged);',
                "exercise": {
                    "description": '用解构和展开：从 [10,20,30] 取出首元素和剩余部分并输出。',
                    "template": 'const arr = [10, 20, 30];\nconsole.log();\n',
                    "sample_input": '',
                    "sample_output": '10 [ 20, 30 ]',
                },
            },
        ],
    },
    {
        "id": 31,
        "name": 'TypeScript 入门',
        "phase": '第8阶段：现代JS与工程化',
        "steps": [
            {
                "concept": 'TypeScript 是 JS 的超集，增加静态类型。\n\n  let n: number = 1;\n  let s: string = "a";\n  let b: boolean = true;\n  let arr: number[] = [1, 2];\n\n  interface User { name: string; age?: number; }\n  function f(x: number): string { return "" + x; }\n\n  type A = string | number;   联合类型\n  type B = { x: number };     类型别名',
                "example": '// TypeScript 示例（需 tsc 编译）\ninterface User {\n  name: string;\n  age?: number;\n}\n\nfunction greet(u: User): string {\n  return "你好, " + u.name;\n}\n\nconst u: User = { name: "小明" };\nconsole.log(greet(u));',
                "exercise": {
                    "description": '定义 interface Point { x: number; y: number }，编写函数计算两点距离。\n\n🖥 本题需要在TypeScript 环境（npx tsc 编译）中运行，程序内只做代码提交记录；请在本地验证效果。',
                    "template": 'interface Point { x: number; y: number; }\n\nfunction dist(a: Point, b: Point): number {\n  \n}\n',
                    "sample_input": '',
                    "sample_output": '',
                    "manual": True,
                },
            },
        ],
    },
    {
        "id": 32,
        "name": '测试与调试',
        "phase": '第9阶段：测试与调试',
        "steps": [
            {
                "concept": '前端/Node 测试：\n\n  Jest / Vitest：\n    test("名称", () => { expect(1+1).toBe(2); });\n\n  Node 断言：\n    const assert = require("assert");\n    assert.strictEqual(a, b);\n\n调试：console.table / console.time / debugger 语句 / Chrome DevTools',
                "example": 'const assert = require("assert");\n\nfunction add(a, b) { return a + b; }\n\nassert.strictEqual(add(1, 2), 3);\nassert.strictEqual(add(0, 0), 0);\nconsole.log("全部测试通过");\n\nconsole.time("循环");\nfor (let i = 0; i < 1e5; i++) {}\nconsole.timeEnd("循环");',
                "exercise": {
                    "description": '用 assert 断言 add(2,3) 等于 5，通过后输出 "ok"。',
                    "template": 'const assert = require("assert");\nfunction add(a,b){return a+b;}\n\n',
                    "sample_input": '',
                    "sample_output": 'ok',
                },
            },
        ],
    },
]

PHASES_JS_V3 = ['第8阶段：现代JS与工程化', '第9阶段：测试与调试']
