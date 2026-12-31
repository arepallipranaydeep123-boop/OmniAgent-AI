import 'package:flutter_secure_storage/flutter_secure_storage.dart';

class SessionStorage {
  static const storage = FlutterSecureStorage();

  static Future<void> saveRefreshToken(
    String token,
  ) async {
    await storage.write(
      key: 'refresh_token',
      value: token,
    );
  }

  static Future<String?> getRefreshToken() async {
    return await storage.read(
      key: 'refresh_token',
    );
  }

  static Future<void> clear() async {
    await storage.delete(
      key: 'refresh_token',
    );
  }
}