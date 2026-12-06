# 编程学习 · Android 移动端

九语言编程学习 App（C++ / Python / C# / Java / JavaScript / Go / PHP / HTML / CSS），
基于 Capacitor 8 + WebView，内置完整广告适配层，支持国内/海外应用商店发布。

## 快速开始

### 环境要求
- JDK 17+（推荐 21）
- Android SDK：platform 36、build-tools 34/35
- Node.js 18+

### 构建步骤
```bash
# 1. 安装依赖（首次）
npm install

# 2. 修改前端后同步到原生工程
npm run sync

# 3. 构建 APK（在 android/ 目录）
cd android
gradlew.bat assembleDebug     # 调试包
gradlew.bat assembleRelease   # 正式包（需签名配置）

# 4. 安装到设备/模拟器
adb install -r app\build\outputs\apk\debug\app-debug.apk
```

## 项目结构

```
mobile/
├── www/                  # Web 前端（WebView 加载）
│   ├── index.html        # 入口
│   ├── css/app.css       # 移动端样式
│   ├── js/app.js         # 应用逻辑（路由/课程/检查/AI）
│   ├── js/ads.js         # ★ 广告适配层（5种广告形态/多联盟）
│   └── data/*.json       # 202 节课程数据（9语言）
├── android/              # Capacitor 原生工程
│   ├── app/src/main/java/com/aicpp/learning/
│   │   ├── MainActivity.java
│   │   └── AdBridgePlugin.java   # ★ 广告原生桥接（SDK接入点）
│   └── app/build.gradle          # 广告SDK依赖位（已注释待启用）
├── docs/                 # 文档
│   ├── 上架发布指南.md    # ★ 备案/软著/商店上架全流程
│   ├── 隐私政策.md       # 可直接部署为网页
│   ├── 用户协议.md
│   └── icon-preview.png  # 应用图标
└── tools/                # 辅助脚本（本地服务/截图测试）
```

## 广告接入（核心）

三层架构，业务代码零改动即可切换联盟：

```
www/js/ads.js (JS统一接口)
      ↓ Capacitor Plugin
android/.../AdBridgePlugin.java (原生桥接)
      ↓ TODO 标记处填入
真实广告 SDK (AdMob / 穿山甲 / 优量汇)
```

支持的广告形态：
- `banner` 横幅 · `interstitial` 插屏 · `rewarded` 激励视频
- `native` 原生 · `splash` 开屏

已内置的合规机制：
- 隐私同意前不初始化任何 SDK
- 个性化广告开关 / 儿童模式
- 插屏冷却（默认 2 分钟）、激励视频每日上限

未接入真实 SDK 时自动降级为占位横幅，不影响调试。

## 已验证

- [x] APK 构建成功（4MB，targetSdk 36）
- [x] MuMu 模拟器安装启动正常（无崩溃）
- [x] 9 语言 202 课加载正常
- [x] 代码检查全链路可用（模板→检查→结果反馈）
- [x] 广告插件注册成功（logcat 确认）
- [x] 隐私同意 → 广告初始化门控生效
- [x] Web 端 Puppeteer UI 测试通过

## 发布前必做

1. 替换 `ads.js` 中的广告位 ID（XXXXXXXX 占位）
2. 在 `AdBridgePlugin.java` 填入真实 SDK 调用
3. `AndroidManifest.xml` 替换 AdMob App ID
4. 部署隐私政策到公网 URL
5. 申请软著 + 完成 App 备案（国内）
6. 生成正式签名（见 docs/上架发布指南.md）