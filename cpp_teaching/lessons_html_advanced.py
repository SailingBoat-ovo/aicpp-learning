# -*- coding: utf-8 -*-
# HTML 进阶课程

lessons_html_advanced = [
    {
        "id": 20,
        "name": 'Flexbox 弹性布局',
        "phase": '第4阶段：布局与响应式',
        "steps": [
            {
                "concept": 'Flexbox 是现代布局首选：\n\n  .container {\n    display: flex;\n    flex-direction: row | column;\n    justify-content: flex-start | center | space-between;\n    align-items: stretch | center | flex-end;\n    gap: 10px;\n    flex-wrap: wrap;\n  }\n\n  子元素：flex: 1;  order;  align-self',
                "example": '<style>\n  .row {\n    display: flex;\n    justify-content: space-between;\n    align-items: center;\n    gap: 10px;\n  }\n  .card {\n    flex: 1;\n    padding: 12px;\n    background: #eef;\n    border-radius: 6px;\n  }\n</style>\n<div class="row">\n  <div class="card">A</div>\n  <div class="card">B</div>\n  <div class="card">C</div>\n</div>\n',
                "exercise": {
                    "description": '用 flex 做一个三栏等宽布局，容器两端对齐，栏间距 10px。',
                    "template": '<style>\n  .row {\n    \n  }\n  .card {\n    flex: 1;\n  }\n</style>\n<div class="row">\n  <div class="card">A</div>\n  <div class="card">B</div>\n  <div class="card">C</div>\n</div>\n',
                    "sample_input": '',
                    "sample_output": '',
                    "required": ['display: flex', 'justify-content', 'gap'],
                },
            },
        ],
    },
    {
        "id": 21,
        "name": 'Grid 网格布局',
        "phase": '第4阶段：布局与响应式',
        "steps": [
            {
                "concept": 'CSS Grid 二维布局：\n\n  .grid {\n    display: grid;\n    grid-template-columns: 1fr 1fr 1fr;   /* 三列 */\n    grid-template-columns: repeat(3, 1fr);\n    gap: 10px;\n  }\n\n  .item { grid-column: span 2; }\n  grid-template-rows / grid-area / auto-fit+minmax 响应式',
                "example": '<style>\n  .grid {\n    display: grid;\n    grid-template-columns: repeat(3, 1fr);\n    gap: 12px;\n  }\n  .item {\n    background: #dde;\n    padding: 16px;\n    text-align: center;\n  }\n  .wide {\n    grid-column: span 2;\n  }\n</style>\n<div class="grid">\n  <div class="item wide">A</div>\n  <div class="item">B</div>\n  <div class="item">C</div>\n</div>\n',
                "exercise": {
                    "description": '用 grid 做两列布局，间距 8px，其中一个格子跨两列。',
                    "template": '<style>\n  .grid {\n    \n  }\n</style>\n<div class="grid">\n  <div class="item">A</div>\n  <div class="item">B</div>\n</div>\n',
                    "sample_input": '',
                    "sample_output": '',
                    "required": ['display: grid', 'grid-template-columns', 'gap'],
                },
            },
        ],
    },
    {
        "id": 22,
        "name": '响应式与媒体查询',
        "phase": '第4阶段：布局与响应式',
        "steps": [
            {
                "concept": '响应式设计：\n\n  <meta name="viewport" content="width=device-width, initial-scale=1.0">\n\n  @media (max-width: 768px) {\n      .row { flex-direction: column; }\n  }\n\n  移动优先：先写小屏样式，再用 min-width 增强。\n  常用断点：576 / 768 / 992 / 1200px\n  相对单位：%、rem、em、vw、vh、clamp()',
                "example": '<style>\n  .row { display: flex; gap: 12px; }\n  @media (max-width: 600px) {\n    .row { flex-direction: column; }\n  }\n  html { font-size: 16px; }\n  .title { font-size: clamp(1.2rem, 3vw, 2rem); }\n</style>\n<div class="row">\n  <div>1</div><div>2</div>\n</div>\n',
                "exercise": {
                    "description": '写媒体查询：屏幕宽度小于 600px 时让 .row 变为纵向排列。',
                    "template": '<style>\n  .row { display: flex; }\n  \n</style>\n',
                    "sample_input": '',
                    "sample_output": '',
                    "required": ['@media', 'flex-direction'],
                },
            },
        ],
    },
]

PHASES_HTML_ADVANCED = ['第4阶段：布局与响应式']
