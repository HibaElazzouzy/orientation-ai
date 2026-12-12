import 'dart:convert';

import 'package:http/http.dart' as http;

import '../config/api_config.dart';
import '../models/message.dart';

class ChatResponse {
  final String conversationId;
  final Message message;

  ChatResponse({
    required this.conversationId,
    required this.message,
  });
}

class ChatService {
  Future<ChatResponse> sendMessage(
    String question, {
    String? conversationId,
  }) async {
    final response = await http
        .post(
          Uri.parse(ApiConfig.chatEndpoint),
          headers: {
            'Content-Type': 'application/json',
          },
          body: jsonEncode({
            'question': question,
            if (conversationId != null)
              'conversationId': conversationId,
          }),
        )
        .timeout(ApiConfig.timeout);

    if (response.statusCode != 200) {
      throw Exception(
        'Erreur serveur : ${response.statusCode}',
      );
    }

    final result = jsonDecode(
      utf8.decode(response.bodyBytes),
    );

    if (result['success'] != true) {
      throw Exception('Impossible de récupérer la réponse.');
    }

    final data = result['data'];
    final answer = data['answer'] as String? ?? '';
    final id = data['conversationId'] as String?;

    if (answer.trim().isEmpty || id == null || id.isEmpty) {
      throw Exception('Réponse du serveur invalide.');
    }

    return ChatResponse(
      conversationId: id,
      message: Message(
        content: answer,
        isUser: false,
        sources: List<String>.from(data['sources'] ?? []),
      ),
    );
  }
}