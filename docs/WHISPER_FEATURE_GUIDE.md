# CipherChat - Whisper Feature Guide

## What is Whisper Mode?

**Whisper Mode** is a unique messaging feature in CipherChat that allows you to send private messages to specific group members while in a group chat.

### Key Characteristics

- **Group-Only Feature:** Only works in group chats (not private 1:1 messages)
- **Selective Visibility:** Message is visible ONLY to selected recipients
- **Invisible to Others:** Other group members have NO knowledge the message exists
- **Encrypted:** Messages are E2EE encrypted for selective recipients
- **No Trace:** Unselected members cannot see the message in history or chat

---

## Real-World Scenario

**Example: Project Team Group Chat**

```
Group: "Q1 Project Team" (20 members)
Members: Project Manager, 5 Team Leads, 14 Contributors

Situation:
- Project Manager wants to send salary/promotion details
- Only relevant Team Leads should see it
- Other 15 contributors shouldn't know the message exists
```

**Traditional Group Chat Problem:**
- Send message → Everyone sees it or can infer it's there
- Create private chat → Still obvious something is happening
- Private 1:1 calls → Inefficient for multiple recipients

**With CipherChat Whisper:**
- Select 5 Team Leads as recipients
- Send message
- Message appears normally in PM's chat
- Appears in each Team Lead's chat
- Other 15 members see NOTHING
- Perfect discretion maintained

---

## Technical Implementation

### Backend Architecture

#### 1. Database Level

**Three-part system:**

```sql
-- Part 1: Regular message record
INSERT INTO messages (chat_id, sender_id, encrypted_content)
VALUES (group_chat_id, sender_id, encrypted_msg);
-- message_id: abc123

-- Part 2: Whisper recipient tracking
INSERT INTO whisper_recipients (message_id, recipient_user_id, status)
VALUES 
  (abc123, user_id_1, 'sent'),
  (abc123, user_id_2, 'sent'),
  (abc123, user_id_3, 'sent');

-- Part 3: Read receipts (only for whisper recipients)
INSERT INTO message_receipts (message_id, user_id, status)
VALUES
  (abc123, user_id_1, 'delivered');
```

#### 2. WebSocket Flow

```
Client sends:
{
  "type": "whisper",
  "chat_id": "group_chat_uuid",
  "group_id": "group_uuid",
  "encrypted_content": "encrypted_message",
  "whisper_recipient_ids": [
    "user_1_uuid",
    "user_2_uuid",
    "user_3_uuid"
  ]
}

Backend (app/websockets/connection_manager.py):
1. Validate sender is group member
2. Validate all recipients are group members
3. Store message with chat_id
4. Create whisper_recipients records
5. Call manager.whisper_message(payload, chat_id, [user_1, user_2, user_3])

ConnectionManager.whisper_message():
- Loop through recipient_ids
- For each recipient who is online:
  - Find their WebSocket connection(s)
  - Send message directly
- For each recipient who is offline:
  - Message already in DB for later retrieval
  
Result:
- User 1, 2, 3: Receive message via WebSocket
- All other group members: No message sent, nothing queued
```

#### 3. Message Filtering

When fetching chat history, whisper messages are filtered:

```python
# In message_service.get_chat_messages()
for msg in all_messages:
    # Check if this is a whisper message
    whisper_recipients = db.query(WhisperRecipient).filter(
        WhisperRecipient.message_id == msg.id
    ).all()
    
    if has_whisper_recipients:
        # Only include this message if current user is in recipients
        if current_user_id NOT in recipient_ids:
            continue  # Skip this message entirely
    else:
        # Regular message, include for all chat members
        include_message()
```

### Frontend Architecture

#### 1. UI Components

**Chat Screen Key Elements:**

```
┌─────────────────────────────────────────┐
│  CipherChat - Project Team           🔒 │  ← Toggle Whisper Mode
├─────────────────────────────────────────┤
│                                         │
│  How are we doing on the deliverable?  │  ← Regular message
│  9:30 AM ✓✓                            │
│                                         │
│  ┌─ Whisper: 3 recipient(s) ────────┐ │
│  │ Select Recipients                 │ │
│  │ ☑ Alice (Team Lead)               │ │
│  │ ☑ Bob (Team Lead)                 │ │
│  │ ☑ Charlie (Team Lead)             │ │
│  └─────────────────────────────────────┘ │
│                                         │
│  🔒 Let's discuss the bonus pool      │  ← Whisper indicator
│     9:35 AM ✓✓ (only 3 see this)      │
│                                         │
│  ┌────────────────────────────────┐   │
│  │ 🔒 Whisper: 3 selected          │   │
│  │ [Select Recipients] [Send]     │   │
│  └────────────────────────────────┘   │
│                                         │
└─────────────────────────────────────────┘
```

**Whisper Mode Indicator:**
- 🔒 Lock icon when enabled
- Shows selected recipient count
- Highlight color (teal/blue) for distinction

#### 2. User Flow

```
1. User (in group chat):
   - Taps lock icon or "Whisper Mode" button
   - Mode toggles ON
   - Input shows "Whisper: 0 selected"

2. Compose message:
   - Type message text

3. Select recipients:
   - Tap "Select Recipients"
   - Dialog opens with group members
   - Current user excluded from list
   - User checkmarks desired recipients
   - Tap "Confirm"

4. Send:
   - Tap send button
   - Message sends only to selected users
   - Notification shows: "Whisper sent to X members"
   - Message appears in chat with lock icon

5. Other members:
   - No indication message was sent
   - No empty space or placeholder
   - Chat appears normal to them
```

#### 3. Message Display

