# AI 编程学习助手 · 九语言

**简体中文** | [English](README.en.md)

一套面向初学者的编程入门教程：**桌面版**（Python + Tkinter）与 **Android 移动端**（Capacitor）。
内置 C++ / Python / C# / Java / JavaScript / Go / PHP / HTML / CSS 共 9 门语言、200 余节课，
每节课包含知识讲解、示例代码与可自动判题的练习，并配有支持**流式输出**的 AI 助教。

## 功能

- **课程与练习**：阶段化课程树、搜索、进度统计、草稿自动保存；按语言自动选择检查方式：
  - 本机有工具链时直接编译运行并逐行对比输出（node / javac / go / g++ / php / dotnet）
  - Python 内置运行；HTML / CSS 结构检查；无工具链时可粘贴本地运行结果
  - 开放题（输出随机/因环境而异）只要能运行即通过；依赖浏览器/框架的题仅做记录
- **AI 助教**（OpenAI 兼容接口，DeepSeek / Kimi / Gemini / 本地 Ollama 等）
  - 流式输出、随时停止、重新生成、思考过程折叠显示
  - Markdown 渲染，代码块一键复制 / 插入编辑器
  - 可附带当前课程与代码作为上下文；AI 生成学习规划
- **代码编辑器**：行号、语法高亮、自动缩进、Ctrl+/ 注释、Ctrl+Enter 运行
- **中英文界面切换**、学习日历

## 目录

```
cpp_teaching/   桌面版（Python 3.10+，Tkinter）
mobile/         Android 移动端（Capacitor 8 + WebView，Pyodide 运行 Python）
```

## 桌面版运行

```bash
cd cpp_teaching
pip install pillow        # 可选：用于显示图标
python app.py
```

首次使用 AI 助教时，在「AI设置」中添加模型并填写 API Key（本地 Ollama 无需 Key）。
配置、聊天记录和学习进度保存在本机用户数据目录，不会写入仓库。

打包为 exe：

```bash
pip install pyinstaller
pyinstaller AICppLearning.spec
```

## 移动端构建

见 [mobile/README.md](mobile/README.md)。简要步骤：

```bash
cd mobile
npm install
npm run sync              # 把 www/ 同步到 Android 工程
cd android && gradlew.bat assembleDebug
```

## 许可证

[MIT](LICENSE)
