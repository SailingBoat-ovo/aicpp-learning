package com.aicpp.learning;

import android.util.Log;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

/**
 * AdBridge —— 广告桥接插件
 * ============================================================
 * 职责：把 JS 层 Ads 适配器的调用转发给具体的广告 SDK。
 *
 * 设计原则：
 *  1. 默认全部为「空实现 + 日志」，未接入任何 SDK 时 App 仍可正常运行；
 *  2. 接入方式：在 app/build.gradle 取消对应 SDK 依赖，
 *     然后在下面每个 TODO 位置填入 SDK 的实际调用代码；
 *  3. 隐私合规：init() 中的 personalized / forChildren 参数
 *     必须透传给广告 SDK，否则可能违反 GDPR / 个人信息保护法。
 *
 * 支持广告形态：
 *  Banner（横幅） / Interstitial（插屏） / Rewarded（激励视频）
 *  / Native（原生） / Splash（开屏）
 * ============================================================
 */
@CapacitorPlugin(name = "AdBridge")
public class AdBridgePlugin extends Plugin {

    private static final String TAG = "AdBridge";

    private String provider = "mock";
    private boolean personalized = true;
    private boolean testMode = true;
    private boolean initialized = false;
    private JSObject adUnits = new JSObject();

    // ==================== 生命周期 ====================

    /**
     * 初始化广告 SDK。
     * call.data: { provider, personalized, testMode, units:{banner,interstitial,rewarded,native,splash} }
     */
    @PluginMethod
    public void init(PluginCall call) {
        this.provider = call.getString("provider", "mock");
        this.personalized = Boolean.TRUE.equals(call.getBoolean("personalized", true));
        this.testMode = Boolean.TRUE.equals(call.getBoolean("testMode", true));
        this.adUnits = call.getObject("units", new JSObject());

        Log.i(TAG, "init provider=" + provider
                + " personalized=" + personalized
                + " testMode=" + testMode);

        // ------------------------------------------------------------
        // TODO: 在此接入真实 SDK 初始化
        // ------------------------------------------------------------
        // 【AdMob】
        //   MobileAds.initialize(getContext(), initializationStatus -> {
        //       initialized = true;
        //       notifyInitResult(true);
        //   });
        //
        // 【穿山甲 Pangle】
        //   TTAdSdk.init(getContext(), new TTAdConfig.Builder()
        //       .appId("你的AppId")
        //       .useMediation(false)
        //       .setPrivacyConfig(...)   // 必须传隐私配置
        //       .build());
        //
        // 【优量汇 GDT】
        //   GDTAdSdk.init(getContext(), new GDTAdSdk.InitConfig(appId));
        // ------------------------------------------------------------

        this.initialized = true;
        JSObject ret = new JSObject();
        ret.put("success", true);
        ret.put("provider", provider);
        ret.put("sdkAvailable", false); // 未接入真实 SDK
        call.resolve(ret);
    }

    // ==================== 横幅广告 ====================

    @PluginMethod
    public void showBanner(PluginCall call) {
        String unitId = call.getString("unitId", "");
        String position = call.getString("position", "bottom");
        Log.i(TAG, "showBanner unit=" + unitId + " position=" + position);

        // ------------------------------------------------------------
        // TODO: 接入真实横幅
        // ------------------------------------------------------------
        // 【AdMob】
        //   AdView adView = new AdView(getContext());
        //   adView.setAdUnitId(unitId);
        //   adView.setAdSize(AdSize.BANNER);
        //   AdRequest req = new AdRequest.Builder().build();
        //   adView.loadAd(req);
        //   // 加入布局（底部或顶部）
        //
        // 【穿山甲】
        //   TTAdNative adNative = TTAdSdk.getAdManager().createAdNative(getContext());
        //   adNative.loadBannerExpressAd(...);
        // ------------------------------------------------------------

        call.resolve();
    }

