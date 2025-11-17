// Chat State Management
let currentChat = null;
let conversations = {
    'Entreprise Tech': [
        {
            type: 'received',
            text: 'Bonjour ! Nous avons remarqué votre profil et nous pensons que vous seriez parfait pour notre poste de Développeur Full Stack.',
            time: '10:30',
            sender: 'Entreprise Tech'
        },
        {
            type: 'received',
            text: 'Êtes-vous intéressé pour discuter de cette opportunité ?',
            time: '10:31',
            sender: 'Entreprise Tech'
        }
    ],
    'StartUp Innovation': [
        {
            type: 'received',
            text: 'Merci pour votre candidature ! Nous aimerions organiser un entretien avec vous.',
            time: '09:15',
            sender: 'StartUp Innovation'
        },
        {
            type: 'sent',
            text: 'Bonjour, merci beaucoup ! Je serais ravi d\'en discuter. Quand seriez-vous disponible ?',
            time: '09:45',
            sender: 'Vous'
        },
        {
            type: 'received',
            text: 'Parfait ! Que diriez-vous de mardi prochain à 14h ?',
            time: '09:50',
            sender: 'StartUp Innovation'
        }
    ]
};

// Toggle Chat List Modal
function toggleChatList() {
    const modal = document.getElementById('chatListModal');
    modal.classList.toggle('active');
}

// Open Chat Window
function openChat(contactName, type) {
    currentChat = contactName;
    const chatWindow = document.getElementById('chatWindow');
    const chatName = document.getElementById('chatName');
    const chatAvatar = document.getElementById('chatAvatar');
    const chatMessages = document.getElementById('chatMessages');

    // Update chat header
    chatName.textContent = contactName;
    const avatarUrl = `https://ui-avatars.com/api/?name=${encodeURIComponent(contactName)}&background=${type === 'recruteur' ? '0a66c2' : '057642'}&color=fff`;
    chatAvatar.src = avatarUrl;

    // Load messages
    loadMessages(contactName);

    // Show chat window
    chatWindow.classList.add('active');

    // Close chat list modal
    const modal = document.getElementById('chatListModal');
    modal.classList.remove('active');

    // Focus on input
    document.getElementById('messageInput').focus();

    // Scroll to bottom
    setTimeout(() => {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }, 100);
}

// Close Chat Window
function closeChat() {
    const chatWindow = document.getElementById('chatWindow');
    chatWindow.classList.remove('active');
    currentChat = null;
}

// Load Messages
function loadMessages(contactName) {
    const chatMessages = document.getElementById('chatMessages');
    chatMessages.innerHTML = '';

    // Initialize conversation if it doesn't exist
    if (!conversations[contactName]) {
        conversations[contactName] = [];
    }

    const messages = conversations[contactName];

    messages.forEach(msg => {
        const messageEl = createMessageElement(msg);
        chatMessages.appendChild(messageEl);
    });
}

// Create Message Element
function createMessageElement(message) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${message.type}`;

    const avatarUrl = message.type === 'received'
        ? `https://ui-avatars.com/api/?name=${encodeURIComponent(message.sender)}&background=0a66c2&color=fff`
        : `https://ui-avatars.com/api/?name=User&background=057642&color=fff`;

    messageDiv.innerHTML = `
        <img src="${avatarUrl}" alt="${message.sender}" class="message-avatar">
        <div class="message-content">
            <div class="message-bubble">${message.text}</div>
            <div class="message-time">${message.time}</div>
        </div>
    `;

    return messageDiv;
}

// Send Message
function sendMessage() {
    const input = document.getElementById('messageInput');
    const messageText = input.value.trim();

    if (!messageText || !currentChat) return;

    // Get current time
    const now = new Date();
    const time = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;

    // Create message object
    const message = {
        type: 'sent',
        text: messageText,
        time: time,
        sender: 'Vous'
    };

    // Add to conversation
    if (!conversations[currentChat]) {
        conversations[currentChat] = [];
    }
    conversations[currentChat].push(message);

    // Add message to chat
    const chatMessages = document.getElementById('chatMessages');
    const messageEl = createMessageElement(message);
    chatMessages.appendChild(messageEl);

    // Clear input
    input.value = '';

    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;

    // Simulate response (optional)
    setTimeout(() => {
        simulateResponse();
    }, 1500 + Math.random() * 1500);
}

