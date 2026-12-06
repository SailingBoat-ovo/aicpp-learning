/**
 * 广告适配层（Ad Adapter Layer）
 * ------------------------------------------------------------
 * 设计目标：业务代码只调用 Ads.showBanner() 这类统一接口，
 * 底层可切换不同广告联盟（AdMob / 穿山甲 / 优量汇 / 广告聚合），
 * 且未接入 SDK 时自动降级为「占位横幅」，不阻塞开发调试。
 *
 * 支持场景：
 *   banner          横幅广告（常驻底部）
 *   interstitial    插屏广告（切换课程/答题后）
 *   rewarded        激励视频（看广告解锁提示/AI 次数）
 *   native          原生广告（课程列表中插入）
 *   splash          开屏广告
 *
 * 合规开关：
 *   - 隐私同意前不初始化任何 SDK（GDPR/《个人信息保护法》要求）
 *   - 儿童用户可关闭个性化广告
 * ------------------------------------------------------------
 */
(function (global) {
  'use strict';

  // ===== 广告位配置（上线前替换为真实 ID）=====
  var AD_UNITS = {
    banner: {
      admob: 'ca-app-pub-XXXXXXXXXXXXXXXX/YYYYYYYYYY',      // AdMob 横幅
      pangle: '900000000',                                   // 穿山甲
      gdt: '1000000000000000'                                // 优量汇
    },
    interstitial: {
      admob: 'ca-app-pub-XXXXXXXXXXXXXXXX/ZZZZZZZZZZ',
      pangle: '900000001',
      gdt: '1000000000000001'
    },
    rewarded: {
      admob: 'ca-app-pub-XXXXXXXXXXXXXXXX/RRRRRRRRRR',
      pangle: '900000002',
      gdt: '1000000000000002'
    },
    native: {
      admob: 'ca-app-pub-XXXXXXXXXXXXXXXX/NNNNNNNNNN',
      pangle: '900000003',
      gdt: '1000000000000003'
    },
    splash: {
      admob: '',
      pangle: '900000004',
      gdt: '1000000000000004'
    }
  };

  var CONFIG = {
    // 当前启用的广告联盟：'admob' | 'pangle' | 'gdt' | 'mock'
    provider: 'mock',
    // 是否已获得用户隐私同意（必须为 true 才初始化 SDK）
    consentGranted: false,
    // 是否允许个性化广告
    personalized: true,
    // 是否面向儿童（关闭个性化）
    forChildren: false,
    // 测试模式：显示占位横幅且不请求真实广告
    testMode: true,
    // 频率控制：插屏最小间隔（毫秒）
    interstitialCooldownMs: 120000,
    // 激励视频每日上限
    rewardedDailyLimit: 10
  };

  var state = {
    initialized: false,
    lastInterstitialAt: 0,
    rewardedToday: 0,
    rewardedDate: '',
    listeners: {},
    pendingBanner: null
  };

  // ===== 事件总线 =====
  function on(evt, fn) {
    (state.listeners[evt] = state.listeners[evt] || []).push(fn);
    return function () { off(evt, fn); };
  }
  function off(evt, fn) {
    var arr = state.listeners[evt];
    if (!arr) return;
    var i = arr.indexOf(fn);
    if (i >= 0) arr.splice(i, 1);
  }
  function emit(evt, payload) {
    (state.listeners[evt] || []).forEach(function (fn) {
      try { fn(payload); } catch (e) { console.warn('[Ads] listener error', e); }
    });
    // 桥接到原生层（若存在）
    try {
      if (global.Capacitor && global.Capacitor.Plugins && global.Capacitor.Plugins.AdBridge) {
        global.Capacitor.Plugins.AdBridge.emit({ event: evt, payload: payload || {} });
      }
    } catch (e) { /* ignore */ }
  }

  // ===== 初始化 =====
  function init(options) {
    if (options) {
      for (var k in options) {
        if (CONFIG.hasOwnProperty(k)) CONFIG[k] = options[k];
      }
    }
    if (CONFIG.forChildren) CONFIG.personalized = false;

    if (!CONFIG.consentGranted) {
      console.info('[Ads] 未获得隐私同意，暂不初始化广告 SDK');
      state.initialized = false;
      return false;
    }
    if (state.initialized) return true;

    console.info('[Ads] 初始化广告联盟:', CONFIG.provider,
                 '测试模式:', CONFIG.testMode);

    // 原生 SDK 桥接（Capacitor 插件）
    if (global.Capacitor && global.Capacitor.Plugins && global.Capacitor.Plugins.AdBridge) {
      try {
        global.Capacitor.Plugins.AdBridge.init({
          provider: CONFIG.provider,
          personalized: CONFIG.personalized,
          testMode: CONFIG.testMode,
          units: AD_UNITS
        });
      } catch (e) { console.warn('[Ads] 原生初始化失败', e); }
    }

    state.initialized = true;
    emit('initialized', { provider: CONFIG.provider });
    return true;
  }

  function isInitialized() { return state.initialized; }

  // ===== 隐私同意 =====
  function setConsent(granted, personalized) {
    CONFIG.consentGranted = !!granted;
    if (typeof personalized === 'boolean') CONFIG.personalized = personalized;
    if (CONFIG.consentGranted) {
      init();
    } else {
      state.initialized = false;
      emit('consentRevoked', {});
    }
  }

  // ===== 横幅广告 =====
  // position: 'bottom' | 'top'
  function showBanner(opts) {
    opts = opts || {};
    if (!ensureReady('banner')) return false;

    var payload = {
      unitId: pickUnit('banner'),
      position: opts.position || 'bottom',
      size: opts.size || 'adaptive'
    };

    // 原生桥接
    if (tryNative('showBanner', payload)) return true;

    // Web 降级：渲染占位横幅
    renderMockBanner(payload);
    emit('bannerShown', payload);
    return true;
  }

  function hideBanner() {
    if (tryNative('hideBanner', {})) { emit('bannerHidden', {}); return; }
    var el = document.getElementById('ad-banner-slot');
    if (el) {
      el.innerHTML = '';
      el.classList.add('hidden');
    }
    emit('bannerHidden', {});
  }

  // ===== 插屏广告 =====
  function showInterstitial(opts) {
    opts = opts || {};
    if (!ensureReady('interstitial')) return false;

    var now = Date.now();
    if (now - state.lastInterstitialAt < CONFIG.interstitialCooldownMs) {
      console.info('[Ads] 插屏广告冷却中，跳过');
      return false;
    }

    var payload = { unitId: pickUnit('interstitial') };
    if (tryNative('showInterstitial', payload)) {
      state.lastInterstitialAt = now;
      emit('interstitialShown', payload);
      return true;
    }

    // Web 降级：模拟展示（不打断学习，仅计数）
    state.lastInterstitialAt = now;
    emit('interstitialShown', payload);
    console.info('[Ads] 插屏（Web 降级模式，无实际广告）');
    return true;
  }

  // ===== 激励视频 =====
  // 返回 Promise<boolean>：是否完整看完并应发放奖励
  function showRewarded(opts) {
    opts = opts || {};
    return new Promise(function (resolve) {
      if (!ensureReady('rewarded')) { resolve(false); return; }

      var today = new Date().toISOString().slice(0, 10);
      if (state.rewardedDate !== today) {
        state.rewardedDate = today;
        state.rewardedToday = 0;
      }
      if (state.rewardedToday >= CONFIG.rewardedDailyLimit) {
        emit('rewardedLimitReached', {});
        resolve(false);
        return;
      }

      var payload = { unitId: pickUnit('rewarded') };
      var done = false;

      function finish(ok) {
        if (done) return;
        done = true;
        if (ok) {
          state.rewardedToday++;
          emit('rewardedCompleted', { reward: opts.reward || 'default' });
        } else {
          emit('rewardedSkipped', {});
        }
        resolve(ok);
      }

      if (tryNative('showRewarded', payload)) {
        // 原生侧通过事件回调
        var un = on('rewardedCompleted', function () { finish(true); un(); });
        var un2 = on('rewardedSkipped', function () { finish(false); un2(); });
        return;
      }

      // Web 降级：弹出模拟对话框
      showMockRewardedDialog(function (ok) { finish(ok); });
    });
  }

  // ===== 原生广告（列表内嵌）=====
  function loadNative(opts) {
    opts = opts || {};
    if (!ensureReady('native')) return null;
    var payload = { unitId: pickUnit('native'), containerId: opts.containerId };
    if (tryNative('loadNative', payload)) return payload;
    emit('nativeRequested', payload);
    return payload;
  }

  // ===== 开屏广告 =====
  function showSplash(opts) {
    if (!ensureReady('splash')) return false;
    var payload = { unitId: pickUnit('splash') };
    if (tryNative('showSplash', payload)) return true;
    emit('splashShown', payload);
    return true;
  }

  // ===== 内部工具 =====
  function ensureReady(kind) {
    if (!CONFIG.consentGranted) {
      console.info('[Ads] 无隐私同意，跳过广告:', kind);
      return false;
    }
    if (!state.initialized) {
      if (!init()) return false;
    }
    return true;
  }

  function pickUnit(kind) {
    var u = AD_UNITS[kind] || {};
    return u[CONFIG.provider] || '';
  }

  function tryNative(method, payload) {
    try {
      var P = global.Capacitor && global.Capacitor.Plugins && global.Capacitor.Plugins.AdBridge;
      if (P && typeof P[method] === 'function') {
        P[method](payload);
        return true;
      }
    } catch (e) { console.warn('[Ads] native call failed', method, e); }
    return false;
  }

  // 占位横幅（Web/未接 SDK 时）
  function renderMockBanner(payload) {
    var slot = document.getElementById('ad-banner-slot');
    if (!slot) {
      slot = document.createElement('div');
      slot.id = 'ad-banner-slot';
      document.body.appendChild(slot);
    }
    slot.classList.remove('hidden');
    slot.className = 'ad-banner ad-banner--' + (payload.position || 'bottom');
    slot.innerHTML = '<div class="ad-banner__inner">' +
      '<span class="ad-badge">广告</span>' +
      '<span class="ad-text">广告位预留 · ' + (CONFIG.provider || 'mock') + '</span>' +
      '</div>';
  }

  function showMockRewardedDialog(cb) {
    var overlay = document.createElement('div');
    overlay.className = 'ad-overlay';
    overlay.innerHTML =
      '<div class="ad-dialog">' +
      '<div class="ad-dialog__title">激励视频（占位）</div>' +
      '<div class="ad-dialog__body">正式版将播放真实激励视频。<br>完整观看可获得奖励。</div>' +
      '<div class="ad-dialog__actions">' +
      '<button class="btn btn--ghost" data-act="skip">跳过</button>' +
      '<button class="btn btn--primary" data-act="watch">模拟看完</button>' +
      '</div></div>';
    document.body.appendChild(overlay);
    overlay.addEventListener('click', function (e) {
      var act = e.target.getAttribute('data-act');
      if (!act) return;
      overlay.remove();
      cb(act === 'watch');
    });
  }

  // ===== 对外 API =====
  var Ads = {
    init: init,
    isInitialized: isInitialized,
    setConsent: setConsent,
    showBanner: showBanner,
    hideBanner: hideBanner,
    showInterstitial: showInterstitial,
    showRewarded: showRewarded,
    loadNative: loadNative,
    showSplash: showSplash,
    on: on,
    off: off,
    getConfig: function () { return JSON.parse(JSON.stringify(CONFIG)); },
    getUnits: function () { return JSON.parse(JSON.stringify(AD_UNITS)); },
    // 调试辅助
    _setProvider: function (p) { CONFIG.provider = p; }
  };

  global.Ads = Ads;
})(typeof window !== 'undefined' ? window : this);