import 'dart:convert';

import 'package:http/http.dart' as http;

import '../config/api_config.dart';
import '../models/conversation.dart';

class ConversationService {
  static const String _endpoint =
      ApiConfig.conversationsEndpoint;

  dynamic _decode(http.Response response) {
    if (response.statusCode < 200 ||
        response.statusCode >= 300) {
      throw Exception('Erreur : ${response.statusCode}');
    }

    final result = jsonDecode(
      utf8.decode(response.bodyBytes),
    );

    if (result['success'] != true) {
      throw Exception('Opération impossible.');
    }

    return result['data'];
  }

  Future<List<Conversation>> getConversations() async {
    final response = await http
        .get(Uri.parse(_endpoint))
        .timeout(ApiConfig.timeout);

    final data = _decode(response) as List;

    return data.map((item) {
      return Conversation.fromJson(
        Map<String, dynamic>.from(item),
      );
    }).toList();
  }

  Future<Conversation> getConversation(String id) async {
    final response = await http
        .get(Uri.parse('$_endpoint/$id'))
        .timeout(ApiConfig.timeout);

    return Conversation.fromJson(
      Map<String, dynamic>.from(_decode(response)),
    );
  }

  Future<void> renameConversation(
    String id,
    String title,
  ) async {
    final response = await http
        .patch(
          Uri.parse('$_endpoint/$id'),
          headers: {
            'Content-Type': 'application/json',
          },
          body: jsonEncode({'title': title}),
        )
        .timeout(ApiConfig.timeout);

    _decode(response);
  }

  Future<void> deleteConversation(String id) async {
    final response = await http
        .delete(Uri.parse('$_endpoint/$id'))
        .timeout(ApiConfig.timeout);

    _decode(response);
  }
}