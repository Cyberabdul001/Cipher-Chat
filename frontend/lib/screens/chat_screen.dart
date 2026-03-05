# frontend/lib/screens/chat_screen.dart
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../models/message.dart';
import '../services/websocket_service.dart';
import '../services/encryption_service.dart';
import '../theme/app_theme.dart';

/// Chat Screen - Core messaging UI with Whisper support
///
/// Features:
/// - Display messages in a chat thread
/// - Send regular messages
/// - Send whisper messages to selected group members (GROUP ONLY)
/// - Show read receipts
/// - Display message status (sent/delivered/read)
class ChatScreen extends StatefulWidget {
  final Chat chat;
  final String currentUserId;
  final List<GroupMember>? groupMembers; // Null for private chats

  const ChatScreen({
    Key? key,
    required this.chat,
    required this.currentUserId,
    this.groupMembers,
  }) : super(key: key);

  @override
  State<ChatScreen> createState() => _ChatScreenState();
}

class _ChatScreenState extends State<ChatScreen> {
  late TextEditingController _messageController;
  late WebSocketService _webSocketService;
  late EncryptionService _encryptionService;
  
  final List<Message> _messages = [];
  bool _isWhisperMode = false;
  List<String> _selectedWhisperRecipients = [];
  bool _showRecipientSelector = false;

  @override
  void initState() {
    super.initState();
    _messageController = TextEditingController();
    
    // Initialize services (in real app, inject via Provider)
    _webSocketService = WebSocketService(
      userId: widget.currentUserId,
      token: 'your-jwt-token',
      serverUrl: 'ws://localhost:8000',
    );
    
    _encryptionService = EncryptionService();
  }

  @override
  void dispose() {
    _messageController.dispose();
    super.dispose();
  }

  /// Toggle whisper mode (group chats only)
  void _toggleWhisperMode() {
    if (widget.chat.chatType != 'group') {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Whisper mode only works in groups')),
      );
      return;
    }

