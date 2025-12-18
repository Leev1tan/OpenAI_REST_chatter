/**
 * OpenAI Chat - Frontend Application
 * Handles session management, messaging, and UI updates
 */

// ============ State ============
let currentSessionId = null;
let sessions = [];

// ============ DOM Elements ============
const elements = {
    sessionsList: document.getElementById('sessionsList'),
    welcomeScreen: document.getElementById('welcomeScreen'),
    chatContainer: document.getElementById('chatContainer'),
    messages: document.getElementById('messages'),
    messageInput: document.getElementById('messageInput'),
    sendBtn: document.getElementById('sendBtn'),
    newChatBtn: document.getElementById('newChatBtn'),
    deleteBtn: document.getElementById('deleteBtn'),
    modelSelect: document.getElementById('modelSelect'),
    chatTitle: document.getElementById('chatTitle'),
    chatModel: document.getElementById('chatModel'),
    totalTokens: document.getElementById('totalTokens'),
    totalCost: document.getElementById('totalCost'),
    loadingOverlay: document.getElementById('loadingOverlay'),
    toast: document.getElementById('toast')
};

// ============ API Functions ============
const api = {
    baseUrl: '',

    async request(endpoint, options = {}) {
        const response = await fetch(`${this.baseUrl}${endpoint}`, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });

        if (!response.ok) {
            const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
            throw new Error(error.detail || `HTTP ${response.status}`);
        }

        // Handle 204 No Content
        if (response.status === 204) {
            return null;
        }

        return response.json();
    },

    // Sessions
    async createSession(model, title = null) {
        return this.request('/sessions', {
            method: 'POST',
            body: JSON.stringify({ model, title })
        });
    },

    async getSessions() {
        return this.request('/sessions');
    },

    async getSession(id) {
        return this.request(`/sessions/${id}`);
    },

    async deleteSession(id) {
        return this.request(`/sessions/${id}`, { method: 'DELETE' });
    },

    // Messages
    async sendMessage(sessionId, content) {
        return this.request(`/sessions/${sessionId}/messages`, {
            method: 'POST',
            body: JSON.stringify({ content })
        });
    }
};

// ============ UI Functions ============
function showLoading(show = true) {
    elements.loadingOverlay.classList.toggle('active', show);
}

function showToast(message, type = 'info') {
    elements.toast.textContent = message;
    elements.toast.className = `toast show ${type}`;

    setTimeout(() => {
        elements.toast.classList.remove('show');
    }, 3000);
}

function formatCost(cost) {
    return `$${cost.toFixed(6)}`;
}

function formatTokens(tokens) {
    return tokens.toLocaleString();
}

