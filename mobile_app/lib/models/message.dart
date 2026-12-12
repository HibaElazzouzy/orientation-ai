class Message {
  final String content;
  final bool isUser;
  final DateTime timestamp;
  final List<String> sources;

  Message({
    required this.content,
    required this.isUser,
    DateTime? timestamp,
    this.sources = const [],
  }) : timestamp = timestamp ?? DateTime.now();

  factory Message.fromJson(Map<String, dynamic> json) {
    return Message(
      content: json['content'] as String? ?? '',
      isUser: json['role'] == 'user',
      timestamp: DateTime.tryParse(
        json['createdAt']?.toString() ?? '',
      ),
      sources: List<String>.from(json['sources'] ?? []),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'role': isUser ? 'user' : 'assistant',
      'content': content,
    };
  }
}