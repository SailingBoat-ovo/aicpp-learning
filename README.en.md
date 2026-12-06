# AI Programming Tutor · Nine Languages

[简体中文](README.md) | **English**

A beginner-friendly programming course that comes in two editions: a **desktop app** (Python + Tkinter) and an **Android app** (Capacitor).
It covers 9 languages: C++, Python, C#, Java, JavaScript, Go, PHP, HTML and CSS. There are more than 200 lessons.
Each lesson has an explanation, example code and an auto-checked exercise. An AI tutor answers questions and **streams** its replies as they are written.

> The course content and the interface are mainly in Chinese. The desktop app can switch its interface to English.

## Features

- **Lessons and exercises**
  - A course tree split into phases, with search and progress stats.
  - Drafts are saved automatically.
  - Each language uses the checking method that suits it:
    - If the toolchain is installed (node, javac, go, g++, php, dotnet), the program is compiled and run. Its output is then compared with the expected output line by line.
    - Python runs inside the app. HTML and CSS get structure checks. If a toolchain is missing, you can paste the output of a run on your own machine.
    - Open exercises (random output, or output that depends on the environment) pass as long as the program runs. Exercises that need a browser or a framework are recorded but not checked.
- **AI tutor**
  - Works with any OpenAI-compatible API: DeepSeek, Kimi, Gemini, local Ollama and others.
  - Replies stream in. You can stop or regenerate an answer, and the model's reasoning can be expanded or collapsed.
  - Answers are rendered as Markdown. Each code block has buttons to copy it or insert it into the editor.
  - The current lesson and your code can optionally be sent as context. The tutor can also write you a study plan.
- **Code editor**: line numbers, syntax highlighting, auto-indent, Ctrl+/ to comment a line, Ctrl+Enter to run.
- **Chinese / English interface** and a study calendar.

## Repository layout

```
cpp_teaching/   Desktop app (Python 3.10+, Tkinter)
mobile/         Android app (Capacitor 8 + WebView; Python runs via Pyodide)
```

## Run the desktop app

```bash
cd cpp_teaching
pip install pillow        # optional, only used for the window icon
python app.py
```

Before using the AI tutor, open **⚙ AI Settings** (**AI设置** in the Chinese interface), add a model and enter its API key. Local Ollama works without a key.
Your settings, chat history and progress are saved in your user data folder, never in the repository.

To build a Windows executable:

```bash
pip install pyinstaller
pyinstaller AICppLearning.spec
```

## Build the Android app

The full guide is in [mobile/README.md](mobile/README.md) (Chinese). In short:

```bash
cd mobile
npm install
npm run sync              # copy www/ into the Android project
cd android && gradlew.bat assembleDebug
```

Requirements: JDK 17+, the Android SDK (platform 36) and Node.js 18+.

## License

[MIT](LICENSE)
