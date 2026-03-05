# frontend/lib/models/message.dart
import 'package:json_annotation/json_annotation.dart';
import 'package:uuid/uuid.dart';

part 'message.g.dart';

@JsonSerializable()
class Message {
  final String id;
  final String chatId;
  final String senderId;
  final String messageType; // 'text', 'image', 'file'
  final String encryptedContent;
  final String? fileUrl;
  final String status; // 'sent', 'delivered', 'read'
  final DateTime createdAt;
  final DateTime? expiresAt;
  final bool isDeleted;
  final bool isWhisper; // New field for whisper messages
  
  // For whisper messages: list of recipient IDs
  final List<String>? whisperRecipientIds;

  Message({
    required this.id,
    required this.chatId,
    required this.senderId,
    this.messageType = 'text',
    required this.encryptedContent,
    this.fileUrl,
    this.status = 'sent',
    required this.createdAt,
    this.expiresAt,
    this.isDeleted = false,
    this.isWhisper = false,
    this.whisperRecipientIds,
  });

  factory Message.fromJson(Map<String, dynamic> json) =>
      _$MessageFromJson(json);

  Map<String, dynamic> toJson() => _$MessageToJson(this);

  // Helper: Check if message is expired
  bool get isExpired =>
      expiresAt != null && DateTime.now().isAfter(expiresAt!);

  // Helper: Create whisper message
  static Message createWhisper({
    required String chatId,
    required String senderId,
    required String encryptedContent,
    required List<String> recipientIds,
    DateTime? expiresAt,
  }) {
    return Message(
      id: const Uuid().v4(),
      chatId: chatId,
      senderId: senderId,
      encryptedContent: encryptedContent,
      createdAt: DateTime.now(),
      expiresAt: expiresAt,
      isWhisper: true,
      whisperRecipientIds: recipientIds,
    );
  }
}

@JsonSerializable()
class Chat {
  final String id;
  final String chatType; // 'private', 'group'
  final String? groupId;
  final List<Message> messages;
  final DateTime createdAt;

  Chat({
    required this.id,
    required this.chatType,
    this.groupId,
    this.messages = const [],
    required this.createdAt,
  });

  factory Chat.fromJson(Map<String, dynamic> json) => _$ChatFromJson(json);
  Map<String, dynamic> toJson() => _$ChatToJson(this);
}

@JsonSerializable()
class Group {
  final String id;
  final String name;
  final String? description;
  final String? creatorId;
  final String? groupPictureUrl;
  final List<GroupMember> members;
  final DateTime createdAt;

  Group({
    required this.id,
    required this.name,
    this.description,
    this.creatorId,
    this.groupPictureUrl,
    this.members = const [],
    required this.createdAt,
  });

  factory Group.fromJson(Map<String, dynamic> json) => _$GroupFromJson(json);
  Map<String, dynamic> toJson() => _$GroupToJson(this);

  int get memberCount => members.length;
}

@JsonSerializable()
class GroupMember {
  final String id;
  final String userId;
  final String groupId;
  final String role; // 'admin', 'moderator', 'member'
  final DateTime joinedAt;

  GroupMember({
    required this.id,
    required this.userId,
    required this.groupId,
    this.role = 'member',
    required this.joinedAt,
  });

  factory GroupMember.fromJson(Map<String, dynamic> json) =>
      _$GroupMemberFromJson(json);
  Map<String, dynamic> toJson() => _$GroupMemberToJson(this);

  bool get isAdmin => role == 'admin';
}

@JsonSerializable()
class User {
  final String id;
  final String username;
  final String email;
  final String? fullName;
  final String? profilePictureUrl;
  final String? bio;
  final bool isOnline;
  final DateTime? lastSeen;
  final DateTime createdAt;

  User({
    required this.id,
    required this.username,
    required this.email,
    this.fullName,
    this.profilePictureUrl,
    this.bio,
    this.isOnline = false,
    this.lastSeen,
    required this.createdAt,
  });

  factory User.fromJson(Map<String, dynamic> json) => _$UserFromJson(json);
  Map<String, dynamic> toJson() => _$UserToJson(this);
}
