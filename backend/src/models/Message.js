const mongoose = require('mongoose');

const messageSchema = new mongoose.Schema(
    {
        conversationId: {
            type: mongoose.Schema.Types.ObjectId,
            ref: 'Conversation',
            required: true
        },
        role: {
            type: String,
            enum: ['user', 'assistant'],
            required: true
        },
        content: {
            type: String,
            required: true,
            trim: true
        },
        sources: {
            type: [String],
            default: []
        }
    },
    {
        timestamps: true
    }
);

// Faciliter la récupération chronologique des messages
messageSchema.index({
    conversationId: 1,
    createdAt: 1
});

module.exports = mongoose.model('Message', messageSchema);