# -*- coding: utf-8 -*-
# HTML 基础课程（含 CSS 入门）

lessons_html = [
    {
        "id": 0,
        "name": 'HTML 文档结构',
        "phase": '第1阶段：HTML基础',
        "steps": [
            {
                "concept": 'HTML 是网页的骨架。标准文档结构：\n\n  <!DOCTYPE html>\n  <html lang="zh-CN">\n  <head>\n      <meta charset="UTF-8">\n      <title>页面标题</title>\n  </head>\n  <body>\n      <h1>标题</h1>\n      <p>段落</p>\n  </body>\n  </html>\n\n  <!DOCTYPE html> 声明 HTML5\n  <head> 元信息（不显示）\n  <body> 可见内容',
                "example": '<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n    <meta charset="UTF-8">\n    <title>我的第一个网页</title>\n</head>\n<body>\n    <h1>欢迎</h1>\n    <p>这是一个段落。</p>\n</body>\n</html>',
                "exercise": {
                    "description": '写一个完整 HTML5 页面，包含 doctype、html、head（含 charset 和 title）、body（含 h1）。',
                    "template": '<!DOCTYPE html>\n<html>\n<head>\n    \n</head>\n<body>\n    \n</body>\n</html>',
                    "sample_input": '',
                    "sample_output": '',
                    "required": ['<!DOCTYPE html>', '<html>', '<head>', '<title>', '<body>', '<h1>'],
                },
            },
        ],
    },
    {
        "id": 1,
        "name": '标题、段落与文本',
        "phase": '第1阶段：HTML基础',
        "steps": [
            {
                "concept": '常用文本标签：\n\n  <h1> ~ <h6>     标题（1最大）\n  <p>             段落\n  <br>            换行（自闭合）\n  <hr>            水平线\n  <strong>        加粗（强调）\n  <em>            斜体（强调）\n  <span>          行内容器\n  <div>           块级容器\n  <blockquote>    引用\n  <code>          代码\n  <pre>           预格式化',
                "example": '<h1>主标题</h1>\n<h2>副标题</h2>\n<p>这是一段文字，包含 <strong>加粗</strong> 和 <em>斜体</em>。</p>\n<p>第一行<br>第二行</p>\n<hr>\n<div>块级容器</div>\n',
                "exercise": {
                    "description": '写一个 h1 标题、一个 p 段落（内含 strong）、一条 hr 水平线。',
                    "template": '<h1></h1>\n\n<hr>\n',
                    "sample_input": '',
                    "sample_output": '',
                    "required": ['<h1>', '<p>', '<strong>', '<hr>'],
                },
            },
        ],
    },
    {
        "id": 2,
        "name": '链接、图片与列表',
        "phase": '第1阶段：HTML基础',
        "steps": [
            {
                "concept": '链接与媒体：\n\n  <a href="https://example.com" target="_blank">链接</a>\n  <img src="a.jpg" alt="描述" width="200">\n\n列表：\n  <ul><li>无序项</li></ul>\n  <ol><li>有序项</li></ol>\n  <dl><dt>术语</dt><dd>解释</dd></dl>',
                "example": '<h2>导航</h2>\n<ul>\n    <li><a href="/home">首页</a></li>\n    <li><a href="/about">关于</a></li>\n</ul>\n<img src="pic.jpg" alt="示例图片" width="200">\n<ol>\n    <li>第一步</li>\n    <li>第二步</li>\n</ol>\n',
                "exercise": {
                    "description": '创建无序列表（含 2 个 li，每个 li 内有 a 链接）和一个带 alt 的 img。',
                    "template": '<ul>\n    \n</ul>\n\n',
                    "sample_input": '',
                    "sample_output": '',
                    "required": ['<ul>', '<li>', '<a', '<img', 'alt='],
                },
            },
        ],
    },
    {
        "id": 3,
        "name": '表格',
        "phase": '第1阶段：HTML基础',
        "steps": [
            {
                "concept": '表格结构：\n\n  <table>\n    <thead>\n      <tr><th>姓名</th><th>年龄</th></tr>\n    </thead>\n    <tbody>\n      <tr><td>小明</td><td>18</td></tr>\n    </tbody>\n  </table>\n\n  <caption> 表格标题\n  colspan / rowspan 合并单元格\n  <tfoot> 表脚',
                "example": '<table border="1">\n    <caption>学生名单</caption>\n    <thead>\n        <tr><th>姓名</th><th>年龄</th></tr>\n    </thead>\n    <tbody>\n        <tr><td>小明</td><td>18</td></tr>\n        <tr><td>小红</td><td>19</td></tr>\n    </tbody>\n</table>\n',
                "exercise": {
                    "description": '创建一个表格：caption 为"成绩"，表头有"科目"和"分数"，数据行一行。',
                    "template": '<table>\n    \n</table>\n',
                    "sample_input": '',
                    "sample_output": '',
                    "required": ['<table>', '<caption>', '<thead>', '<th>', '<tbody>', '<td>'],
                },
            },
        ],
    },
    {
        "id": 4,
        "name": '表单',
        "phase": '第2阶段：表单与语义化',
        "steps": [
            {
                "concept": '表单是用户输入的入口：\n\n  <form action="/submit" method="post">\n    <label for="name">姓名</label>\n    <input type="text" id="name" name="name" required>\n    <input type="email" name="email">\n    <input type="password" name="pwd">\n    <input type="checkbox"> <input type="radio">\n    <textarea name="msg"></textarea>\n    <select name="city"><option>北京</option></select>\n    <button type="submit">提交</button>\n  </form>',
                "example": '<form action="/submit" method="post">\n    <label for="username">用户名</label>\n    <input type="text" id="username" name="username" required>\n    <label for="email">邮箱</label>\n    <input type="email" id="email" name="email">\n    <textarea name="bio" rows="3"></textarea>\n    <select name="city">\n        <option>北京</option>\n        <option>上海</option>\n    </select>\n    <button type="submit">提交</button>\n</form>\n',
                "exercise": {
                    "description": '创建表单：含 form、label、text 输入框（required）、email 输入框、提交按钮。',
                    "template": '<form action="/submit" method="post">\n    \n</form>\n',
                    "sample_input": '',
                    "sample_output": '',
                    "required": ['<form', '<label', 'type="text"', 'required', 'type="email"', '<button'],
                },
            },
        ],
    },
    {
        "id": 5,
        "name": '语义化标签',
        "phase": '第2阶段：表单与语义化',
        "steps": [
            {
                "concept": 'HTML5 语义化标签（利于 SEO 与可读性）：\n\n  <header>   页头\n  <nav>      导航\n  <main>     主内容\n  <article>  独立文章\n  <section>  区块\n  <aside>    侧边栏\n  <footer>   页脚\n  <figure>   图文\n  <figcaption> 图注\n  <time>     时间\n\n优先用语义标签替代无意义的 div。',
                "example": '<header>\n    <h1>我的博客</h1>\n    <nav><a href="/">首页</a></nav>\n</header>\n<main>\n    <article>\n        <h2>文章标题</h2>\n        <p>正文内容</p>\n        <time datetime="2024-01-01">2024-01-01</time>\n    </article>\n</main>\n<footer>\n    <p>版权所有</p>\n</footer>\n',
                "exercise": {
                    "description": '用语义标签搭建页面骨架：header、nav、main、article、footer。',
                    "template": '<header></header>\n<nav></nav>\n<main>\n    <article></article>\n</main>\n<footer></footer>\n',
                    "sample_input": '',
                    "sample_output": '',
                    "required": ['<header>', '<nav>', '<main>', '<article>', '<footer>'],
                },
            },
        ],
    },
    {
        "id": 6,
        "name": 'CSS 引入与选择器',
        "phase": '第3阶段：CSS基础',
        "steps": [
            {
                "concept": 'CSS 三种引入方式：\n\n  1. 内联：<p style="color:red">\n  2. 内部：<style> p { color: red; } </style>\n  3. 外部：<link rel="stylesheet" href="style.css">\n\n选择器：\n  p { }            标签\n  .cls { }         类\n  #id { }          ID\n  * { }            通配\n  a:hover { }      伪类\n  div > p { }      子代\n  h1, h2 { }       分组',
                "example": '<style>\n  p { color: #333; }\n  .highlight { background: yellow; }\n  #title { font-size: 24px; }\n  a:hover { color: red; }\n</style>\n<h1 id="title">标题</h1>\n<p class="highlight">高亮段落</p>\n',
                "exercise": {
                    "description": '写 style 标签：让 p 文字为红色，.box 有边框。',
                    "template": '<style>\n  \n</style>\n<p>红色文字</p>\n<div class="box"></div>\n',
                    "sample_input": '',
                    "sample_output": '',
                    "required": ['<style>', 'p', '.box'],
                },
            },
        ],
    },
    {
        "id": 7,
        "name": '盒模型与尺寸',
        "phase": '第3阶段：CSS基础',
        "steps": [
            {
                "concept": '盒模型（Box Model）：\n\n  width / height    内容尺寸\n  padding           内边距\n  border            边框\n  margin            外边距\n\n  box-sizing: border-box;  // 让 width 包含 padding+border（推荐）\n\n  display: block / inline / inline-block / none\n  overflow: hidden / auto / scroll',
                "example": '<style>\n  .box {\n    width: 200px;\n    height: 100px;\n    padding: 10px;\n    border: 2px solid #333;\n    margin: 20px;\n    box-sizing: border-box;\n    background: #eef;\n  }\n</style>\n<div class="box">盒模型</div>\n',
                "exercise": {
                    "description": '写一个 .box：宽 100px、高 50px、内边距 10px、边框 1px solid black。',
                    "template": '<style>\n  .box {\n    \n  }\n</style>\n<div class="box"></div>\n',
                    "sample_input": '',
                    "sample_output": '',
                    "required": ['.box', 'width', 'height', 'padding', 'border'],
                },
            },
        ],
    },
]

PHASES_HTML = ['第1阶段：HTML基础', '第2阶段：表单与语义化', '第3阶段：CSS基础']
