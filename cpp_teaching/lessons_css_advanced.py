# -*- coding: utf-8 -*-
# CSS 进阶课程

lessons_css_advanced = [
    {
        "id": 10,
        "name": '响应式与容器查询',
        "phase": '第3阶段：现代CSS工程',
        "steps": [
            {
                "concept": '响应式布局：\n\n  @media (min-width: 768px) { ... }\n  @media (prefers-color-scheme: dark) { ... }\n\n容器查询（现代方案）：\n  .card-wrap { container-type: inline-size; }\n  @container (min-width: 400px) { .card { flex-direction: row; } }\n\n逻辑属性：margin-inline、padding-block',
                "example": '<style>\n  .card-wrap { container-type: inline-size; }\n  .card { display: flex; flex-direction: column; }\n  @container (min-width: 400px) {\n    .card { flex-direction: row; }\n  }\n  @media (prefers-color-scheme: dark) {\n    body { background: #111; color: #eee; }\n  }\n</style>\n<div class="card-wrap"><div class="card">内容</div></div>\n',
                "exercise": {
                    "description": '用 @media 让 .box 在宽度 >=768px 时内边距为 24px，否则 12px。',
                    "template": '<style>\n  .box { padding: 12px; }\n  \n</style>\n<div class="box"></div>\n',
                    "sample_input": '',
                    "sample_output": '',
                    "required": ['@media', 'padding'],
                },
            },
        ],
    },
    {
        "id": 11,
        "name": '架构与工程化',
        "phase": '第3阶段：现代CSS工程',
        "steps": [
            {
                "concept": '大型项目 CSS 工程化：\n\n  BEM 命名：block__element--modifier\n    .card__title--large\n\n  预处理器 Sass/SCSS：变量、嵌套、mixin、@extend\n    $primary: #1976d2;\n    .btn { &:hover { } }\n\n  CSS Modules、Tailwind 原子类、CSS-in-JS\n  构建工具：PostCSS、Autoprefixer、cssnano',
                "example": '<style>\n  /* BEM 风格 */\n  .card { border: 1px solid #ddd; }\n  .card__title { font-weight: 700; }\n  .card__title--large { font-size: 1.4rem; }\n  .card--highlight { background: #fffde7; }\n</style>\n<div class="card card--highlight">\n  <h3 class="card__title card__title--large">标题</h3>\n</div>\n',
                "exercise": {
                    "description": '按 BEM 命名：块 .menu，元素 __item，修饰符 --active。写出对应的 CSS 类选择器。',
                    "template": '<style>\n  \n</style>\n',
                    "sample_input": '',
                    "sample_output": '',
                    "required": ['.menu', '.menu__item', '.menu__item--active'],
                },
            },
        ],
    },
]

PHASES_CSS_ADVANCED = ['第3阶段：现代CSS工程']
