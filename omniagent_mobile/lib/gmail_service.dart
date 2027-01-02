
import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

class GmailService {
  static const String baseUrl =
      'https://omniagent-ai-1-jazf.onrender.com';

  static const storage = FlutterSecureStorage();

  Future<String?> getToken() async {
    return await storage.read(key: 'session_token');
  }

  Future<Map<String, dynamic>> getStatus() async {
    final token = await getToken();

    if (token == null) {
      throw Exception('Please log in first');
    }

    final response = await http.get(
      Uri.parse('$baseUrl/api/v1/gmail/status'),
      headers: {
        'Authorization': 'Bearer $token',
        'Accept': 'application/json',
      },
    );

    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    }

    throw Exception(
      'Gmail status failed: ${response.statusCode}'
    );
  }

  Future<List<dynamic>> getEmails() async {
    final token = await getToken();

    if (token == null) {
      throw Exception('Please log in first');
    }

    final response = await http.get(
      Uri.parse('$baseUrl/api/v1/gmail/messages'),
      headers: {
        'Authorization': 'Bearer $token',
      },
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      return data['messages'] ?? [];
    }

    throw Exception(
      'Unable to load emails: ${response.statusCode}'
    );
  }
}
