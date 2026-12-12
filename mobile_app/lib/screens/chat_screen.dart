import 'package:flutter/material.dart';

import '../models/message.dart';
import '../models/conversation.dart';
import '../services/chat_service.dart';
import '../services/conversation_service.dart';
import '../theme/app_theme.dart';
import '../widgets/chat_input.dart';
import '../widgets/chat_sidebar.dart';
import '../widgets/message_bubble.dart';

class ChatScreen extends StatefulWidget {
  final String? initialQuestion;

  const ChatScreen({
    super.key,
    this.initialQuestion,
  });

  @override
  State<ChatScreen> createState() => _ChatScreenState();
}

class _ChatScreenState extends State<ChatScreen> {
  final _chatService = ChatService();
  final _conversationService = ConversationService();
  final _scrollController = ScrollController();
  final _scaffoldKey = GlobalKey<ScaffoldState>();

  final List<Message> _messages = [];

  List<Conversation> _conversations = [];

  String? _conversationId;

  bool _isLoading = false;
  bool _isOpening = false;
  bool _isHistoryLoading = false;
  bool _showSidebar = true;

  bool get _isBusy => _isLoading || _isOpening;

  @override
  void initState() {
    super.initState();

    _loadConversations();

    final question = widget.initialQuestion;

    if (question != null && question.trim().isNotEmpty) {
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (mounted) _sendMessage(question);
      });
    }
  }

  Future<void> _loadConversations() async {
    if (_isHistoryLoading) return;

    setState(() => _isHistoryLoading = true);

    try {
      final conversations =
          await _conversationService.getConversations();

      if (!mounted) return;

      setState(() => _conversations = conversations);
    } catch (error) {
      debugPrint('Historique : $error');

      _showError('Impossible de charger l’historique.');
    } finally {
      if (mounted) {
        setState(() => _isHistoryLoading = false);
      }
    }
  }

  Future<void> _sendMessage(String question) async {
    question = question.trim();

    if (question.isEmpty || _isBusy) return;

    final userMessage = Message(
      content: question,
      isUser: true,
    );

    setState(() {
      _messages.add(userMessage);
      _isLoading = true;
    });

    _scrollToBottom();

    try {
      final response = await _chatService.sendMessage(
        question,
        conversationId: _conversationId,
      );

      if (!mounted) return;

      setState(() {
        _conversationId = response.conversationId;
        _messages.add(response.message);
      });

      await _loadConversations();
    } catch (error) {
      debugPrint('Chat : $error');

      if (!mounted) return;

      setState(() {
        _messages.remove(userMessage);
      });

      _showError(
        'Impossible de générer la réponse. Réessaie.',
      );
    } finally {
      if (mounted) {
        setState(() => _isLoading = false);
        _scrollToBottom();
      }
    }
  }

  void _newConversation() {
    if (_isBusy) return;

    _closeDrawer();

    setState(() {
      _conversationId = null;
      _messages.clear();
    });
  }

  Future<void> _openConversation(
    Conversation conversation,
  ) async {
    if (_isBusy) return;

    _closeDrawer();

    setState(() => _isOpening = true);

    try {
      final result = await _conversationService
          .getConversation(conversation.id);

      if (!mounted) return;

      setState(() {
        _conversationId = result.id;

        _messages
          ..clear()
          ..addAll(result.messages);
      });

      _scrollToBottom();
    } catch (error) {
      _showError('Impossible d’ouvrir cette conversation.');
    } finally {
      if (mounted) {
        setState(() => _isOpening = false);
      }
    }
  }

  Future<void> _renameConversation(
    Conversation conversation,
  ) async {
    if (_isBusy) return;

    final controller = TextEditingController(
      text: conversation.title,
    );

    final title = await showDialog<String>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: const Text('Renommer la conversation'),
        content: TextField(
          controller: controller,
          autofocus: true,
          maxLength: 100,
          decoration: const InputDecoration(
            hintText: 'Nouveau titre',
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(dialogContext),
            child: const Text('Annuler'),
          ),
          FilledButton(
            onPressed: () {
              Navigator.pop(
                dialogContext,
                controller.text.trim(),
              );
            },
            child: const Text('Enregistrer'),
          ),
        ],
      ),
    );

    controller.dispose();

    if (!mounted ||
        title == null ||
        title.isEmpty ||
        _isBusy) {
      return;
    }

    setState(() => _isOpening = true);

    try {
      await _conversationService.renameConversation(
        conversation.id,
        title,
      );

      await _loadConversations();
    } catch (error) {
      _showError('Impossible de renommer la conversation.');
    } finally {
      if (mounted) {
        setState(() => _isOpening = false);
      }
    }
  }

  Future<void> _deleteConversation(
    Conversation conversation,
  ) async {
    if (_isBusy) return;

    final confirmed = await showDialog<bool>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: const Text('Supprimer la conversation ?'),
        content: const Text(
          'Tous les messages de cette conversation '
          'seront définitivement supprimés.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(
              dialogContext,
              false,
            ),
            child: const Text('Annuler'),
          ),
          FilledButton(
            style: FilledButton.styleFrom(
              backgroundColor: Colors.red,
            ),
            onPressed: () => Navigator.pop(
              dialogContext,
              true,
            ),
            child: const Text('Supprimer'),
          ),
        ],
      ),
    );

    if (!mounted || confirmed != true || _isBusy) return;

    setState(() => _isOpening = true);

    try {
      await _conversationService.deleteConversation(
        conversation.id,
      );

      if (!mounted) return;

      if (_conversationId == conversation.id) {
        setState(() {
          _conversationId = null;
          _messages.clear();
        });
      }

      await _loadConversations();
    } catch (error) {
      _showError('Impossible de supprimer la conversation.');
    } finally {
      if (mounted) {
        setState(() => _isOpening = false);
      }
    }
  }

  void _closeDrawer() {
    if (_scaffoldKey.currentState?.isDrawerOpen == true) {
      _scaffoldKey.currentState?.closeDrawer();
    }
  }

  void _showError(String message) {
    if (!mounted) return;

    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(message)),
    );
  }

  void _scrollToBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (mounted && _scrollController.hasClients) {
        _scrollController.animateTo(
          _scrollController.position.maxScrollExtent,
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOut,
        );
      }
    });
  }

  @override
  void dispose() {
    _scrollController.dispose();
    super.dispose();
  }

  Widget _buildSidebar() {
    return ChatSidebar(
      conversations: _conversations,
      selectedId: _conversationId,
      isBusy: _isBusy,
      isLoading: _isHistoryLoading,
      onNewChat: _newConversation,
      onRefresh: _loadConversations,
      onSelect: _openConversation,
      onRename: _renameConversation,
      onDelete: _deleteConversation,
    );
  }

  @override
  Widget build(BuildContext context) {
    final isDesktop =
        MediaQuery.sizeOf(context).width >= 900;

    return Scaffold(
      key: _scaffoldKey,
      drawer: isDesktop
          ? null
          : Drawer(
              width: 290,
              child: _buildSidebar(),
            ),
      body: Row(
        children: [
          if (isDesktop && _showSidebar) ...[
            _buildSidebar(),
            const VerticalDivider(width: 1),
          ],

          Expanded(
            child: SafeArea(
              child: Column(
                children: [
                  _buildHeader(isDesktop),

                  const Divider(height: 1),

                  Expanded(
                    child: _isOpening
                        ? const Center(
                            child: CircularProgressIndicator(),
                          )
                        : Center(
                            child: ConstrainedBox(
                              constraints: const BoxConstraints(
                                maxWidth: 850,
                              ),
                              child: _messages.isEmpty
                                  ? _buildWelcome()
                                  : _buildMessages(),
                            ),
                          ),
                  ),

                  Center(
                    child: ConstrainedBox(
                      constraints: const BoxConstraints(
                        maxWidth: 850,
                      ),
                      child: ChatInput(
                        key: ValueKey(
                          _conversationId ?? 'new-chat',
                        ),
                        onSend: _sendMessage,
                        isLoading: _isBusy,
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildHeader(bool isDesktop) {
    return Padding(
      padding: const EdgeInsets.symmetric(
        horizontal: 16,
        vertical: 12,
      ),
      child: Row(
        children: [
          IconButton(
            tooltip: 'Historique',
            icon: const Icon(Icons.menu_rounded),
            onPressed: () {
              if (isDesktop) {
                setState(() {
                  _showSidebar = !_showSidebar;
                });
              } else {
                _scaffoldKey.currentState?.openDrawer();
              }
            },
          ),

          const SizedBox(width: 10),

          const Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Orientation AI',
                  style: TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                Text(
                  'Ton assistant post-bac au Maroc',
                  style: TextStyle(
                    fontSize: 12,
                    color: AppTheme.textSecondary,
                  ),
                ),
              ],
            ),
          ),

          Container(
            padding: const EdgeInsets.symmetric(
              horizontal: 10,
              vertical: 6,
            ),
            decoration: BoxDecoration(
              color: AppTheme.softGreen,
              borderRadius: BorderRadius.circular(20),
            ),
            child: const Text(
              'RAG',
              style: TextStyle(
                color: AppTheme.primary,
                fontSize: 11,
                fontWeight: FontWeight.bold,
              ),
            ),
          ),

          const SizedBox(width: 8),

          IconButton(
            tooltip: 'Nouvelle conversation',
            onPressed: _isBusy ? null : _newConversation,
            icon: const Icon(Icons.edit_square),
          ),
        ],
      ),
    );
  }

  Widget _buildWelcome() {
    return Center(
      child: SingleChildScrollView(
        padding: const EdgeInsets.all(24),
        child: Column(
          children: [
            Container(
              width: 76,
              height: 76,
              decoration: BoxDecoration(
                color: AppTheme.softGreen,
                borderRadius: BorderRadius.circular(25),
              ),
              child: const Icon(
                Icons.explore_outlined,
                size: 42,
                color: AppTheme.primary,
              ),
            ),

            const SizedBox(height: 24),

            const Text(
              'Construis ton avenir.',
              textAlign: TextAlign.center,
              style: TextStyle(
                fontSize: 32,
                fontWeight: FontWeight.bold,
                letterSpacing: -1,
              ),
            ),

            const SizedBox(height: 12),

            const Text(
              'Découvre les formations, les écoles et les '
              'opportunités qui correspondent à tes ambitions.',
              textAlign: TextAlign.center,
              style: TextStyle(
                color: AppTheme.textSecondary,
                fontSize: 15,
                height: 1.6,
              ),
            ),

            const SizedBox(height: 32),

            LayoutBuilder(
              builder: (context, constraints) {
                final width = constraints.maxWidth >= 560
                    ? (constraints.maxWidth - 12) / 2
                    : constraints.maxWidth;

                return Wrap(
                  spacing: 12,
                  runSpacing: 12,
                  children: [
                    _suggestion(
                      width,
                      Icons.school_outlined,
                      'Écoles et universités',
                      'Quelles écoles puis-je intégrer après le bac ?',
                    ),
                    _suggestion(
                      width,
                      Icons.explore_outlined,
                      'Mon orientation',
                      'Aide-moi à choisir une formation adaptée à mon profil.',
                    ),
                    _suggestion(
                      width,
                      Icons.assignment_outlined,
                      'Concours et admissions',
                      'Quels sont les concours accessibles après le bac au Maroc ?',
                    ),
                    _suggestion(
                      width,
                      Icons.account_balance_wallet_outlined,
                      'Bourses d’études',
                      'Quelles bourses sont disponibles pour les étudiants au Maroc ?',
                    ),
                  ],
                );
              },
            ),
          ],
        ),
      ),
    );
  }

  Widget _suggestion(
    double width,
    IconData icon,
    String title,
    String question,
  ) {
    return SizedBox(
      width: width,
      child: Material(
        color: Colors.white,
        borderRadius: BorderRadius.circular(18),
        child: InkWell(
          borderRadius: BorderRadius.circular(18),
          onTap: _isBusy
              ? null
              : () => _sendMessage(question),
          child: Container(
            padding: const EdgeInsets.all(18),
            decoration: BoxDecoration(
              borderRadius: BorderRadius.circular(18),
              border: Border.all(
                color: AppTheme.borderColor,
              ),
            ),
            child: Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(10),
                  decoration: BoxDecoration(
                    color: AppTheme.softGreen,
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Icon(
                    icon,
                    color: AppTheme.primary,
                  ),
                ),

                const SizedBox(width: 12),

                Expanded(
                  child: Text(
                    title,
                    style: const TextStyle(
                      fontSize: 13,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                ),

                const Icon(
                  Icons.arrow_outward_rounded,
                  size: 16,
                  color: AppTheme.textSecondary,
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildMessages() {
    return ListView.builder(
      controller: _scrollController,
      padding: const EdgeInsets.all(20),
      itemCount: _messages.length + (_isLoading ? 1 : 0),
      itemBuilder: (context, index) {
        if (index == _messages.length) {
          return _buildLoading();
        }

        return MessageBubble(
          message: _messages[index],
        );
      },
    );
  }

  Widget _buildLoading() {
    return const Padding(
      padding: EdgeInsets.symmetric(vertical: 20),
      child: Row(
        children: [
          CircleAvatar(
            backgroundColor: AppTheme.primary,
            child: Icon(
              Icons.auto_awesome,
              color: Colors.white,
              size: 20,
            ),
          ),

          SizedBox(width: 14),

          SizedBox(
            width: 17,
            height: 17,
            child: CircularProgressIndicator(
              strokeWidth: 2,
            ),
          ),

          SizedBox(width: 12),

          Expanded(
            child: Text(
              'Recherche dans les documents...',
              style: TextStyle(
                color: AppTheme.textSecondary,
                fontSize: 13,
              ),
            ),
          ),
        ],
      ),
    );
  }
}