const mongoose = require('mongoose');

const conversationSchema = new mongoose.Schema(
    {
        title: {
            type: String,
            required: true,
            trim: true,
            default: 'Nouvelle conversation'
        }
    },
    {
        timestamps: true
    }
);

module.exports = mongoose.model(
    'Conversation',
    conversationSchema
);