const conversationService = require(
    '../services/conversation.service'
);

const create = async (req, res) => {
    const { title } = req.body || {};

    if (title !== undefined && typeof title !== 'string') {
        return res.status(400).json({
            success: false,
            message: 'Titre invalide'
        });
    }

    const conversation =
        await conversationService.createConversation(title);

    res.status(201).json({
        success: true,
        data: conversation
    });
};

const getAll = async (req, res) => {
    const conversations =
        await conversationService.getConversations();

    res.json({
        success: true,
        data: conversations
    });
};

const getById = async (req, res) => {
    const conversation =
        await conversationService.getConversationById(
            req.params.id
        );

    if (!conversation) {
        return res.status(404).json({
            success: false,
            message: 'Conversation introuvable'
        });
    }

    res.json({
        success: true,
        data: conversation
    });
};

const update = async (req, res) => {
    const { title } = req.body || {};

    if (typeof title !== 'string' || !title.trim()) {
        return res.status(400).json({
            success: false,
            message: 'Le titre est obligatoire'
        });
    }

    const conversation =
        await conversationService.updateConversation(
            req.params.id,
            title
        );

    if (!conversation) {
        return res.status(404).json({
            success: false,
            message: 'Conversation introuvable'
        });
    }

    res.json({
        success: true,
        data: conversation
    });
};

const remove = async (req, res) => {
    const deleted =
        await conversationService.deleteConversation(
            req.params.id
        );

    if (!deleted) {
        return res.status(404).json({
            success: false,
            message: 'Conversation introuvable'
        });
    }

    res.json({
        success: true,
        message: 'Conversation supprimée'
    });
};

module.exports = {
    create,
    getAll,
    getById,
    update,
    remove
};