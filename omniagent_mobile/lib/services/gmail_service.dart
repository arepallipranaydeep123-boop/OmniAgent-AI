import 'dart:convert';

import 'package:http/http.dart' as http;

import '../config/api_config.dart';
import 'api_service.dart';

class GmailService {
  static Map<String, String> get _headers {
    final token = ApiService.accessToken;

    if (token == null || token.isEmpty) {
      throw Exception('Please login first');
    }

    return {
      'Content-Type': 'application/json',
      'Authorization': 'Bearer $token',
    };
  }

  static Future<Map<String, dynamic>> connectGmail() async {
    final response = await http
        .post(
          Uri.parse('${ApiConfig.baseUrl}/api/v1/gmail/connect'),
          headers: _headers,
        )
        .timeout(const Duration(seconds: 30));

    return _decodeResponse(response);
  }

  static Future<Map<String, dynamic>> getGmailStatus() async {
    final response = await http
        .get(
          Uri.parse('${ApiConfig.baseUrl}/api/v1/gmail/status'),
          headers: _headers,
        )
        .timeout(const Duration(seconds: 30));

    return _decodeResponse(response);
  }

  static Future<Map<String, dynamic>> getGmailMessages() async {
    final response = await http
        .get(
          Uri.parse('${ApiConfig.baseUrl}/api/v1/gmail/messages'),
          headers: _headers,
        )
        .timeout(const Duration(seconds: 120));

    return _decodeResponse(response);
  }

  static Future<Map<String, dynamic>> disconnectGmail() async {
    final response = await http
        .delete(
          Uri.parse('${ApiConfig.baseUrl}/api/v1/gmail/disconnect'),
          headers: _headers,
        )
        .timeout(const Duration(seconds: 30));

    return _decodeResponse(response);
  }

  static Future<Map<String, dynamic>> _decodeResponse(
    http.Response response,
  ) async {
    if (response.statusCode == 401) {
      await ApiService.logout();
      throw Exception('Session expired. Please login again.');
    }

    dynamic decoded;

    try {
      decoded = jsonDecode(response.body);
    } catch (_) {
      throw Exception(
        'Gmail request failed: ${response.statusCode} - Invalid response',
      );
    }

    if (response.statusCode < 200 || response.statusCode >= 300) {
      final detail = decoded is Map ? decoded['detail']?.toString() : null;
      throw Exception(
        'Gmail request failed: ${response.statusCode}'
        '${detail == null ? '' : ' - $detail'}',
      );
    }

    if (decoded is! Map) {
      throw Exception('Gmail request failed: Invalid response');
    }

    return Map<String, dynamic>.from(decoded);
  }
}
