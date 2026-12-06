# -*- coding: utf-8 -*-
"""路径工具：兼容源码运行与 PyInstaller 打包运行。

- 源码运行时：数据文件保存在项目目录。
- PyInstaller onefile：__file__ 在临时解压目录，数据写那里会在退出后丢失。
  因此用 DSH_APP_DIR（若设置）或系统用户数据目录来保存可写数据文件。
"""

import os
import sys

def app_base_dir():
    """代码库根目录（课程等只读资源文件所在目录）。"""
    if getattr(sys, "frozen", False):
        # PyInstaller：资源随后面 --add-data 打包，需用 _MEIPASS
        if hasattr(sys, "_MEIPASS"):
            return sys._MEIPASS
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def writable_dir():
    """可写数据目录，用于 progress.json 等运行期数据。"""
    env = os.environ.get("DSH_APP_DIR")
    if env and os.path.isdir(env):
        return env
    if getattr(sys, "frozen", False):
        # 一文件夹打包：exe 所在目录通常可写
        exe_dir = os.path.dirname(os.path.abspath(sys.executable))
        try:
            test_f = os.path.join(exe_dir, ".write_test")
            with open(test_f, "w") as f:
                f.write("x")
            os.remove(test_f)
            return exe_dir
        except Exception:
            pass
        # 退回用户数据目录
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
        d = os.path.join(base, "AICppPythonLearning")
        os.makedirs(d, exist_ok=True)
        return d
    return os.path.dirname(os.path.abspath(__file__))


def data_file(name):
    return os.path.join(writable_dir(), name)


def resolve(name):
    """优先可写目录，其次代码库目录（用于只读初始数据）。"""
    w = data_file(name)
    if os.path.exists(w):
        return w
    src = os.path.join(app_base_dir(), name)
    if os.path.exists(src):
        return src
    return w