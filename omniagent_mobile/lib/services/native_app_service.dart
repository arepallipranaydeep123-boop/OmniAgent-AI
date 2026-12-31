import 'package:flutter/services.dart';

class NativeAppService {

  static const channel =
      MethodChannel('omniagent/apps');

  static Future<bool> openApp(
    String name,
  ) async {
    try {
      return await channel.invokeMethod<bool>(
        'openApp',
        {'name': name},
      ) ?? false;

    } on PlatformException {
      return false;
    } on MissingPluginException {
      return false;
    }
  }
}