function formatDate(dateStr) {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ============ Session List ============
function renderSessions() {
    if (sessions.length === 0) {
        elements.sessionsList.innerHTML = `
            <div class="empty-state">
                <span class="empty-state-icon">💭</span>
                <p>No chat sessions yet</p>
            </div>
        `;
        return;
    }

    elements.sessionsList.innerHTML = sessions.map(session => `
        <div class="session-item ${session.id === currentSessionId ? 'active' : ''}" 
             data-id="${session.id}">
            <span class="session-title">${escapeHtml(session.title || 'New Chat')}</span>
            <div class="session-meta">
                <span>${formatDate(session.created_at)}</span>
                <span class="session-cost">${formatCost(session.total_cost)}</span>
            </div>
        </div>
    `).join('');

    // Add click handlers
    elements.sessionsList.querySelectorAll('.session-item').forEach(item => {
        item.addEventListener('click', () => loadSession(item.dataset.id));
    });
}

// ============ Chat View ============
function showWelcome() {
    currentSessionId = null;
    elements.welcomeScreen.style.display = 'flex';
    elements.chatContainer.style.display = 'none';
    renderSessions();
}

function showChat() {
    elements.welcomeScreen.style.display = 'none';
    elements.chatContainer.style.display = 'flex';
}

function renderMessages(messages) {
    if (messages.length === 0) {
        elements.messages.innerHTML = `
            <div class="empty-state">
                <span class="empty-state-icon">✨</span>
                <p>Start the conversation!</p>
            </div>
        `;
        return;
    }

    elements.messages.innerHTML = messages
        .filter(m => m.role !== 'system')
        .map(msg => `
            <div class="message ${msg.role}">
                <div class="message-avatar">
                    ${msg.role === 'user' ? '👤' : '🤖'}
                </div>
                <div class="message-content">
                    <div class="message-bubble">${escapeHtml(msg.content)}</div>
                    ${msg.role === 'assistant' ? `
                        <div class="message-meta">
                            <span class="tokens">${formatTokens(msg.prompt_tokens + msg.completion_tokens)} tokens</span>
                            <span class="cost">${formatCost(msg.cost)}</span>
                        </div>
                    ` : ''}
                </div>
            </div>
        `).join('');

    scrollToBottom();
}

function updateChatHeader(session) {
    elements.chatTitle.textContent = session.title || 'New Chat';
    elements.chatModel.textContent = session.model;
    elements.totalTokens.textContent = formatTokens(session.total_tokens);
    elements.totalCost.textContent = formatCost(session.total_cost);
}

function scrollToBottom() {
    elements.messages.scrollTop = elements.messages.scrollHeight;
}

function addTypingIndicator() {
    const indicator = document.createElement('div');
    indicator.className = 'message assistant';
    indicator.id = 'typingIndicator';
    indicator.innerHTML = `
        <div class="message-avatar">🤖</div>
        <div class="message-content">
            <div class="typing-indicator">
                <span></span><span></span><span></span>
            </div>
        </div>
    `;
    elements.messages.appendChild(indicator);
    scrollToBottom();
}

function removeTypingIndicator() {
    const indicator = document.getElementById('typingIndicator');
    if (indicator) indicator.remove();
}

// ============ Actions ============
async function loadSessions() {
    try {
        sessions = await api.getSessions();
        renderSessions();
    } catch (error) {
        showToast(`Failed to load sessions: ${error.message}`, 'error');
    }
}

async function loadSession(sessionId) {
    showLoading(true);

    try {
        const session = await api.getSession(sessionId);
        currentSessionId = sessionId;

        showChat();
        updateChatHeader(session);
        renderMessages(session.messages);
        renderSessions();

    } catch (error) {
        showToast(`Failed to load session: ${error.message}`, 'error');
    } finally {
        showLoading(false);
    }
}

async function createNewChat() {
    showLoading(true);

    try {
        const model = elements.modelSelect.value;
        const session = await api.createSession(model);

        currentSessionId = session.id;
        sessions.unshift(session);

        showChat();
        updateChatHeader(session);
        renderMessages([]);
        renderSessions();

        elements.messageInput.focus();

    } catch (error) {
        showToast(`Failed to create chat: ${error.message}`, 'error');
    } finally {
        showLoading(false);
    }
}

async function deleteCurrentChat() {
    if (!currentSessionId) return;

    if (!confirm('Delete this chat session?')) return;

    showLoading(true);

    try {
        await api.deleteSession(currentSessionId);
        sessions = sessions.filter(s => s.id !== currentSessionId);
        showToast('Chat deleted', 'success');
        showWelcome();

    } catch (error) {
        showToast(`Failed to delete: ${error.message}`, 'error');
    } finally {
        showLoading(false);
    }
}

async function sendMessage() {
    const content = elements.messageInput.value.trim();
    if (!content || !currentSessionId) return;

    // Clear input
    elements.messageInput.value = '';
    elements.sendBtn.disabled = true;
    autoResizeTextarea();

    // Add user message to UI immediately
    const userMsgHtml = `
        <div class="message user">
            <div class="message-avatar">👤</div>
            <div class="message-content">
                <div class="message-bubble">${escapeHtml(content)}</div>
            </div>
        </div>
    `;

    // Remove empty state if present
    const emptyState = elements.messages.querySelector('.empty-state');
    if (emptyState) emptyState.remove();

    elements.messages.insertAdjacentHTML('beforeend', userMsgHtml);
    addTypingIndicator();

    try {
        const response = await api.sendMessage(currentSessionId, content);

        removeTypingIndicator();

        // Add assistant response
        const assistantMsgHtml = `
            <div class="message assistant">
                <div class="message-avatar">🤖</div>
                <div class="message-content">
                    <div class="message-bubble">${escapeHtml(response.message.content)}</div>
                    <div class="message-meta">
                        <span class="tokens">${formatTokens(response.message.prompt_tokens + response.message.completion_tokens)} tokens</span>
                        <span class="cost">${formatCost(response.message.cost)}</span>
                    </div>
                </div>
            </div>
        `;
        elements.messages.insertAdjacentHTML('beforeend', assistantMsgHtml);

        // Update totals
        elements.totalTokens.textContent = formatTokens(response.session_total_tokens);
        elements.totalCost.textContent = formatCost(response.session_total_cost);

        // Update session in list
        const sessionIdx = sessions.findIndex(s => s.id === currentSessionId);
        if (sessionIdx >= 0) {
            sessions[sessionIdx].total_tokens = response.session_total_tokens;
            sessions[sessionIdx].total_cost = response.session_total_cost;

            // Auto-generate title from first message
            if (!sessions[sessionIdx].title) {
                sessions[sessionIdx].title = content.substring(0, 50) + (content.length > 50 ? '...' : '');
                elements.chatTitle.textContent = sessions[sessionIdx].title;
            }

            renderSessions();
        }

        scrollToBottom();

    } catch (error) {
        removeTypingIndicator();
        showToast(`Failed to send: ${error.message}`, 'error');
    }
}

// ============ Input Handling ============
function autoResizeTextarea() {
    const textarea = elements.messageInput;
    textarea.style.height = 'auto';
    textarea.style.height = Math.min(textarea.scrollHeight, 150) + 'px';
}

function updateSendButton() {
    elements.sendBtn.disabled = !elements.messageInput.value.trim();
}

// ============ Event Listeners ============
elements.newChatBtn.addEventListener('click', createNewChat);
elements.deleteBtn.addEventListener('click', deleteCurrentChat);
elements.sendBtn.addEventListener('click', sendMessage);

elements.messageInput.addEventListener('input', () => {
    updateSendButton();
    autoResizeTextarea();
});

elements.messageInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        if (elements.messageInput.value.trim()) {
            sendMessage();
        }
    }
});

// ============ Initialize ============
async function init() {
    await loadSessions();

    // Check if API is configured
    try {
        const health = await api.request('/health');
        console.log('API status:', health);
    } catch (error) {
        showToast('Cannot connect to API server', 'error');
    }
}

// Start the app
init();
