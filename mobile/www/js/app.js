/**
 * 主应用逻辑
 * 状态驱动 + 单页路由（hash 简易实现）
 */
(function (global) {
  'use strict';

  // ==================== 存储层 ====================
  var Store = {
    KEY_PREFIX: 'aicpp_',
    get: function (k, def) {
      try {
        var v = localStorage.getItem(this.KEY_PREFIX + k);
        return v === null ? def : JSON.parse(v);
      } catch (e) { return def; }
    },
    set: function (k, v) {
      try { localStorage.setItem(this.KEY_PREFIX + k, JSON.stringify(v)); }
      catch (e) { console.warn('storage full', e); }
    },
    remove: function (k) {
      try { localStorage.removeItem(this.KEY_PREFIX + k); } catch (e) {}
    }
  };

  // ==================== Pyodide 内置 Python 引擎 ====================
  // 懒加载：首次运行 Python 代码时才初始化（wasm 约 9MB，从 APK 资产加载）
  var PyEngine = {
    ready: null,       // Promise
    loading: false,

    isAvailable: function () { return typeof window.loadPyodide === 'function'; },
    waitReady: function () {
      return new Promise(function (resolve, reject) {
        var n = 0;
        var t = setInterval(function () {
          n++;
          if (typeof window.loadPyodide === 'function') { clearInterval(t); resolve(true); }
          else if (n > 60) { clearInterval(t); reject(new Error('加载超时')); }
        }, 500);
      });
    },

    load: function () {
      if (this.ready) return this.ready;
      var self = this;
      return this.waitReady().then(function () { return self._loadOnce(); });
    },

    _loadOnce: function () {
      if (this.ready) return this.ready;
      if (!this.isAvailable()) {
        return Promise.reject(new Error('Pyodide 脚本未加载'));
      }
      this.loading = true;
      var self = this;
      this.ready = loadPyodide({
        indexURL: 'pyodide/',
        stdout: function (s) { self._out.push(s); },
        stderr: function (s) { self._err.push(s); }
      }).then(function (py) {
        self.loading = false;
        return py;
      }).catch(function (e) {
        self.loading = false;
        throw e;
      });
      return this.ready;
    },

    _out: [],
    _err: [],

    run: function (code, stdinText) {
      var self = this;
      this._out = [];
      this._err = [];
      return this.load().then(function (py) {
        // 重定向内置 input()
        if (stdinText) {
          py.globals.set('__stdin_buf', stdinText);
          py.runPython(
            'import io, sys\n' +
            'sys.stdin = io.StringIO(__stdin_buf)\n'
          );
        } else {
          py.runPython('import io, sys\nsys.stdin = io.StringIO("")\n');
        }
        try {
          py.runPython(code);
        } catch (e) {
          var msg = String(e && e.message || e);
          throw new Error(msg);
        }
        return { out: self._out.join('\n'), err: self._err.join('\n') };
      });
    }
  };
  // ==================== 全局状态 ====================
  var S = {
    lang: 'python',
    manifest: null,
    course: null,        // 当前语言课程数据
    lesson: null,        // 当前课程
    stepIdx: 0,
    route: 'home',
    settings: null,
    done: {},            // { "lang:id": true }
    noCompilerMode: false,  // 我没编译器模式
    lastPos: {}          // { lang: {lessonId, stepIdx} }
  };

  // ==================== 工具函数 ====================
  function $(sel, root) { return (root || document).querySelector(sel); }
  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html !== undefined) e.innerHTML = html;
    return e;
  }
  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;')
      .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function toast(msg, ms) {
    var old = $('.toast');
    if (old) old.remove();
    var t = el('div', 'toast', esc(msg));
    document.body.appendChild(t);
    setTimeout(function () { t.remove(); }, ms || 2000);
  }

  // ==================== 设置默认值 ====================
  var DEFAULT_SETTINGS = {
    fontSize: 13,
    adConsent: false,
    personalizedAds: true,
    forChildren: false,
    aiApiKey: '',
    aiApiUrl: 'https://api.deepseek.com',
    aiModel: 'deepseek-chat'
  };

  function loadSettings() {
    S.settings = Object.assign({}, DEFAULT_SETTINGS, Store.get('settings', {}));
    return S.settings;
  }
  function saveSettings() { Store.set('settings', S.settings); }

  // ==================== 进度 ====================
  function loadProgress() {
    S.done = Store.get('done', {});
    S.lastPos = Store.get('lastPos', {});
  }
  function saveProgress() {
    Store.set('done', S.done);
    Store.set('lastPos', S.lastPos);
  }
  function lessonKey(lid) { return S.lang + ':' + lid; }
  function isDone(lid) { return !!S.done[lessonKey(lid)]; }
  function markDone(lid) {
    S.done[lessonKey(lid)] = Date.now();
    saveProgress();
  }
  function doneCount() {
    var n = 0;
    for (var k in S.done) { if (k.indexOf(S.lang + ':') === 0) n++; }
    return n;
  }

  // ==================== 加载课程 ====================
  function loadCourse(lang, cb) {
    if (S.course && S.lang === lang) { cb(null, S.course); return; }
    var entry = (S.manifest.languages || []).filter(function (x) { return x.id === lang; })[0];
    if (!entry) { cb(new Error('语言不存在')); return; }
    fetch(entry.file)
      .then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return r.json();
      })
      .then(function (data) {
        S.lang = lang;
        S.course = data;
        Store.set('lang', lang);
        cb(null, data);
      })
      .catch(function (e) { cb(e); });
  }

  // ==================== 渲染：顶栏 ====================
  function renderAppBar(title, opts) {
    opts = opts || {};
    var bar = $('#appbar');
    bar.innerHTML = '';
    if (opts.back) {
      var b = el('button', 'appbar__btn appbar__back', '\u2190');
      b.onclick = opts.back;
      bar.appendChild(b);
    }
    var h = el('h1', 'appbar__title', esc(title));
    bar.appendChild(h);
    if (opts.action) {
      var a = el('button', 'appbar__btn', esc(opts.action.label));
      a.onclick = opts.action.fn;
      bar.appendChild(a);
    }
  }

  // ==================== 渲染：语言选择 ====================
  function renderLangBar() {
    var bar = $('#langbar');
    bar.innerHTML = '';
    (S.manifest.languages || []).forEach(function (lg) {
      var c = el('button', 'chip' + (lg.id === S.lang ? ' chip--active' : ''), esc(lg.short || lg.name));
      c.onclick = function () {
        if (lg.id === S.lang) return;
        S.lang = lg.id;
        S.course = null;
        Store.set('lang', lg.id);
        renderLangBar();
        go('lessons');
        // 切语言后展示一次插屏（有冷却控制）
        if (Ads) Ads.showInterstitial();
      };
      bar.appendChild(c);
    });
  }

  // ==================== 页面：课程列表 ====================
  function renderLessons() {
    var screen = $('#screen');
    screen.className = 'screen';
    screen.innerHTML = '<div class="empty"><div class="empty__icon">\u23f3</div>加载课程中…</div>';

    loadCourse(S.lang, function (err, course) {
      if (err) {
        screen.innerHTML = '<div class="empty"><div class="empty__icon">\u26a0\ufe0f</div>课程加载失败<br>' + esc(err.message) + '</div>';
        return;
      }
      renderAppBar(course.name + ' \u8bfe\u7a0b', {
        action: { label: '\u8bbe\u7f6e', fn: function () { go('settings'); } }
      });

      var total = course.lessons.length;
      var done = doneCount();
      var html = '';

      // 进度总览
      html += '<div class="card">' +
        '<div class="card__title">\ud83d\udcda \u5b66\u4e60\u8fdb\u5ea6</div>' +
        '<div class="progress" style="margin-bottom:8px"><div class="progress__fill" style="width:' +
        (total ? Math.round(done / total * 100) : 0) + '%"></div></div>' +
        '<div class="card__meta">\u5df2\u5b8c\u6210 ' + done + ' / ' + total + ' \u8bfe</div>' +
        '</div>';

      // 按阶段分组
      var byPhase = {};
      course.lessons.forEach(function (l) {
        (byPhase[l.phase] = byPhase[l.phase] || []).push(l);
      });

      (course.phases || []).forEach(function (ph) {
        var list = byPhase[ph];
        if (!list || !list.length) return;
        html += '<div class="phase"><div class="phase__head"><span>' + esc(ph) + '</span>' +
                '<span class="card__meta">' + list.length + ' \u8bfe</span></div>';

        list.forEach(function (l) {
          var d = isDone(l.id);
          html += '<div class="lesson-item" data-lid="' + l.id + '">' +
            '<div class="lesson-item__idx' + (d ? ' lesson-item__idx--done' : '') + '">' +
            (d ? '\u2713' : l.id) + '</div>' +
            '<div class="lesson-item__body">' +
            '<div class="lesson-item__name">' + esc(l.name) + '</div>' +
            '<div class="lesson-item__sub">' + l.steps.length + ' \u4e2a\u6b65\u9aa4</div>' +
            '</div><div class="lesson-item__arrow">\u203a</div></div>';
        });
        html += '</div>';
      });

      // 原生广告位（列表底部）
      html += '<div id="ad-native-slot"></div>';

      screen.innerHTML = html;

      // 绑定点击
      Array.prototype.forEach.call(screen.querySelectorAll('.lesson-item'), function (node) {
        node.addEventListener('click', function () {
          var lid = parseInt(node.getAttribute('data-lid'), 10);
          openLesson(lid);
        });
      });

      // 列表底部原生广告
      var slot = $('#ad-native-slot');
      if (slot) {
        slot.innerHTML = '<div class="card" style="text-align:center;color:#94a3b8;font-size:12px">' +
                         '<span class="ad-badge">\u5e7f\u544a</span> \u539f\u751f\u5e7f\u544a\u4f4d</div>';
        if (Ads) Ads.loadNative({ containerId: 'ad-native-slot' });
      }
    });
  }

  // ==================== 页面：学习 ====================
  function openLesson(lid) {
    var lesson = S.course.lessons.filter(function (l) { return l.id === lid; })[0];
    if (!lesson) return;
    S.lesson = lesson;
    var pos = S.lastPos[S.lang];
    S.stepIdx = (pos && pos.lessonId === lid) ? Math.min(pos.stepIdx || 0, lesson.steps.length - 1) : 0;
    go('lesson');
  }

  function renderLesson() {
    var lesson = S.lesson;
    var screen = $('#screen');
    screen.className = 'screen';
    if (!lesson) { go('lessons'); return; }

    var steps = lesson.steps;
    var idx = Math.max(0, Math.min(S.stepIdx, steps.length - 1));
    var step = steps[idx];
    var ex = step.exercise || {};

    renderAppBar('\u7b2c' + lesson.id + '\u8bfe\uff1a' + lesson.name, {
      back: function () { go('lessons'); }
    });

    var pct = Math.round((idx + 1) / steps.length * 100);
    var html = '';

    // 步骤进度
    html += '<div class="stepbar">' +
      '<div class="progress"><div class="progress__fill" style="width:' + pct + '%"></div></div>' +
      '<div class="stepbar__label">\u6b65\u9aa4 ' + (idx + 1) + '/' + steps.length + '</div>' +
      '</div>';

    // 概念
    html += '<div class="concept">' + esc(step.concept) + '</div>';

    // 示例代码
    if (step.example) {
      html += '<div class="section-label">\ud83d\udcbb \u793a\u4f8b\u4ee3\u7801</div>';
      html += '<div class="example">' + esc(step.example) + '</div>';
    }

    // 练习
    html += '<div class="section-label">\ud83d\udcdd \u7ec3\u4e60\u9898</div>';
    html += '<div class="card" style="margin:0 14px 12px">' + esc(ex.description || '') + '</div>';

    // 样例
    html += '<div class="card" style="margin:0 14px 12px;background:#f8fafc">' +
      '<div class="card__meta">\ud83d\udce5 \u8f93\u5165\uff1a' + esc(ex.sample_input || '\uff08\u65e0\uff09') + '</div>' +
      '<div class="card__meta">\ud83d\udce4 \u671f\u671b\u8f93\u51fa\uff1a' + esc(ex.sample_output || '') + '</div>' +
      '</div>';

    // 编辑器
    html += '<div class="editor-wrap">' +
      '<div class="section-label" style="margin-left:0">\u270d\ufe0f \u4f60\u7684\u4ee3\u7801</div>' +
      '<textarea class="editor" id="code-editor" spellcheck="false"></textarea>' +
      '</div>';

    // 运行输出粘贴区（paste/java/node 且未开启无编译器模式）
    var mode = S.course.run_mode;
    var needPaste = (mode === 'paste' || mode === 'java' || mode === 'node') && !S.noCompilerMode;
    if (needPaste) {
      html += '<div class="editor-wrap">' +
        '<div class="section-label" style="margin-left:0">\ud83d\udcc4 \u8fd0\u884c\u8f93\u51fa\uff08\u672c\u5730\u8fd0\u884c\u540e\u7c98\u8d34\uff09</div>' +
        '<textarea class="editor" id="output-editor" style="min-height:70px" ' +
        'placeholder="\u5c06\u7a0b\u5e8f\u8f93\u51fa\u7c98\u8d34\u5230\u6b64\u5904"></textarea>' +
        '</div>';
    }

    // 按钮
    html += '<div class="btn-row">' +
      '<button class="btn btn--ghost" id="btn-prev"' + (idx === 0 ? ' disabled' : '') + '>\u2190 \u4e0a\u4e00\u6b65</button>' +
      '<button class="btn btn--primary" id="btn-check">\u25b6 \u8fd0\u884c\u68c0\u67e5</button>' +
      '<button class="btn btn--ghost" id="btn-answer">\u770b\u63d0\u793a</button>' +
      '</div>';
        // 我没编译器开关（paste/java/node 模式显示）
    if (mode === 'paste' || mode === 'java' || mode === 'node') {
      html += '<div class="btn-row">' +
        '<button class="btn btn--ghost btn--block" id="btn-nocompiler">' +
        (S.noCompilerMode ? '\u270d \u56de\u5230\u8fd0\u884c\u6a21\u5f0f'
                          : '\ud83d\udeab \u6211\u6ca1\u7f16\u8bd1\u5668\uff08\u5199\u4ee3\u7801\u5373\u53ef\u8fc7\u5173\uff09') +
        '</button></div>';
    }
    html += '<div class="btn-row">' +
      '<button class="btn btn--ghost" id="btn-ai">\ud83e\udd16 AI\u5e2e\u6211</button>' +
      '<button class="btn btn--success" id="btn-next"' + (idx < steps.length - 1 ? '' : '') + '>\u4e0b\u4e00\u6b65 \u2192</button>' +
      '</div>';

    // 结果区
    html += '<div id="result-slot"></div>';

    screen.innerHTML = html;

    // 填入模板
    var ed = $('#code-editor');
    ed.value = ex.template || '';
    ed.style.fontSize = (S.settings.fontSize || 13) + 'px';

    // 绑定
    $('#btn-prev').onclick = function () {
      if (S.stepIdx > 0) { S.stepIdx--; savePos(); renderLesson(); }
    };
    $('#btn-next').onclick = function () {
      if (S.stepIdx < steps.length - 1) {
        S.stepIdx++; savePos(); renderLesson();
      } else {
        markDone(lesson.id);
        var task = lesson.multilang_task;
        if (task) {
          showMultilangTask(task, lesson);
        } else {
          toast('\u2705 \u5b8c\u6210\u672c\u8bfe\uff01');
          if (Ads) Ads.showInterstitial();
          go('lessons');
        }
      }
    };
    $('#btn-check').onclick = function () { doCheck(step, mode); };
    $('#btn-answer').onclick = function () { showAnswer(step, mode); };
    var ncBtn = $('#btn-nocompiler');
    if (ncBtn) ncBtn.onclick = function () {
      S.noCompilerMode = !S.noCompilerMode;
      renderLesson();
    };
    $('#btn-ai').onclick = function () { aiHelp(step); };
  }

  function savePos() {
    S.lastPos[S.lang] = { lessonId: S.lesson.id, stepIdx: S.stepIdx };
    saveProgress();
  }

  // ==================== 代码检查 ====================
  function normalize(t) {
    return String(t || '').split('\n').map(function (l) { return l.trim(); })
      .filter(function (l) { return l; }).join('\n');
  }

  function compareOutput(actual, expected) {
    var a = normalize(actual), e = normalize(expected);
    if (a === e) return { ok: true, msg: '\u2705 \u901a\u8fc7\uff01\u8f93\u51fa\u5b8c\u5168\u6b63\u786e\uff01' };
    var al = a.split('\n'), el2 = e.split('\n');
    var diff = [];
    for (var i = 0; i < Math.max(al.length, el2.length); i++) {
      var x = al[i] === undefined ? '(\u7f3a\u5c11)' : al[i];
      var y = el2[i] === undefined ? '(\u7f3a\u5c11)' : el2[i];
      diff.push('\u7b2c' + (i + 1) + '\u884c\uff1a' + (x === y ? '\u2713 ' + x : '\u671f\u671b "' + y + '"\uff0c\u4f60\u7684 "' + x + '"'));
    }
    return { ok: false, msg: '\u274c \u8f93\u51fa\u4e0d\u5339\u914d\n\n\u4f60\u7684\u8f93\u51fa\uff1a\n' + a +
      '\n\n\u671f\u671b\u8f93\u51fa\uff1a\n' + e + '\n\n\u5dee\u5f02\uff1a\n' + diff.join('\n') };
  }

  function doCheck(step, mode) {
    var ex = step.exercise || {};
    var code = ($('#code-editor') || {}).value || '';
    if (!code.trim()) { showResult(false, '请先编写代码'); return; }
    if (ex.manual) {
      showResult(true, '✅ 已记录你的代码。\n本题依赖浏览器 / 框架 / 外部环境，请按题目说明在电脑上验证效果。');
      return;
    }
    var isOpen = !!ex.open || (!String(ex.sample_output || '').trim() && mode !== 'markup');

    // ====== 「我没编译器」模式：代码特征判定 ======
    if (S.noCompilerMode) {
      checkByFeatures(ex, code);
      return;
    }

    // ====== 粘贴输出模式 ======
    if (mode === 'paste') {
      var out = ($('#output-editor') || {}).value || '';
      if (!out.trim()) {
        showResult(false, '请先在本地运行代码，并将输出粘贴到"运行输出"框\n提示：' + (S.course.hint || '') +
          '\n\n没有编译器？点击下方「我没编译器」按钮');
        return;
      }
      var r = isOpen ? { ok: true, msg: '✅ 已提交！本题为开放练习，请自行确认输出是否合理。' }
                     : compareOutput(out, ex.sample_output || '');
      showResult(r.ok, r.msg);
      return;
    }

    // ====== HTML/CSS 结构检查 ======
    if (mode === 'markup') {
      var req = ex.required || [];
      var body = code;
      var missing = req.filter(function (t) {
        if (t.charAt(0) === '<') {
          var tag = t.replace(/[<>]/g, '').split(/\s+/)[0];
          return !new RegExp('<' + tag + '[\\s>]', 'i').test(body);
        }
        return body.indexOf(t) === -1;
      });
      if (missing.length) {
        showResult(false, '❌ 还缺以下要求：\n  - ' + missing.join('\n  - '));
        return;
      }
      showResult(true, '✅ 通过！结构完整，该有的元素都在！');
      return;
    }

    // ====== Python：Pyodide 真实执行 ======
    if (mode === 'inline') {
      showResult(true, '⏳ 正在启动内置 Python 引擎…（首次约需数秒）');
      PyEngine.run(code, ex.sample_input || '').then(function (res) {
        var rr = isOpen ? { ok: true, msg: '✅ 运行成功！本题为开放练习：\n\n' + res.out }
                        : compareOutput(res.out, ex.sample_output || '');
        showResult(rr.ok, rr.msg);
      }).catch(function (e) {
        showResult(false, '运行错误：' + e.message);
      });
      return;
    }

    // ====== node / java：优先尝试粘贴输出，否则特征判定 ======
    var outEl = $('#output-editor');
    if (outEl && outEl.value.trim()) {
      var r2 = compareOutput(outEl.value, ex.sample_output || '');
      showResult(r2.ok, r2.msg);
      return;
    }
    // 自动降级为特征判定并提示
    showResult(false, '移动端暂不能直接执行 ' + (S.course.name || '') +
      '。\n已自动切换为「代码判定」模式：按语法要素给分。');
    setTimeout(function () { checkByFeatures(ex, code); }, 600);
  }

  // 「我没编译器」：按参考答案的语法特征给分
  function checkByFeatures(ex, code) {
    var feats = ex.features || [];
    var ref = ex.reference || '';
    if (!feats.length || !ref) {
      // 无特征数据：退化为长度+关键词宽松判定
      var okLen = code.trim().length >= Math.max(8, (ref || '').length * 0.3);
      showResult(okLen,
        okLen ? '✅ 代码已提交！（本课暂无精确判定数据，按完成处理）'
              : '❌ 代码太短，再想想？');
      return;
    }
    var cl = code.toLowerCase();
    var missing = feats.filter(function (t) {
      return cl.indexOf(String(t).toLowerCase()) === -1;
    });
    var ratio = (feats.length - missing.length) / feats.length;
    if (missing.length === 0) {
      showResult(true, '✅ 通过！代码包含了本课全部关键语法要素：\n  ' + feats.join('、'));
    } else if (ratio >= 0.6) {
      showResult(true, '✅ 基本掌握！已包含 ' + (feats.length - missing.length) + '/' + feats.length +
        ' 个要素。\n还缺：' + missing.join('、') + '\n（建议补全后再检查一次）');
    } else {
      showResult(false, '❌ 还缺这些本课关键语法：\n  - ' + missing.join('\n  - ') +
        '\n\n提示：对照示例代码，把缺少的语法补上。');
    }
  }
  function showResult(ok, msg) {
    var slot = $('#result-slot');
    if (!slot) return;
    slot.innerHTML = '<div class="result ' + (ok ? 'result--ok' : 'result--err') + '">' +
      esc(msg) + '</div>';
    slot.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  function showAnswer(step, mode) {
    var ex = step.exercise || {};
    var expected = ex.sample_output || '';
    var ed = $('#code-editor');
    var ref = ex.answer || ex.reference;
    if (ref) {
      ed.value = ref;
      showResult(true, '已载入参考代码。读懂每一行后，再运行检查试试！');
      return;
    }
    if (mode === 'inline') {
      var code = expected.split('\n').map(function (l) {
        return 'print("' + l.replace(/"/g, '\\"') + '")';
      }).join('\n');
      ed.value = code;
    } else if (mode === 'paste') {
      ed.value = '// \u53c2\u8003\u8f93\u51fa\uff1a\n// ' + expected.replace(/\n/g, '\n// ');
    } else {
      var req = ex.required || [];
      ed.value = '/* \u9700\u8981\u5305\u542b\uff1a' + req.join(', ') + ' */';
    }
    showResult(true, '\u5df2\u663e\u793a\u53c2\u8003\u63d0\u793a\uff0c\u53ef\u4ee5\u7ee7\u7eed\u4e0b\u4e00\u6b65');
  }

  // ==================== 多语言任务 ====================
  function showMultilangTask(task, lesson) {
    var screen = $('#screen');
    var langs = Object.keys(task.codes);
    var html = '';

    html += '<div class="stepbar">' +
      '<div class="progress"><div class="progress__fill" style="width:100%"></div></div>' +
      '<div class="stepbar__label">跨语言挑战</div></div>';

    html += '<div class="concept" style="background:#f5f3ff;border-color:#7c3aed">' +
      '<b>🌍 同一概念，九种语言</b>\n\n' +
      '任务：' + esc(task.task) + '\n\n' +
      '下面是它在不同语言中的实现。逐一阅读对比，思考它们之间的差异。</div>';

    langs.forEach(function (lname) {
      html += '<div class="section-label">💬 ' + esc(lname) + '</div>' +
              '<div class="example">' + esc(task.codes[lname]) + '</div>';
    });

    html += '<div class="card" style="margin:0 14px 12px;background:#fffbeb;border:1px solid #fde68a">' +
      '<div class="card__title">🤔 思考题</div>' +
      esc(task.question) + '</div>';

    html += '<div style="margin:0 14px 12px">' +
      '<button class="btn btn--ghost btn--block" id="ml-reveal">👁 翻牌看参考解析</button></div>' +
      '<div id="ml-answer"></div>';

    html += '<div class="btn-row">' +
      '<button class="btn btn--primary btn--block" id="ml-finish">完成并返回课程列表 ✓</button></div>';

    screen.innerHTML = html;

    $('#ml-reveal').onclick = function () {
      $('#ml-answer').innerHTML =
        '<div class="card" style="margin:0 14px 12px;background:#f0fdf4;border:1px solid #bbf7d0">' +
        '<div class="card__title">✅ 参考解析</div>' + esc(task.answer) + '</div>';
      this.style.display = 'none';
    };
    $('#ml-finish').onclick = function () {
      var k = 'mltask:' + S.lang + ':' + lesson.id;
      S.done[k] = Date.now();
      saveProgress();
      toast('🎉 跨语言任务完成！');
      if (Ads) Ads.showInterstitial();
      go('lessons');
    };
  }

  // ==================== AI 帮助 ====================
  function aiHelp(step) {
    var cfg = S.settings;
    if (!cfg.aiApiKey) {
      toast('\u8bf7\u5148\u5728\u8bbe\u7f6e\u4e2d\u586b\u5199 AI API Key');
      go('settings');
      return;
    }
    // 激励视频：看广告换取 AI 提示（可选商业化点）
    var ask = function () { doAiRequest(step); };
    if (Ads && Ads.isInitialized()) {
      Ads.showRewarded({ reward: 'ai_hint' }).then(function (granted) {
        if (granted) ask();
        else toast('\u672a\u89c2\u770b\u5b8c\u6574\u89c6\u9891\uff0c\u672a\u53d1\u653e\u5956\u52b1');
      });
    } else {
      ask();
    }
  }

  // 流式请求 OpenAI 兼容接口：逐字显示，可随时停止
  var aiCtl = null;

  function aiBox(text, state) {
    var slot = $('#result-slot');
    if (!slot) return null;
    var box = $('#ai-stream');
    if (!box) {
      slot.innerHTML = '<div class="result result--info ai-stream">' +
        '<div class="ai-stream__head"><b>\ud83e\udd16 AI \u8001\u5e08</b>' +
        '<span id="ai-stream-state" class="ai-stream__state"></span>' +
        '<button class="btn btn--ghost ai-stream__stop" id="ai-stop">\u25a0 \u505c\u6b62</button></div>' +
        '<div id="ai-stream"></div></div>';
      box = $('#ai-stream');
      $('#ai-stop').onclick = function () { if (aiCtl) aiCtl.abort(); };
    }
    if (text !== undefined) box.innerHTML = renderMd(text) + (state === 'streaming' ? '<span class="ai-cursor">\u258d</span>' : '');
    var st = $('#ai-stream-state');
    if (st) st.textContent = state === 'streaming' ? ' \u6b63\u5728\u751f\u6210\u2026' : state === 'thinking' ? ' \u601d\u8003\u4e2d\u2026' : '';
    var stop = $('#ai-stop');
    if (stop) stop.style.display = (state === 'streaming' || state === 'thinking') ? '' : 'none';
    return box;
  }

  // 极简 Markdown：代码块、行内代码、粗体、标题、列表
  function renderMd(md) {
    var parts = String(md || '').split(/```/);
    return parts.map(function (seg, i) {
      if (i % 2 === 1) {
        var nl = seg.indexOf('\n');
        var code = nl >= 0 ? seg.slice(nl + 1) : seg;
        return '<pre class="ai-code">' + esc(code.replace(/\n$/, '')) + '</pre>';
      }
      if (i > 0) seg = seg.replace(/^\n/, '');
      if (i < parts.length - 1) seg = seg.replace(/\n+$/, '');
      return esc(seg)
        .replace(/`([^`\n]+)`/g, '<code>$1</code>')
        .replace(/\*\*([^*\n]+)\*\*/g, '<b>$1</b>')
        .replace(/^#{1,6}\s+(.*)$/gm, '<b class="ai-h">$1</b>')
        .replace(/^[ \t]*[-*][ \t]+/gm, '\u2022 ');
    }).join('');
  }

  function doAiRequest(step) {
    var cfg = S.settings;
    var code = ($('#code-editor') || {}).value || '';
    var ex = step.exercise || {};
    var lastResult = ($('#result-slot') || {}).textContent || '';
    var prompt = '\u3010\u8bed\u8a00\u3011' + (S.course ? S.course.name : '') +
      '\n\u3010\u8bfe\u7a0b\u3011' + (S.lesson ? S.lesson.name : '') +
      '\n\u3010\u77e5\u8bc6\u70b9\u3011' + (step.concept || '').slice(0, 400) +
      '\n\u3010\u7ec3\u4e60\u3011' + (ex.description || '') +
      (ex.sample_output ? '\n\u3010\u671f\u671b\u8f93\u51fa\u3011\n' + ex.sample_output : '') +
      '\n\u3010\u5b66\u751f\u4ee3\u7801\u3011\n```\n' + code.slice(0, 3000) + '\n```' +
      (lastResult && lastResult.indexOf('AI') < 0 ? '\n\u3010\u68c0\u67e5\u7ed3\u679c\u3011\n' + lastResult.slice(0, 600) : '') +
      '\n\n\u8bf7\u6307\u51fa\u95ee\u9898\u5e76\u7ed9\u51fa\u5f15\u5bfc\u6027\u63d0\u793a\uff0c\u5148\u4e0d\u8981\u76f4\u63a5\u7ed9\u51fa\u5b8c\u6574\u7b54\u6848\u3002';

    if (aiCtl) aiCtl.abort();
    aiCtl = (typeof AbortController !== 'undefined') ? new AbortController() : null;
    var ctl = aiCtl;
    var full = '', reasoning = 0, pending = false;
    aiBox('', 'thinking');

    function flush() {
      pending = false;
      if (ctl === aiCtl) aiBox(full, 'streaming');
    }
    function push(t) {
      full += t;
      if (!pending) { pending = true; (window.requestAnimationFrame || setTimeout)(flush, 16); }
    }
    function handleLine(line) {
      line = line.trim();
      if (line.indexOf('data:') !== 0) return;
      var data = line.slice(5).trim();
      if (!data || data === '[DONE]') return;
      try {
        var j = JSON.parse(data);
        var d = (j.choices && j.choices[0] && (j.choices[0].delta || j.choices[0].message)) || {};
        if (d.reasoning_content) {
          reasoning += d.reasoning_content.length;
          if (!full) $('#ai-stream').textContent = '\ud83d\udcad \u6df1\u5ea6\u601d\u8003\u4e2d\u2026 ' + reasoning + ' \u5b57';
        }
        if (d.content) push(d.content);
      } catch (e) { /* 忽略不完整的行 */ }
    }

    fetch(cfg.aiApiUrl.replace(/\/$/, '').replace(/\/chat\/completions$/, '') + '/chat/completions', {
      method: 'POST',
      signal: ctl ? ctl.signal : undefined,
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'text/event-stream',
        'Authorization': 'Bearer ' + cfg.aiApiKey
      },
      body: JSON.stringify({
        model: cfg.aiModel,
        messages: [
          { role: 'system', content: '\u4f60\u662f\u4e00\u4f4d\u8010\u5fc3\u7684\u7f16\u7a0b\u6559\u5e08\uff0c\u7528\u4e2d\u6587\u56de\u7b54\uff0c\u5584\u7528\u6bd4\u55bb\uff0c\u4f18\u5148\u7ed9\u63d0\u793a\u800c\u4e0d\u662f\u5b8c\u6574\u7b54\u6848\uff0c\u4ee3\u7801\u653e\u5728 ``` \u4ee3\u7801\u5757\u4e2d\u3002' },
          { role: 'user', content: prompt }
        ],
        temperature: 0.7,
        max_tokens: 1500,
        stream: true
      })
    }).then(function (r) {
      if (!r.ok) {
        return r.text().then(function (t) {
          var hint = { 401: 'API Key \u9519\u8bef', 402: '\u4f59\u989d\u4e0d\u8db3', 404: '\u5730\u5740\u6216\u6a21\u578b\u540d\u9519\u8bef', 429: '\u8bf7\u6c42\u592a\u9891\u7e41' }[r.status] || '\u8bf7\u6c42\u5931\u8d25';
          throw new Error(hint + '\uff08HTTP ' + r.status + '\uff09' + (t ? '\n' + t.slice(0, 200) : ''));
        });
      }
      var ctype = r.headers.get('Content-Type') || '';
      if (ctype.indexOf('application/json') >= 0 || !r.body || !r.body.getReader) {
        return r.text().then(function (t) {
          if (ctype.indexOf('application/json') >= 0) {
            var j = JSON.parse(t);
            push((j.choices && j.choices[0] && j.choices[0].message && j.choices[0].message.content) || '');
          } else {
            t.split('\n').forEach(handleLine);
          }
        });
      }
      var reader = r.body.getReader();
      var decoder = new TextDecoder('utf-8');
      var buf = '';
      function pump() {
        return reader.read().then(function (res) {
          if (res.done) { if (buf) handleLine(buf); return; }
          buf += decoder.decode(res.value, { stream: true });
          var lines = buf.split('\n');
          buf = lines.pop();
          lines.forEach(handleLine);
          return pump();
        });
      }
      return pump();
    }).then(function () {
      if (ctl !== aiCtl) return;
      aiCtl = null;
      aiBox(full || '\u672a\u83b7\u53d6\u5230\u56de\u590d\uff0c\u8bf7\u68c0\u67e5\u6a21\u578b\u540d\u79f0', 'done');
    }).catch(function (e) {
      if (ctl !== aiCtl) return;
      aiCtl = null;
      if (e && e.name === 'AbortError') {
        aiBox(full + '\n\n\u23f9 \u5df2\u505c\u6b62\u751f\u6210', 'done');
      } else if (full) {
        aiBox(full + '\n\n\u26a0 \u8fde\u63a5\u4e2d\u65ad\uff1a' + e.message, 'done');
      } else {
        showResult(false, '\u8bf7\u6c42\u5931\u8d25\uff1a' + e.message);
      }
    });
  }

  // ==================== 页面：统计 ====================
  function renderStats() {
    var screen = $('#screen');
    screen.className = 'screen';
    renderAppBar('\u5b66\u4e60\u7edf\u8ba1');

    var total = 0, done = 0;
    var perLang = [];
    (S.manifest.languages || []).forEach(function (lg) {
      var d = 0;
      for (var k in S.done) {
        if (k.indexOf(lg.id + ':') === 0) d++;
      }
      total += lg.lessons; done += d;
      perLang.push({ id: lg.id, name: lg.short || lg.name, total: lg.lessons, done: d });
    });

    var html = '<div class="stat-grid">' +
      '<div class="stat-card"><div class="stat-card__num">' + done + '</div>' +
      '<div class="stat-card__label">\u5df2\u5b8c\u6210\u8bfe\u7a0b</div></div>' +
      '<div class="stat-card"><div class="stat-card__num">' + total + '</div>' +
      '<div class="stat-card__label">\u8bfe\u7a0b\u603b\u6570</div></div>' +
      '<div class="stat-card"><div class="stat-card__num">' + (total ? Math.round(done / total * 100) : 0) + '%</div>' +
      '<div class="stat-card__label">\u603b\u4f53\u8fdb\u5ea6</div></div>' +
      '<div class="stat-card"><div class="stat-card__num">' + (S.manifest.languages || []).length + '</div>' +
      '<div class="stat-card__label">\u5b66\u4e60\u8bed\u8a00</div></div>' +
      '</div>';

    html += '<div class="card"><div class="card__title">\u5404\u8bed\u8a00\u8fdb\u5ea6</div>';
    perLang.forEach(function (l) {
      var pct = l.total ? Math.round(l.done / l.total * 100) : 0;
      html += '<div style="margin-bottom:10px">' +
        '<div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px">' +
        '<span>' + esc(l.name) + '</span><span class="card__meta">' + l.done + '/' + l.total + '</span></div>' +
        '<div class="progress"><div class="progress__fill" style="width:' + pct + '%"></div></div>' +
        '</div>';
    });
    html += '</div>';

    screen.innerHTML = html;
  }

  // ==================== 页面：设置 ====================
  function renderSettings() {
    var screen = $('#screen');
    screen.className = 'screen';
    renderAppBar('\u8bbe\u7f6e', { back: function () { go('lessons'); } });
    var s = S.settings;

    var html = '';

    // AI 配置
    html += '<div class="card"><div class="card__title">\ud83e\udd16 AI \u52a9\u624b</div>' +
      '<div class="field"><label class="field__label">API \u5730\u5740</label>' +
      '<input class="input" id="set-apiurl" value="' + esc(s.aiApiUrl) + '"></div>' +
      '<div class="field"><label class="field__label">API Key</label>' +
      '<input class="input" id="set-apikey" type="password" value="' + esc(s.aiApiKey) + '"></div>' +
      '<div class="field"><label class="field__label">\u6a21\u578b\u540d</label>' +
      '<input class="input" id="set-model" value="' + esc(s.aiModel) + '"></div>' +
      '</div>';

    // 隐私与广告
    html += '<div class="card"><div class="card__title">\ud83d\udee1\ufe0f \u9690\u79c1\u4e0e\u5e7f\u544a</div>' +
      '<div class="switch-row"><div><div class="switch-row__label">\u540c\u610f\u4e2a\u4eba\u4fe1\u606f\u4f7f\u7528</div>' +
      '<div class="switch-row__desc">\u672a\u540c\u610f\u524d\u4e0d\u52a0\u8f7d\u4efb\u4f55\u5e7f\u544a SDK</div></div>' +
      '<input type="checkbox" id="set-consent"' + (s.adConsent ? ' checked' : '') + '></div>' +
      '<div class="switch-row"><div><div class="switch-row__label">\u4e2a\u6027\u5316\u5e7f\u544a</div>' +
      '<div class="switch-row__desc">\u5173\u95ed\u540e\u4ec5\u63d0\u4f9b\u975e\u4e2a\u6027\u5316\u5e7f\u544a</div></div>' +
      '<input type="checkbox" id="set-personal"' + (s.personalizedAds ? ' checked' : '') + '></div>' +
      '<div class="switch-row"><div><div class="switch-row__label">\u513f\u7ae5\u6a21\u5f0f</div>' +
      '<div class="switch-row__desc">\u5173\u95ed\u4e2a\u6027\u5316\u5e7f\u544a\u4e0e\u8ffd\u8e2a</div></div>' +
      '<input type="checkbox" id="set-children"' + (s.forChildren ? ' checked' : '') + '></div>' +
      '</div>';

    // 显示
    html += '<div class="card"><div class="card__title">\u2699\ufe0f \u663e\u793a</div>' +
      '<div class="field"><label class="field__label">\u4ee3\u7801\u5b57\u53f7\uff1a<span id="fs-val">' +
      s.fontSize + '</span>px</label>' +
      '<input type="range" id="set-fontsize" min="10" max="20" value="' + s.fontSize + '" style="width:100%"></div>' +
      '</div>';

    // 关于
    html += '<div class="card"><div class="card__title">\u2139\ufe0f \u5173\u4e8e</div>' +
      '<div class="card__meta" style="line-height:1.8">' +
      '\u7248\u672c 1.0.0<br>' +
      '\u652f\u6301 9 \u79cd\u7f16\u7a0b\u8bed\u8a00\u5b66\u4e60<br>' +
      '\u5171 ' + totalLessons() + ' \u8282\u8bfe\u7a0b</div></div>';

    html += '<div class="btn-row"><button class="btn btn--primary btn--block" id="btn-save-settings">\u4fdd\u5b58\u8bbe\u7f6e</button></div>';
    html += '<div class="btn-row"><button class="btn btn--ghost btn--block" id="btn-reset">\u6e05\u9664\u5b66\u4e60\u8fdb\u5ea6</button></div>';

    screen.innerHTML = html;

    $('#set-fontsize').oninput = function () {
      $('#fs-val').textContent = this.value;
    };

    $('#btn-save-settings').onclick = function () {
      s.aiApiUrl = $('#set-apiurl').value.trim();
      s.aiApiKey = $('#set-apikey').value.trim();
      s.aiModel = $('#set-model').value.trim();
      s.adConsent = $('#set-consent').checked;
      s.personalizedAds = $('#set-personal').checked;
      s.forChildren = $('#set-children').checked;
      s.fontSize = parseInt($('#set-fontsize').value, 10) || 13;
      saveSettings();
      // 同步广告层
      if (Ads) Ads.setConsent(s.adConsent, s.personalizedAds);
      toast('\u8bbe\u7f6e\u5df2\u4fdd\u5b58');
    };

    $('#btn-reset').onclick = function () {
      if (confirm('\u786e\u5b9a\u6e05\u9664\u6240\u6709\u5b66\u4e60\u8fdb\u5ea6\uff1f')) {
        S.done = {}; S.lastPos = {};
        saveProgress();
        toast('\u5df2\u6e05\u9664');
        go('lessons');
      }
    };
  }

  function totalLessons() {
    return (S.manifest.languages || []).reduce(function (a, x) { return a + x.lessons; }, 0);
  }

  // ==================== 路由 ====================
  function go(route) {
    S.route = route;
    var langbar = $('#langbar');
    var tabbar = $('#tabbar');
    langbar.classList.toggle('hidden', route !== 'lessons' && route !== 'stats');
    tabbar.classList.toggle('hidden', route === 'lesson');

    if (route === 'lessons') { renderLangBar(); renderLessons(); }
    else if (route === 'lesson') renderLesson();
    else if (route === 'stats') renderStats();
    else if (route === 'settings') renderSettings();

    // 同步底部 tab 状态
    Array.prototype.forEach.call(document.querySelectorAll('.tabbar__item'), function (b) {
      b.classList.toggle('tabbar__item--active', b.getAttribute('data-route') === route);
    });
  }

  // ==================== 启动 ====================
  function boot() {
    loadSettings();
    loadProgress();

    // 广告层初始化（尊重隐私同意）
    if (global.Ads) {
      Ads.init({
        provider: 'mock',            // 上线改 'admob' / 'pangle' / 'gdt'
        consentGranted: S.settings.adConsent,
        personalized: S.settings.personalizedAds,
        forChildren: S.settings.forChildren,
        testMode: true               // 上线改 false
      });
    }

    fetch('data/manifest.json')
      .then(function (r) { return r.json(); })
      .then(function (m) {
        S.manifest = m;
        S.lang = Store.get('lang', (m.languages[0] || {}).id || 'python');
        // 默认横幅广告
        if (global.Ads && S.settings.adConsent) Ads.showBanner();
        go('lessons');
      })
      .catch(function (e) {
        $('#screen').innerHTML = '<div class="empty"><div class="empty__icon">\u26a0\ufe0f</div>' +
          '初始化失败\uff1a' + esc(e.message) + '</div>';
      });

    // 底部 tab
    Array.prototype.forEach.call(document.querySelectorAll('.tabbar__item'), function (b) {
      b.addEventListener('click', function () { go(b.getAttribute('data-route')); });
    });
  }

  // 暴露调试接口
  global.App = { go: go, state: S, Ads: global.Ads };

  document.addEventListener('DOMContentLoaded', boot);
})(window);