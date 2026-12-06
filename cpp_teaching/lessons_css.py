# -*- coding: utf-8 -*-
# CSS 基础课程

lessons_css = [
    {
        "id": 0,
        "name": 'CSS 基础与选择器',
        "phase": '第1阶段：CSS基础',
        "steps": [
            {
                "concept": 'CSS（层叠样式表）控制网页外观。\n\n语法：\n  选择器 { 属性: 值; }\n\n选择器优先级（从高到低）：\n  !important > 内联 style > ID > 类/伪类/属性 > 标签 > 通配\n\n  计算：ID 100 分、类 10 分、标签 1 分\n\n常用选择器：\n  p  .cls  #id  *  a:hover  input[type=text]  div > p  h1 + p',
                "example": '<style>\n  p { color: #333; line-height: 1.6; }\n  .highlight { background: #ff0; }\n  #main { max-width: 800px; margin: 0 auto; }\n  a:hover { text-decoration: underline; }\n  input[type="text"] { border: 1px solid #ccc; }\n</style>\n<div id="main">\n  <p class="highlight">高亮段落</p>\n  <input type="text">\n</div>\n',
                "exercise": {
                    "description": '写样式：p 文字颜色为蓝色，.box 有 1px 灰色边框。',
                    "template": '<style>\n  p {\n    \n  }\n  .box {\n    \n  }\n</style>\n<p>蓝色</p>\n<div class="box"></div>\n',
                    "sample_input": '',
                    "sample_output": '',
                    "required": ['p', '.box', 'color', 'border'],
                },
            },
        ],
    },
    {
        "id": 1,
        "name": '颜色、字体与文本',
        "phase": '第1阶段：CSS基础',
        "steps": [
            {
                "concept": '颜色表示：\n\n  #ff0000 / #f00\n  rgb(255, 0, 0) / rgba(255,0,0,.5)\n  hsl(0, 100%, 50%)\n  red / transparent / currentColor\n\n字体：\n  font-family: "Microsoft YaHei", sans-serif;\n  font-size: 16px / 1rem / 1.2em;\n  font-weight: 400 / 700;  font-style: italic;\n\n文本：text-align、text-decoration、line-height、letter-spacing',
                "example": '<style>\n  body {\n    font-family: "Microsoft YaHei", sans-serif;\n    font-size: 16px;\n    color: #333;\n    line-height: 1.8;\n  }\n  .title {\n    font-size: 1.8rem;\n    font-weight: 700;\n    color: rgb(21, 101, 192);\n    letter-spacing: 2px;\n  }\n  .muted { color: rgba(0, 0, 0, .5); }\n</style>\n<h1 class="title">标题</h1>\n<p class="muted">次要文字</p>\n',
                "exercise": {
                    "description": '设置 .title：字号 2rem、加粗、颜色 #0d47a1。',
                    "template": '<style>\n  .title {\n    \n  }\n</style>\n<h1 class="title">标题</h1>\n',
                    "sample_input": '',
                    "sample_output": '',
                    "required": ['.title', 'font-size', 'font-weight', 'color'],
                },
            },
        ],
    },
    {
        "id": 2,
        "name": '背景、边框与阴影',
        "phase": '第1阶段：CSS基础',
        "steps": [
            {
                "concept": '背景：\n\n  background-color / background-image\n  background: url(a.jpg) no-repeat center / cover;\n  linear-gradient(to right, #fff, #000)\n\n边框：\n  border: 1px solid #ccc;\n  border-radius: 8px;\n  border-top: 2px dashed red;\n\n阴影：\n  box-shadow: 0 2px 8px rgba(0,0,0,.15);\n  text-shadow: 1px 1px 2px #999;',
                "example": '<style>\n  .card {\n    background: linear-gradient(135deg, #e3f2fd, #bbdefb);\n    border: 1px solid #90caf9;\n    border-radius: 12px;\n    box-shadow: 0 4px 12px rgba(0, 0, 0, .12);\n    padding: 20px;\n  }\n  .btn {\n    background: #1976d2;\n    color: #fff;\n    border: none;\n    border-radius: 6px;\n    padding: 8px 16px;\n    transition: background .2s;\n  }\n  .btn:hover { background: #1565c0; }\n</style>\n<div class="card">卡片</div>\n<button class="btn">按钮</button>\n',
                "exercise": {
                    "description": '给 .card 设置圆角 10px、1px 实线边框、轻微阴影。',
                    "template": '<style>\n  .card {\n    \n  }\n</style>\n<div class="card"></div>\n',
                    "sample_input": '',
                    "sample_output": '',
                    "required": ['.card', 'border-radius', 'box-shadow'],
                },
            },
        ],
    },
    {
        "id": 3,
        "name": '定位与层叠',
        "phase": '第2阶段：布局与动画',
        "steps": [
            {
                "concept": 'position 定位：\n\n  static    默认（不定位）\n  relative  相对自身原位置偏移\n  absolute  相对最近的定位祖先\n  fixed     相对视口固定\n  sticky    滚动到阈值后固定\n\n  top / right / bottom / left\n  z-index 控制层叠顺序\n\n  子元素 absolute 需要父元素 relative。',
                "example": '<style>\n  .wrap {\n    position: relative;\n    height: 120px;\n    background: #f5f5f5;\n  }\n  .badge {\n    position: absolute;\n    top: 8px;\n    right: 8px;\n    background: red;\n    color: #fff;\n    padding: 2px 8px;\n    border-radius: 10px;\n    z-index: 2;\n  }\n  .fixed-top {\n    position: fixed;\n    top: 0;\n    left: 0;\n    width: 100%;\n  }\n</style>\n<div class="wrap">\n  <span class="badge">新</span>\n</div>\n',
                "exercise": {
                    "description": '让 .badge 绝对定位到父容器右上角，父容器为相对定位。',
                    "template": '<style>\n  .wrap {\n    \n  }\n  .badge {\n    \n  }\n</style>\n<div class="wrap"><span class="badge">新</span></div>\n',
                    "sample_input": '',
                    "sample_output": '',
                    "required": ['position: relative', 'position: absolute'],
                },
            },
        ],
    },
    {
        "id": 4,
        "name": '过渡与动画',
        "phase": '第2阶段：布局与动画',
        "steps": [
            {
                "concept": '过渡 transition：\n\n  transition: property duration timing-function delay;\n  transition: all .3s ease-in-out;\n\n变换 transform：\n  translate(x, y)  scale(k)  rotate(deg)  skew()\n\n关键帧动画：\n  @keyframes fade {\n    from { opacity: 0; }\n    to   { opacity: 1; }\n  }\n  .box { animation: fade .5s ease forwards; }',
                "example": '<style>\n  .btn {\n    background: #1976d2;\n    color: #fff;\n    padding: 8px 18px;\n    border: none;\n    transition: transform .2s, background .2s;\n  }\n  .btn:hover {\n    transform: translateY(-2px) scale(1.03);\n    background: #1565c0;\n  }\n  @keyframes fadeIn {\n    from { opacity: 0; transform: translateY(10px); }\n    to   { opacity: 1; transform: translateY(0); }\n  }\n  .fade { animation: fadeIn .6s ease forwards; }\n</style>\n<button class="btn">悬停</button>\n<div class="fade">淡入</div>\n',
                "exercise": {
                    "description": '给 .btn 加过渡：hover 时背景变深、上移 2px。',
                    "template": '<style>\n  .btn {\n    \n  }\n  .btn:hover {\n    \n  }\n</style>\n<button class="btn">按钮</button>\n',
                    "sample_input": '',
                    "sample_output": '',
                    "required": ['transition', ':hover', 'transform'],
                },
            },
        ],
    },
    {
        "id": 5,
        "name": 'CSS 变量与现代特性',
        "phase": '第2阶段：布局与动画',
        "steps": [
            {
                "concept": 'CSS 自定义属性（变量）：\n\n  :root {\n    --primary: #1976d2;\n    --radius: 8px;\n  }\n  .btn {\n    background: var(--primary);\n    border-radius: var(--radius);\n  }\n\n现代选择器：:is() :where() :has()\n  .card:has(img) { padding: 0; }\n\n  aspect-ratio、gap、object-fit、backdrop-filter',
                "example": '<style>\n  :root {\n    --primary: #1976d2;\n    --radius: 8px;\n    --space: 12px;\n  }\n  .btn {\n    background: var(--primary);\n    border-radius: var(--radius);\n    padding: var(--space);\n    color: #fff;\n    border: none;\n  }\n  .card:has(img) {\n    padding: 0;\n    overflow: hidden;\n  }\n</style>\n<button class="btn">按钮</button>\n',
                "exercise": {
                    "description": '用 :root 定义 --main-color 为红色，在 .box 中用 var() 应用。',
                    "template": '<style>\n  :root {\n    \n  }\n  .box {\n    \n  }\n</style>\n<div class="box"></div>\n',
                    "sample_input": '',
                    "sample_output": '',
                    "required": [':root', '--', 'var('],
                },
            },
        ],
    },
]

PHASES_CSS = ['第1阶段：CSS基础', '第2阶段：布局与动画']
