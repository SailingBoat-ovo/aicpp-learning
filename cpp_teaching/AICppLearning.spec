# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['app.py'],
    pathex=[],
    binaries=[],
    datas=[('icon.jpg', '.')],
    hiddenimports=['PIL.Image', 'PIL.ImageTk', 'lessons_cpp', 'lessons_cpp_advanced', 'lessons_cpp_v3', 'lessons_python', 'lessons_python_advanced', 'lessons_python_v3', 'lessons_csharp', 'lessons_csharp_advanced', 'lessons_csharp_v3', 'lessons_java', 'lessons_java_advanced', 'lessons_java_v3', 'lessons_js', 'lessons_js_advanced', 'lessons_js_v3', 'lessons_go', 'lessons_go_advanced', 'lessons_go_v3', 'lessons_php', 'lessons_php_advanced', 'lessons_php_v3', 'lessons_html', 'lessons_html_advanced', 'lessons_css', 'lessons_css_advanced', 'languages', 'ai_tutor', 'ai_plans', 'chat_panel', 'code_editor', 'md_render', 'checker', 'progress', 'i18n', 'app_paths'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['openai'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='AICppLearning',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='AICppLearning',
)
