class ApiConfig {
  static const String baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://localhost:5000',
  );

  static const String chatEndpoint = '$baseUrl/api/chat';

  static const String conversationsEndpoint =
      '$baseUrl/api/conversations';

  static const Duration timeout = Duration(seconds: 190);
}