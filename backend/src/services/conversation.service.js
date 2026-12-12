const mongoose = require('mongoose');
const Conversation = require('../models/Conversation');
const Message = require('../models/Message');

const findConversation = async (id) => {
    if (!mongoose.isValidObjectId(id)) {
        return null;
    }

    return Conversation.findById(id);
};

// Créer une conversation
const createConversation = async (title) => {
    return Conversation.create({
        title: title?.trim() || 'Nouvelle conversation'
    });
};

// Récupérer les conversations les plus récentes
const getConversations = async () => {
    return Conversation.find()
        .sort({ updatedAt: -1 });
};

// Récupérer une conversation et ses messages
const getConversationById = async (id) => {
    const conversation = await findConversation(id);

    if (!conversation) {
        return null;
    }

    const messages = await Message.find({
        conversationId: id
    }).sort({ createdAt: 1, _id: 1 });

    return {
        ...conversation.toObject(),
        messages
    };
};

// Renommer une conversation
const updateConversation = async (id, title) => {
    const conversation = await findConversation(id);

    if (!conversation) {
        return null;
    }

    conversation.title = title.trim();

    return conversation.save();
};

// Supprimer une conversation et ses messages
const deleteConversation = async (id) => {
    const conversation = await findConversation(id);

    if (!conversation) {
        return false;
    }

    await Message.deleteMany({ conversationId: id });
    await conversation.deleteOne();

    return true;
};

module.exports = {
    createConversation,
    getConversations,
    getConversationById,
    updateConversation,
    deleteConversation
};