    setState(() {
      _isWhisperMode = !_isWhisperMode;
      if (!_isWhisperMode) {
        _selectedWhisperRecipients.clear();
      }
    });
  }

  /// Send a message (regular or whisper based on mode)
  void _sendMessage() {
    if (_messageController.text.isEmpty) return;

    final messageText = _messageController.text;

    // Encrypt message (simplified - in real app, use recipient's public key)
    final encryptedContent = _encryptionService.encryptMessage(
      messageText,
      'recipient-public-key-pem',
    );

    if (_isWhisperMode && _selectedWhisperRecipients.isNotEmpty) {
      _sendWhisperMessage(encryptedContent);
    } else {
      _sendRegularMessage(encryptedContent);
    }

    _messageController.clear();
    setState(() {
      _isWhisperMode = false;
      _selectedWhisperRecipients.clear();
      _showRecipientSelector = false;
    });
  }

  /// Send a regular message (visible to all chat members)
  void _sendRegularMessage(String encryptedContent) {
    _webSocketService.sendMessage(
      chatId: widget.chat.id,
      encryptedContent: encryptedContent,
      messageType: 'text',
    );

    final message = Message(
      id: const Uuid().v4(),
      chatId: widget.chat.id,
      senderId: widget.currentUserId,
      encryptedContent: encryptedContent,
      createdAt: DateTime.now(),
      status: 'sent',
    );

    setState(() {
      _messages.insert(0, message);
    });
  }

  /// Send a whisper message (visible only to selected recipients)
  /// ⭐ KEY FEATURE: Selective messaging within a group
  void _sendWhisperMessage(String encryptedContent) {
    if (_selectedWhisperRecipients.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Select at least one recipient')),
      );
      return;
    }

    try {
      _webSocketService.sendWhisperMessage(
        chatId: widget.chat.id,
        groupId: widget.chat.groupId!,
        encryptedContent: encryptedContent,
        recipientIds: _selectedWhisperRecipients,
        messageType: 'text',
      );

      final message = Message.createWhisper(
        chatId: widget.chat.id,
        senderId: widget.currentUserId,
        encryptedContent: encryptedContent,
        recipientIds: _selectedWhisperRecipients,
      );

      setState(() {
        _messages.insert(0, message);
      });

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('Whisper sent to ${_selectedWhisperRecipients.length} members'),
          backgroundColor: Colors.teal[400],
        ),
      );
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error: $e')),
      );
    }
  }

  /// Show recipient selector for whisper messages
  void _showWhisperRecipientSelector() {
    if (widget.groupMembers == null || widget.groupMembers!.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('No group members available')),
      );
      return;
    }

    showDialog(
      context: context,
      builder: (context) => WhisperRecipientSelectorDialog(
        groupMembers: widget.groupMembers!,
        currentUserId: widget.currentUserId,
        onSelectionChanged: (selected) {
          setState(() {
            _selectedWhisperRecipients = selected;
          });
          Navigator.pop(context);
        },
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('Chat'),
            if (_isWhisperMode)
              Text(
                'Whisper: ${_selectedWhisperRecipients.length} recipient(s)',
                style: const TextStyle(fontSize: 12),
              ),
          ],
        ),
        backgroundColor: AppTheme.primaryColor,
        elevation: 0,
        actions: [
          if (widget.chat.chatType == 'group')
            Tooltip(
              message: 'Toggle Whisper Mode',
              child: IconButton(
                icon: Icon(
                  _isWhisperMode ? Icons.lock : Icons.lock_open,
                  color: _isWhisperMode ? Colors.yellow : Colors.white,
                ),
                onPressed: _toggleWhisperMode,
              ),
            ),
        ],
      ),
      body: Column(
        children: [
          // ====== Whisper Recipient Selector ======
          if (_isWhisperMode)
            Container(
              color: Colors.amber[50],
              padding: const EdgeInsets.all(12),
              child: Row(
                children: [
                  const Icon(Icons.info, size: 20, color: Colors.orange),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Text(
                          'Whisper Mode Active',
                          style: TextStyle(
                            fontWeight: FontWeight.bold,
                            color: Colors.orange,
                          ),
                        ),
                        Text(
                          _selectedWhisperRecipients.isEmpty
                              ? 'Tap "Select Recipients" to choose who sees this message'
                              : 'Sending to ${_selectedWhisperRecipients.length} member(s)',
                          style: const TextStyle(fontSize: 12),
                        ),
                      ],
                    ),
                  ),
                  ElevatedButton(
                    onPressed: _showWhisperRecipientSelector,
                    style: ElevatedButton.styleFrom(
                      backgroundColor: Colors.orange,
                    ),
                    child: const Text('Select Recipients'),
                  ),
                ],
              ),
            ),

          // ====== Message List ======
          Expanded(
            child: ListView.builder(
              reverse: true,
              itemCount: _messages.length,
              itemBuilder: (context, index) {
                final message = _messages[index];
                final isSender = message.senderId == widget.currentUserId;

                return MessageBubble(
                  message: message,
                  isSender: isSender,
                  isWhisper: message.isWhisper,
                );
              },
            ),
          ),

          // ====== Message Input ======
          _buildMessageInput(),
        ],
      ),
    );
  }

  /// Build message input area
  Widget _buildMessageInput() {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Theme.of(context).scaffoldBackgroundColor,
        border: Border(
          top: BorderSide(color: Colors.grey[300]!),
        ),
      ),
      child: Row(
        children: [
          // Whisper mode indicator
          if (_isWhisperMode && _selectedWhisperRecipients.isNotEmpty)
            Container(
              margin: const EdgeInsets.only(right: 8),
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
              decoration: BoxDecoration(
                color: Colors.teal[200],
                borderRadius: BorderRadius.circular(12),
              ),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const Icon(Icons.lock, size: 14),
                  const SizedBox(width: 4),
                  Text(
                    '${_selectedWhisperRecipients.length}',
                    style: const TextStyle(fontSize: 12, fontWeight: FontWeight.bold),
                  ),
                ],
              ),
            ),

          // Message input field
          Expanded(
            child: TextField(
              controller: _messageController,
              decoration: InputDecoration(
                hintText: _isWhisperMode
                    ? 'Private message (${_selectedWhisperRecipients.length} selected)...'
                    : 'Type a message...',
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(24),
                  borderSide: BorderSide(color: Colors.grey[300]!),
                ),
                contentPadding: const EdgeInsets.symmetric(
                  horizontal: 16,
                  vertical: 12,
                ),
              ),
              onSubmitted: (_) => _sendMessage(),
            ),
          ),

          const SizedBox(width: 8),

          // Send button
          CircleAvatar(
            backgroundColor: AppTheme.primaryColor,
            child: IconButton(
              icon: const Icon(Icons.send, color: Colors.white),
              onPressed: _sendMessage,
            ),
          ),
        ],
      ),
    );
  }
}

/// Message bubble widget
class MessageBubble extends StatelessWidget {
  final Message message;
  final bool isSender;
  final bool isWhisper;