// Simulate Response from Recruiter
function simulateResponse() {
    if (!currentChat) return;

    const responses = [
        'Merci pour votre message ! Je vais revenir vers vous très bientôt.',
        'C\'est une excellente question ! Laissez-moi vérifier et je vous réponds.',
        'Parfait ! Je vais transmettre cela à mon équipe.',
        'Merci de votre intérêt ! Nous sommes ravis de discuter avec vous.',
        'Je comprends. Pouvez-vous m\'en dire plus ?'
    ];

    const randomResponse = responses[Math.floor(Math.random() * responses.length)];
    const now = new Date();
    const time = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;

    const message = {
        type: 'received',
        text: randomResponse,
        time: time,
        sender: currentChat
    };

    conversations[currentChat].push(message);

    const chatMessages = document.getElementById('chatMessages');
    const messageEl = createMessageElement(message);
    chatMessages.appendChild(messageEl);

    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;

    // Update badge
    updateChatBadge();
}

// Update Chat Badge
function updateChatBadge() {
    // Count unread messages (simplified)
    const badge = document.querySelector('.chat-badge');
    if (badge) {
        const currentCount = parseInt(badge.textContent) || 0;
        badge.textContent = currentCount + 1;
    }
}

// Handle Enter Key in Input
document.addEventListener('DOMContentLoaded', () => {
    const messageInput = document.getElementById('messageInput');

    messageInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            sendMessage();
        }
    });

    // Close chat list when clicking outside
    document.addEventListener('click', (e) => {
        const chatListModal = document.getElementById('chatListModal');
        const chatToggle = document.querySelector('.chat-toggle');

        if (chatListModal.classList.contains('active') &&
            !chatListModal.contains(e.target) &&
            !chatToggle.contains(e.target)) {
            chatListModal.classList.remove('active');
        }
    });

    // Prevent chat list from closing when clicking inside
    document.getElementById('chatListModal').addEventListener('click', (e) => {
        e.stopPropagation();
    });

    // Prevent chat window from closing when clicking inside
    document.getElementById('chatWindow').addEventListener('click', (e) => {
        e.stopPropagation();
    });
});

// Auto-save conversations to localStorage
function saveConversations() {
    localStorage.setItem('expat_conversations', JSON.stringify(conversations));
}

// Load conversations from localStorage
function loadConversations() {
    const saved = localStorage.getItem('expat_conversations');
    if (saved) {
        try {
            conversations = JSON.parse(saved);
        } catch (e) {
            console.error('Error loading conversations:', e);
        }
    }
}

// Save conversations on page unload
window.addEventListener('beforeunload', saveConversations);

// Load conversations on page load
loadConversations();

// Add typing indicator (optional feature)
function showTypingIndicator() {
    const chatMessages = document.getElementById('chatMessages');
    const typingDiv = document.createElement('div');
    typingDiv.className = 'message received typing-indicator';
    typingDiv.id = 'typingIndicator';
    typingDiv.innerHTML = `
        <img src="https://ui-avatars.com/api/?name=${encodeURIComponent(currentChat)}&background=0a66c2&color=fff" alt="${currentChat}" class="message-avatar">
        <div class="message-content">
            <div class="message-bubble">
                <span class="typing-dot"></span>
                <span class="typing-dot"></span>
                <span class="typing-dot"></span>
            </div>
        </div>
    `;
    chatMessages.appendChild(typingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function hideTypingIndicator() {
    const indicator = document.getElementById('typingIndicator');
    if (indicator) {
        indicator.remove();
    }
}

// Export functions for global use
window.toggleChatList = toggleChatList;
window.openChat = openChat;
window.closeChat = closeChat;
window.sendMessage = sendMessage;
