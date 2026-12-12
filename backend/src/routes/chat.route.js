const express = require('express');
const chatController = require('../controllers/chat.controller');

const router = express.Router();

// Chat endpoint
router.post('/', chatController.chat);

module.exports = router;