const mongoose = require('mongoose');
const chatService = require('../services/chat.service');

const chat = async (req, res) => {
    try {
        const {
            question,
            conversationId,
            history = []
        } = req.body || {};

        if (typeof question !== 'string' || !question.trim()) {
            return res.status(400).json({
                success: false,
                message: 'Question is required'
            });
        }

        if (
            conversationId != null &&
            (
                typeof conversationId !== 'string' ||
                !mongoose.isObjectIdOrHexString(conversationId)
            )
        ) {
            return res.status(400).json({
                success: false,
                message: 'Invalid conversation ID'
            });
        }

        if (!Array.isArray(history) || history.length > 6) {
            return res.status(400).json({
                success: false,
                message: 'Invalid conversation history'
            });
        }

        const validHistory = history.every(message =>
            message &&
            ['user', 'assistant'].includes(message.role) &&
            typeof message.content === 'string' &&
            message.content.trim().length > 0 &&
            message.content.length <= 20000
        );

        if (!validHistory) {
            return res.status(400).json({
                success: false,
                message: 'Invalid history messages'
            });
        }

        const response = await chatService.generateResponse(
            question.trim(),
            conversationId,
            history
        );

        return res.status(200).json({
            success: true,
            data: response
        });

    } catch (error) {
        console.error('Chat error:', error);

        return res.status(error.statusCode || 500).json({
            success: false,
            message: error.statusCode
                ? error.message
                : 'Internal server error'
        });
    }
};

module.exports = {
    chat
};