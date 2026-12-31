import 'dart:convert';

import 'package:http/http.dart' as http;

import 'session_storage.dart';

class ApiService {
  static const String baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'https://omniagent-ai-1-jazf.onrender.com',
  );

  static const String chatPath = '/api/v1/command';

  static String? accessToken;

  // User login
  static Future<void> login(String email, String password) async {
    final response = await http
        .post(
          Uri.parse('$baseUrl/api/v1/auth/login'),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({'email': email, 'password': password}),
        )
        .timeout(const Duration(seconds: 30));

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);

      final token = data['access_token'];

      if (token is! String || token.isEmpty) {
        throw Exception('Access token missing');
      }

      accessToken = token;

      final refreshToken = data['refresh_token'];

      if (refreshToken is String && refreshToken.isNotEmpty) {
        await SessionStorage.saveRefreshToken(refreshToken);
      }
    } else {
      throw Exception('Login failed: ${response.statusCode}');
    }
  }

  static Future<bool> refreshSession() async {
    final refreshToken = await SessionStorage.getRefreshToken();

    if (refreshToken == null) {
      return false;
    }

    final response = await http
        .post(
          Uri.parse('$baseUrl/api/v1/auth/refresh'),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({'refresh_token': refreshToken}),
        )
        .timeout(const Duration(seconds: 120));

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);

      final newAccessToken = data['access_token'];
      final newRefreshToken = data['refresh_token'];

      if (newAccessToken is! String || newRefreshToken is! String) {
        throw Exception('Invalid session response');
      }

      await SessionStorage.saveRefreshToken(newRefreshToken);

      accessToken = newAccessToken;

      return true;
    }

    if (response.statusCode == 400 || response.statusCode == 401) {
      await logout();
      return false;
    }

    throw Exception('Session refresh failed: ${response.statusCode}');
  }

  // Execute AI command
  static Future<String> sendMessage(String message) async {
    if (accessToken == null) {
      throw Exception('Please login first');
    }

    final response = await http
        .post(
          Uri.parse('$baseUrl$chatPath'),
          headers: {
            'Content-Type': 'application/json',
            'Authorization': 'Bearer $accessToken',
          },
          body: jsonEncode({
            'command': message,
            'language': 'auto',
            'save_history': true,
          }),
        )
        .timeout(const Duration(seconds: 120));

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);

      return (data['message'] ?? 'No AI response received').toString();
    }

    if (response.statusCode == 401) {
      await logout();

      throw Exception('Session expired. Please login again.');
    }

    String detail = 'Unknown error';

    try {
      final data = jsonDecode(response.body);
      detail = data['detail']?.toString() ?? detail;
    } catch (_) {}

    throw Exception(
      'AI request failed: '
      '${response.statusCode} - $detail',
    );
  }

  // Logout
  static Future<void> logout() async {
    accessToken = null;
    await SessionStorage.clear();
  }
}
