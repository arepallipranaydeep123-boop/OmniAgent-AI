package com.omniagent.omniagent_mobile

import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel

class MainActivity : FlutterActivity() {
    private val channel = "omniagent/apps"

    private val allowedApps = mapOf(
        "youtube" to "com.google.android.youtube",
        "gmail" to "com.google.android.gm",
        "instagram" to "com.instagram.android",
        "maps" to "com.google.android.apps.maps",
    )

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)

        MethodChannel(
            flutterEngine.dartExecutor.binaryMessenger,
            channel,
        ).setMethodCallHandler { call, result ->
            if (call.method != "openApp") {
                result.notImplemented()
                return@setMethodCallHandler
            }

            val name = call.argument<String>("name")
            val packageName = name?.let(allowedApps::get)

            if (packageName == null) {
                result.success(false)
                return@setMethodCallHandler
            }

            val intent = packageManager.getLaunchIntentForPackage(packageName)

            if (intent == null) {
                result.success(false)
            } else {
                try {
                    startActivity(intent)
                    result.success(true)
                } catch (e: Exception) {
                    result.success(false)
                }
            }
        }
    }
}
