import 'message.dart';

class Conversation {
  final String id;
  final String title;
  final DateTime updatedAt;
  final List<Message> messages;

  Conversation({
    required this.id,
    required this.title,
    required this.updatedAt,
    this.messages = const [],
  });

  factory Conversation.fromJson(Map<String, dynamic> json) {
    return Conversation(
      id: json['_id'].toString(),
      title: json['title'] as String? ?? 'Nouvelle conversation',
      updatedAt: DateTime.tryParse(
        json['updatedAt']?.toString() ?? '',
      ) ?? DateTime.now(),
      messages: (json['messages'] as List? ?? [])
          .map<Message>(
            (item) => Message.fromJson(
              Map<String, dynamic>.from(item),
            ),
          )
          .toList(),
    );
  }
}