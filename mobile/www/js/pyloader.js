// Pyodide ESM 加载器
import { loadPyodide } from '../pyodide/pyodide.mjs';
window.loadPyodide = loadPyodide;
window.dispatchEvent(new Event('pyodide-ready'));
