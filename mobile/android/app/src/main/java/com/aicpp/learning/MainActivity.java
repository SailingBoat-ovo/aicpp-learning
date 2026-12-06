package com.aicpp.learning;

import android.os.Bundle;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        // 注册广告桥接插件（必须在 super.onCreate 之前）
        registerPlugin(AdBridgePlugin.class);
        super.onCreate(savedInstanceState);
    }
}