  const MessageBubble({
    Key? key,
    required this.message,
    required this.isSender,
    required this.isWhisper,
  }) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return Align(
      alignment: isSender ? Alignment.centerRight : Alignment.centerLeft,
      child: Container(
        margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
        child: Column(
          crossAxisAlignment:
              isSender ? CrossAxisAlignment.end : CrossAxisAlignment.start,
          children: [
            // Whisper indicator
            if (isWhisper)
              Padding(
                padding: const EdgeInsets.only(bottom: 4),
                child: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Icon(Icons.lock, size: 12, color: Colors.teal[300]),
                    const SizedBox(width: 4),
                    Text(
                      'Whisper Message',
                      style: TextStyle(
                        fontSize: 11,
                        color: Colors.teal[300],
                        fontStyle: FontStyle.italic,
                      ),
                    ),
                  ],
                ),
              ),

            // Message bubble
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
              decoration: BoxDecoration(
                color: isSender
                    ? AppTheme.primaryColor
                    : Colors.grey[200],
                borderRadius: BorderRadius.circular(12),
                border: isWhisper
                    ? Border.all(color: Colors.teal[300]!, width: 2)
                    : null,
              ),
              child: Text(
                message.encryptedContent.length > 50
                    ? '${message.encryptedContent.substring(0, 50)}...'
                    : message.encryptedContent,
                style: TextStyle(
                  color: isSender ? Colors.white : Colors.black,
                ),
              ),
            ),

            // Message status
            Padding(
              padding: const EdgeInsets.only(top: 4),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Text(
                    message.createdAt.toString().split('.')[0],
                    style: const TextStyle(fontSize: 10, color: Colors.grey),
                  ),
                  if (isSender) ...[
                    const SizedBox(width: 4),
                    Icon(
                      message.status == 'read'
                          ? Icons.done_all
                          : Icons.done,
                      size: 14,
                      color: message.status == 'read'
                          ? Colors.blue
                          : Colors.grey,
                    ),
                  ],
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

/// Whisper Recipient Selector Dialog
class WhisperRecipientSelectorDialog extends StatefulWidget {
  final List<GroupMember> groupMembers;
  final String currentUserId;
  final Function(List<String>) onSelectionChanged;

  const WhisperRecipientSelectorDialog({
    Key? key,
    required this.groupMembers,
    required this.currentUserId,
    required this.onSelectionChanged,
  }) : super(key: key);

  @override
  State<WhisperRecipientSelectorDialog> createState() =>
      _WhisperRecipientSelectorDialogState();
}

class _WhisperRecipientSelectorDialogState
    extends State<WhisperRecipientSelectorDialog> {
  late Set<String> _selected;

  @override
  void initState() {
    super.initState();
    _selected = {};
  }

  @override
  Widget build(BuildContext context) {
    // Filter out sender from the list
    final selectableMembers = widget.groupMembers
        .where((member) => member.userId != widget.currentUserId)
        .toList();

    return AlertDialog(
      title: Row(
        children: [
          const Icon(Icons.lock, color: Colors.teal),
          const SizedBox(width: 8),
          const Text('Select Whisper Recipients'),
        ],
      ),
      content: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Text(
            'Choose members who will see this message',
            style: Theme.of(context).textTheme.bodySmall,
          ),
          const SizedBox(height: 16),
          Expanded(
            child: ListView.builder(
              itemCount: selectableMembers.length,
              itemBuilder: (context, index) {
                final member = selectableMembers[index];
                final isSelected = _selected.contains(member.userId);

                return CheckboxListTile(
                  title: Text(member.userId),
                  subtitle: Text(
                    member.role == 'admin' ? 'Admin' : 'Member',
                    style: const TextStyle(fontSize: 12),
                  ),
                  value: isSelected,
                  onChanged: (value) {
                    setState(() {
                      if (value == true) {
                        _selected.add(member.userId);
                      } else {
                        _selected.remove(member.userId);
                      }
                    });
                  },
                );
              },
            ),
          ),
          Padding(
            padding: const EdgeInsets.only(top: 16),
            child: Text(
              '${_selected.length} selected',
              style: TextStyle(
                fontWeight: FontWeight.bold,
                color: _selected.isEmpty ? Colors.red : Colors.green,
              ),
            ),
          ),
        ],
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.pop(context),
          child: const Text('Cancel'),
        ),
        ElevatedButton(
          onPressed: _selected.isEmpty
              ? null
              : () {
                  widget.onSelectionChanged(_selected.toList());
                },
          child: const Text('Confirm'),
        ),
      ],
    );
  }
}
