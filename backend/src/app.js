const express = require('express');
const cors = require('cors');

const chatRoutes = require('./routes/chat.route');
const conversationRoutes = require('./routes/conversation.routes');

// Initialisation de l'application
const app = express();

// Middlewares
app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// Route de test
app.get('/', (req, res) => {
    res.status(200).json({
        success: true,
        message: 'Orientation Chatbot API is running'
    });
});

// Routes
app.use('/api/chat', chatRoutes);
app.use('/api/conversations', conversationRoutes);

// Gestion des erreurs
app.use((error, req, res, next) => {
    console.error(error);

    res.status(500).json({
        success: false,
        message: 'Internal server error'
    });
});

module.exports = app;