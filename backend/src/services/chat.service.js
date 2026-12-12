const Conversation = require('../models/Conversation');
const Message = require('../models/Message');

// Générer un titre à partir de la première question
const generateTitle = (question) => {
    const title = question.replace(/\s+/g, ' ').trim();

    return title.length > 60
        ? `${title.substring(0, 60)}...`
        : title;
};

// Récupérer les derniers messages
const getHistory = async (conversationId) => {
    const messages = await Message.find({
        conversationId
    })
        .sort({ createdAt: -1, _id: -1 })
        .limit(6)
        .lean();

    return messages.reverse().map(message => ({
        role: message.role,
        content: message.content
    }));
};

// Communication avec le service RAG
const callRagService = async (question, history) => {
    const ragServiceUrl = process.env.RAG_SERVICE_URL;

    const response = await fetch(
        `${ragServiceUrl}/api/rag/query`,
        {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                question,
                history
            }),
            signal: AbortSignal.timeout(180000)
        }
    );

    if (!response.ok) {
        throw new Error(
            `RAG service error: ${response.status}`
        );
    }

    const data = await response.json();

    if (
        typeof data.answer !== 'string' ||
        !data.answer.trim()
    ) {
        throw new Error('Invalid RAG response');
    }

    return data;
};

// Générer et sauvegarder la réponse
const generateResponse = async (
    question,
    conversationId = null,
    clientHistory = []
) => {
    let conversation = null;
    let history = clientHistory;

    // Récupérer une conversation existante
    if (conversationId) {
        conversation = await Conversation.findById(
            conversationId
        );

        if (!conversation) {
            const error = new Error('Conversation not found');
            error.statusCode = 404;
            throw error;
        }

        history = await getHistory(conversation._id);
    }

    // Générer la réponse avec le RAG
    const ragResponse = await callRagService(
        question,
        history
    );

    const sources = Array.isArray(ragResponse.sources)
        ? ragResponse.sources.filter(
            source => typeof source === 'string'
        )
        : [];

    // Créer une nouvelle conversation si nécessaire
    if (!conversation) {
        conversation = await Conversation.create({
            title: generateTitle(question)
        });
    }

    // Sauvegarder la question et la réponse
    await Message.insertMany([
        {
            conversationId: conversation._id,
            role: 'user',
            content: question,
            sources: []
        },
        {
            conversationId: conversation._id,
            role: 'assistant',
            content: ragResponse.answer,
            sources
        }
    ]);

    // Mettre à jour la date de la conversation
    await Conversation.updateOne(
        { _id: conversation._id },
        {
            $set: {
                updatedAt: new Date()
            }
        }
    );

    return {
        conversationId: conversation._id.toString(),
        answer: ragResponse.answer,
        sources
    };
};

module.exports = {
    generateResponse
};