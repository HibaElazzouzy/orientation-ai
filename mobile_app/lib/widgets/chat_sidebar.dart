import 'package:flutter/material.dart';

import '../models/conversation.dart';
import '../theme/app_theme.dart';

class ChatSidebar extends StatelessWidget {
  final List<Conversation> conversations;
  final String? selectedId;
  final bool isBusy;
  final bool isLoading;
  final VoidCallback onNewChat;
  final VoidCallback onRefresh;
  final ValueChanged<Conversation> onSelect;
  final ValueChanged<Conversation> onRename;
  final ValueChanged<Conversation> onDelete;

  const ChatSidebar({
    super.key,
    required this.conversations,
    required this.selectedId,
    required this.isBusy,
    required this.isLoading,
    required this.onNewChat,
    required this.onRefresh,
    required this.onSelect,
    required this.onRename,
    required this.onDelete,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      width: 280,
      color: AppTheme.sidebar,
      child: SafeArea(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Padding(
              padding: EdgeInsets.all(22),
              child: Row(
                children: [
                  Icon(
                    Icons.school_rounded,
                    color: AppTheme.primary,
                    size: 30,
                  ),
                  SizedBox(width: 12),
                  Expanded(
                    child: Text(
                      'Orientation AI',
                      style: TextStyle(
                        fontSize: 19,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                ],
              ),
            ),

            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 14),
              child: SizedBox(
                width: double.infinity,
                child: ElevatedButton.icon(
                  onPressed: isBusy ? null : onNewChat,
                  icon: const Icon(Icons.edit_square),
                  label: const Text('Nouvelle conversation'),
                ),
              ),
            ),

            const SizedBox(height: 22),

            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 18),
              child: Row(
                children: [
                  const Expanded(
                    child: Text(
                      'HISTORIQUE',
                      style: TextStyle(
                        fontSize: 11,
                        fontWeight: FontWeight.bold,
                        letterSpacing: 1.4,
                        color: AppTheme.textSecondary,
                      ),
                    ),
                  ),
                  IconButton(
                    tooltip: 'Actualiser',
                    onPressed: isBusy || isLoading
                        ? null
                        : onRefresh,
                    icon: const Icon(Icons.refresh, size: 19),
                  ),
                ],
              ),
            ),

            Expanded(
              child: isLoading && conversations.isEmpty
                  ? const Center(
                      child: CircularProgressIndicator(),
                    )
                  : conversations.isEmpty
                      ? const Center(
                          child: Padding(
                            padding: EdgeInsets.all(20),
                            child: Text(
                              'Aucune conversation enregistrée.',
                              textAlign: TextAlign.center,
                              style: TextStyle(
                                color: AppTheme.textSecondary,
                                fontSize: 13,
                              ),
                            ),
                          ),
                        )
                      : ListView.builder(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 10,
                          ),
                          itemCount: conversations.length,
                          itemBuilder: (context, index) {
                            final conversation =
                                conversations[index];

                            final selected =
                                conversation.id == selectedId;

                            return Padding(
                              padding: const EdgeInsets.only(
                                bottom: 4,
                              ),
                              child: ListTile(
                                enabled: !isBusy,
                                selected: selected,
                                selectedTileColor:
                                    AppTheme.softGreen,
                                shape: RoundedRectangleBorder(
                                  borderRadius:
                                      BorderRadius.circular(12),
                                ),
                                leading: const Icon(
                                  Icons.chat_bubble_outline,
                                  size: 18,
                                ),
                                title: Text(
                                  conversation.title,
                                  maxLines: 1,
                                  overflow: TextOverflow.ellipsis,
                                  style: const TextStyle(
                                    fontSize: 13,
                                  ),
                                ),
                                onTap: isBusy
                                    ? null
                                    : () => onSelect(conversation),
                                trailing: PopupMenuButton<String>(
                                  enabled: !isBusy,
                                  icon: const Icon(
                                    Icons.more_horiz,
                                    size: 20,
                                  ),
                                  onSelected: (value) {
                                    if (value == 'rename') {
                                      onRename(conversation);
                                    } else {
                                      onDelete(conversation);
                                    }
                                  },
                                  itemBuilder: (_) => const [
                                    PopupMenuItem(
                                      value: 'rename',
                                      child: Text('Renommer'),
                                    ),
                                    PopupMenuItem(
                                      value: 'delete',
                                      child: Text(
                                        'Supprimer',
                                        style: TextStyle(
                                          color: Colors.red,
                                        ),
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                            );
                          },
                        ),
            ),

            const Divider(),

            const Padding(
              padding: EdgeInsets.all(18),
              child: Row(
                children: [
                  CircleAvatar(
                    backgroundColor: AppTheme.softGreen,
                    child: Icon(
                      Icons.person_outline,
                      color: AppTheme.primary,
                    ),
                  ),
                  SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment:
                          CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Espace étudiant',
                          style: TextStyle(
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                        Text(
                          'Assistant post-bac',
                          style: TextStyle(
                            fontSize: 12,
                            color: AppTheme.textSecondary,
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}