```dart
// In chat_screen.dart

class MessageBubble extends StatelessWidget {
  final Message message;
  final bool isWhisper;
  
  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        // Whisper indicator (only shown to relevant users)
        if (isWhisper)
          Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(Icons.lock, color: Colors.teal),
              Text('Whisper Message'),
            ],
          ),
        
        // Message bubble with border if whisper
        Container(
          decoration: BoxDecoration(
            border: isWhisper 
              ? Border.all(color: Colors.teal, width: 2)
              : null,
          ),
          child: Text(message.content),
        ),
      ],
    );
  }
}
```

---

## Security Considerations

### 1. Encryption

- **Message Content:** E2EE with recipient's public key
- **Whisper List:** Stored on backend (authenticated endpoints only)
- **Transport:** WSS (WebSocket Secure) for all connections

### 2. Access Control

```python
# In websocket endpoint
if message_type == "whisper":
    # Validate sender is group member
    if not is_user_group_member(db, group_id, user_id):
        reject_message("Not a group member")
    
    # Validate all recipients are group members
    for recipient_id in whisper_recipient_ids:
        if not is_user_group_member(db, group_id, recipient_id):
            reject_message("Invalid recipient")
    
    # Cannot whisper to self
    if user_id in whisper_recipient_ids:
        whisper_recipient_ids.remove(user_id)
```

### 3. Audit & Compliance

- All whisper messages logged with timestamps
- Sender ID and recipient IDs tracked
- Can be audited for compliance purposes
- Not technically "off the record" at server level

### 4. Privacy Best Practices

- Group admin should have whisper capability
- Consider disabling for sensitive chats
- Document in user agreement
- Clear UI indicators to prevent misuse

---

## Advanced Use Cases

### 1. Business Communication
- HR discussions with specific departments
- Executive briefings
- Sales pipeline reviews with sales team leads

### 2. Gaming Communities
- Tournament bracket discussions
- Admin announcements to moderators
- Team strategy coordination

### 3. Academic Groups
- Professor comments to TAs only
- Peer review discussions
- Sensitive feedback on presentations

### 4. Family Groups
- Surprise party planning
- Financial discussions with specific family members
- Medical information sharing

---

## Configuration & Customization

### Disable Whisper for Specific Groups

```python
# Add field to groups table
ALTER TABLE groups ADD COLUMN allow_whisper BOOLEAN DEFAULT TRUE;

# In whisper handler
if not group.allow_whisper:
    raise error("Whisper mode not allowed in this group")
```

### Recipient Limit

```python
# Prevent abuse
MAX_WHISPER_RECIPIENTS = 100

if len(whisper_recipient_ids) > MAX_WHISPER_RECIPIENTS:
    raise error("Too many recipients for whisper message")
```

### Whisper History Toggle

```python
# Allow users to see if they were whispered to
user_whisper_history = db.query(Message).join(WhisperRecipient).filter(
    WhisperRecipient.recipient_user_id == current_user_id
)
```

---

## Testing Whisper Messages

### Unit Test Example (Python)

```python
async def test_whisper_message():
    # Setup
    group = await create_test_group()
    sender = await create_test_user()
    recipients = [await create_test_user() for _ in range(3)]
    
    # Create whisper
    message = await MessageService.create_whisper_message(
        db=db,
        sender_id=sender.id,
        message_data=WhisperMessageCreate(
            chat_id=group.chat_id,
            group_id=group.id,
            encrypted_content="secret",
            whisper_recipient_ids=[r.id for r in recipients]
        ),
        group_member_ids=[sender.id] + [r.id for r in recipients]
    )
    
    # Verify
    assert message.chat_id == group.chat_id
    
    # Verify recipients
    whisper_recipients = await db.execute(
        select(WhisperRecipient).where(
            WhisperRecipient.message_id == message.id
        )
    ).scalars().all()
    
    assert len(whisper_recipients) == 3
    assert set(r.recipient_user_id for r in whisper_recipients) == set(r.id for r in recipients)
    
    # Verify filtering
    visible_messages = await MessageService.get_chat_messages(
        db=db,
        chat_id=group.chat_id,
        user_id=sender.id
    )
    assert message in visible_messages
    
    # Non-recipient shouldn't see message
    stranger = await create_test_user()
    visible_to_stranger = await MessageService.get_chat_messages(
        db=db,
        chat_id=group.chat_id,
        user_id=stranger.id
    )
    assert message not in visible_to_stranger
```

### Manual Testing Checklist

- [ ] Can toggle whisper mode in group chat
- [ ] Selecting recipients works correctly
- [ ] Message only appears for selected users
- [ ] Other group members don't see notification
- [ ] Whisper messages show lock icon
- [ ] Read receipts only from actual recipients
- [ ] Works with multiple concurrent whispers
- [ ] Works when recipients are offline (queued)
- [ ] Cannot whisper in private chats
- [ ] Cannot whisper to non-group members

---

## Troubleshooting

### Message Not Appearing for Recipient
1. Check if recipient is online
2. Verify recipient is group member
3. Check WebSocket connection status
4. Look for encryption errors

### Sender Seeing All Messages
1. Sender should see selected whisper message
2. Confirm database has whisper_recipients entry
3. Check user_id in message content

### Performance with Large Groups
1. Whisper to max 100 recipients at once
2. Use pagination for member selection UI
3. Index whisper_recipients table on message_id

---

## Future Enhancements

- [ ] Whisper replies (private threads)
- [ ] Whisper reactions (emoji only to recipients)
- [ ] Scheduled whispers (send at specific time)
- [ ] Whisper expiration (auto-delete)
- [ ] Whisper signatures (proof of sending)
- [ ] Whisper forwarding rules (auto-relay to others)

---

**Whisper Mode is CipherChat's most powerful privacy feature. Use it responsibly!** 🔒