    @PluginMethod
    public void hideBanner(PluginCall call) {
        Log.i(TAG, "hideBanner");
        // TODO: adView.setVisibility(View.GONE) 或从父容器移除
        call.resolve();
    }

    // ==================== 插屏广告 ====================

    @PluginMethod
    public void showInterstitial(PluginCall call) {
        String unitId = call.getString("unitId", "");
        Log.i(TAG, "showInterstitial unit=" + unitId);

        // ------------------------------------------------------------
        // TODO: 接入真实插屏
        // ------------------------------------------------------------
        // 【AdMob】
        //   InterstitialAd.load(getContext(), unitId, new AdRequest.Builder().build(),
        //       new InterstitialAdLoadCallback() {
        //           @Override public void onAdLoaded(InterstitialAd ad) {
        //               ad.setFullScreenContentCallback(new FullScreenContentCallback() {
        //                   @Override public void onAdDismissedFullScreenContent() { ... }
        //               });
        //               ad.show(getActivity());
        //           }
        //           @Override public void onAdFailedToLoad(LoadAdError e) { ... }
        //       });
        // ------------------------------------------------------------

        // 无 SDK 时直接回调，保证 App 流程不中断
        JSObject ret = new JSObject();
        ret.put("shown", false);
        ret.put("reason", "sdk_not_integrated");
        call.resolve(ret);
    }

    // ==================== 激励视频 ====================

    @PluginMethod
    public void showRewarded(PluginCall call) {
        String unitId = call.getString("unitId", "");
        Log.i(TAG, "showRewarded unit=" + unitId);

        // ------------------------------------------------------------
        // TODO: 接入真实激励视频
        // ------------------------------------------------------------
        // 【AdMob】
        //   RewardedAd.load(getContext(), unitId, new AdRequest.Builder().build(),
        //       new RewardedAdLoadCallback() {
        //           @Override public void onAdLoaded(RewardedAd ad) {
        //               ad.setFullScreenContentCallback(new FullScreenContentCallback() {
        //                   @Override public void onAdDismissedFullScreenContent() {
        //                       // 根据是否获得奖励回调 JS
        //                   }
        //               });
        //               ad.show(getActivity(), rewardItem -> {
        //                   emitEvent("rewardedCompleted", new JSObject());
        //               });
        //           }
        //       });
        // ------------------------------------------------------------

        // 未接入 SDK：立即返回「未看完」，由 JS 层降级处理
        emitEvent("rewardedSkipped", new JSObject());
        call.resolve();
    }

    // ==================== 原生广告 ====================

    @PluginMethod
    public void loadNative(PluginCall call) {
        String unitId = call.getString("unitId", "");
        String containerId = call.getString("containerId", "");
        Log.i(TAG, "loadNative unit=" + unitId + " container=" + containerId);
        // TODO: 加载原生广告并渲染到 WebView 对应区域
        call.resolve();
    }

    // ==================== 开屏广告 ====================

    @PluginMethod
    public void showSplash(PluginCall call) {
        String unitId = call.getString("unitId", "");
        Log.i(TAG, "showSplash unit=" + unitId);
        // TODO: 开屏广告一般在 App 启动时展示（SplashActivity）
        call.resolve();
    }

    // ==================== 事件回传 ====================

    /**
     * JS 侧调用：把 Web 事件同步到原生（可选，用于统计）
     */
    @PluginMethod
    public void emit(PluginCall call) {
        String event = call.getString("event", "");
        Log.d(TAG, "event from JS: " + event);
        call.resolve();
    }

    /** 原生 -> JS 事件推送 */
    private void emitEvent(String eventName, JSObject payload) {
        JSObject data = new JSObject();
        data.put("event", eventName);
        data.put("payload", payload);
        notifyListeners("adEvent", data);
    }

    private void notifyInitResult(boolean ok) {
        JSObject data = new JSObject();
        data.put("event", ok ? "initialized" : "initFailed");
        notifyListeners("adEvent", data);
    }
}