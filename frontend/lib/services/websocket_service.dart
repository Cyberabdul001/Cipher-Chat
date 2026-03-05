# frontend/lib/services/websocket_service.dart
import 'dart:async';
import 'dart:convert';
import 'package:web_socket_channel/web_socket_channel.dart';
import 'package:uuid/uuid.dart';

class WebSocketService {
  late WebSocketChannel _channel;
  final String userId;
  final String token;
  final String serverUrl;
  
  final StreamController<Map<String, dynamic>> _messageStream =
      StreamController<Map<String, dynamic>>.broadcast();
  
  Stream<Map<String, dynamic>> get messages => _messageStream.stream;

  WebSocketService({
    required this.userId,
    required this.token,
    required this.serverUrl,
  });

  /// Connect to WebSocket server
  Future<void> connect() async {
    try {
      final wsUrl = serverUrl
          .replaceFirst('http', 'ws')
          .replaceFirst('https', 'wss');
      
      _channel = WebSocketChannel.connect(
        Uri.parse('$wsUrl/ws/$userId?token=$token'),
      );

      // Listen for incoming messages
      _channel.stream.listen(
        (message) {
          try {
            final data = jsonDecode(message);
            _messageStream.add(data);
          } catch (e) {
            print('Error parsing WebSocket message: $e');
          }
        },
        onError: (error) {
          print('WebSocket error: $error');
        },
        onDone: () {
          print('WebSocket connection closed');
        },
      );

      print('WebSocket connected for user: $userId');
    } catch (e) {
      print('Failed to connect WebSocket: $e');
      rethrow;
    }
  }

  /// Subscribe to a chat
  void subscribeToChat(String chatId) {
    _sendMessage({
      'type': 'subscribe',
      'chat_id': chatId,
    });
  }

  /// Unsubscribe from a chat
  void unsubscribeFromChat(String chatId) {
    _sendMessage({
      'type': 'unsubscribe',
      'chat_id': chatId,
    });
  }

  /// Send a regular message
  void sendMessage({
    required String chatId,
    required String encryptedContent,
    String messageType = 'text',
    String? fileUrl,
  }) {
    _sendMessage({
      'type': 'message',
      'chat_id': chatId,
      'encrypted_content': encryptedContent,
      'message_type': messageType,
      if (fileUrl != null) 'file_url': fileUrl,
    });
  }

  /// Send a whisper message (GROUP ONLY)
  /// ⭐ KEY FEATURE: Send message only to selected recipients
  void sendWhisperMessage({
    required String chatId,
    required String groupId,
    required String encryptedContent,
    required List<String> recipientIds,
    String messageType = 'text',
    String? fileUrl,
  }) {
    if (recipientIds.isEmpty) {
      throw ArgumentError('Whisper message must have at least one recipient');
    }

    _sendMessage({
      'type': 'whisper',
      'chat_id': chatId,
      'group_id': groupId,
      'encrypted_content': encryptedContent,
      'whisper_recipient_ids': recipientIds,
      'message_type': messageType,
      if (fileUrl != null) 'file_url': fileUrl,
    });

    print('[WHISPER] Sent whisper message to ${recipientIds.length} recipients');
  }

  /// Send typing indicator
  void sendTypingIndicator(String chatId) {
    _sendMessage({
      'type': 'typing',
      'chat_id': chatId,
    });
  }

  /// Update presence status
  void updatePresence(String status) {
    _sendMessage({
      'type': 'presence',
      'status': status,
    });
  }

  /// Internal: Send message through WebSocket
  void _sendMessage(Map<String, dynamic> message) {
    try {
      _channel.sink.add(jsonEncode(message));
    } catch (e) {
      print('Error sending message: $e');
    }
  }

  /// Disconnect from WebSocket
  void disconnect() {
    _channel.sink.close();
    _messageStream.close();
  }
}
