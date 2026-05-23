// State
let currentUser = null;
let isRecording = false;
let chatHistory = [];

// DOM Elements
const authView = document.getElementById('auth-view');
const chatView = document.getElementById('chat-view');
const usernameInput = document.getElementById('username');
const passwordInput = document.getElementById('password');
const authError = document.getElementById('auth-error');
const displayUsername = document.getElementById('display-username');
const chatBox = document.getElementById('chat-box');
const chatInput = document.getElementById('chat-input');
const uploadStatus = document.getElementById('upload-status');
const micBtn = document.getElementById('mic-btn');
const autoReadCheckbox = document.getElementById('auto-read');
const historyList = document.getElementById('history-list');

// Web Speech API Setup
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
let recognition = null;

if (SpeechRecognition) {
    recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = 'en-IN';

    recognition.onresult = (event) => {
        let transcript = '';
        for (let i = 0; i < event.results.length; i++) {
            transcript += event.results[i][0].transcript;
        }
        chatInput.value = transcript;
    };

    recognition.onerror = (event) => {
        console.error("Speech recognition error:", event.error);
        stopRecording();
        if (event.error === 'not-allowed') {
            alert("Mic Access Blocked! Please click the lock icon in your browser's address bar and allow microphone permissions.");
        } else if (event.error !== 'no-speech') {
            alert("Microphone Error: " + event.error);
        }
    };

    recognition.onend = () => {
        stopRecording();
    };
} else {
    micBtn.style.display = 'none'; // Hide mic if not supported
    console.warn("Web Speech API not supported in this browser.");
}

// Authentication
async function login() {
    const username = usernameInput.value.trim();
    const password = passwordInput.value.trim();
    
    if (!username || !password) {
        showError("Please enter both username and password.");
        return;
    }

    try {
        const res = await fetch('/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
        });
        
        const data = await res.json();
        
        if (res.ok) {
            currentUser = data.username;
            showChatView();
        } else {
            showError(data.detail);
        }
    } catch (err) {
        showError("Connection error.");
    }
}

async function register() {
    const username = usernameInput.value.trim();
    const password = passwordInput.value.trim();
    
    if (!username || !password) {
        showError("Please enter both username and password.");
        return;
    }

    try {
        const res = await fetch('/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
        });
        
        const data = await res.json();
        
        if (res.ok) {
            showError("Registration successful! You can now log in.", true);
        } else {
            showError(data.detail);
        }
    } catch (err) {
        showError("Connection error.");
    }
}

function logout() {
    currentUser = null;
    usernameInput.value = '';
    passwordInput.value = '';
    authView.classList.add('active');
    chatView.classList.remove('active');
}

// View Management
function showChatView() {
    authView.classList.remove('active');
    chatView.classList.add('active');
    displayUsername.textContent = currentUser;
    loadHistory();
}

function loadHistory() {
    const saved = localStorage.getItem(`chatHistory_${currentUser}`);
    if (saved) {
        chatHistory = JSON.parse(saved);
    } else {
        chatHistory = [];
    }
    updateHistoryUI();
}

function saveHistory() {
    localStorage.setItem(`chatHistory_${currentUser}`, JSON.stringify(chatHistory));
}

function addHistoryItem(text) {
    const title = text.length > 25 ? text.substring(0, 25) + '...' : text;
    if (!chatHistory.includes(title)) {
        chatHistory.unshift(title);
        if (chatHistory.length > 15) chatHistory.pop();
        saveHistory();
        updateHistoryUI();
    }
}

function updateHistoryUI() {
    if (!historyList) return;
    historyList.innerHTML = '';
    
    if (chatHistory.length === 0) {
        historyList.innerHTML = `
            <div class="history-item" style="cursor: default; opacity: 0.5;">
                <span>No recent chats yet</span>
            </div>
        `;
        return;
    }
    
    chatHistory.forEach(item => {
        const div = document.createElement('div');
        div.className = 'history-item';
        div.innerHTML = `
            <i class="fa-regular fa-message"></i>
            <span>${item}</span>
        `;
        div.onclick = () => {
            document.getElementById('chat-input').value = item;
            document.getElementById('chat-input').focus();
        };
        historyList.appendChild(div);
    });
}

function showError(msg, isSuccess = false) {
    authError.textContent = msg;
    authError.style.color = isSuccess ? 'var(--success)' : 'var(--error)';
}

// File Upload
async function uploadPDF() {
    const fileInput = document.getElementById('pdf-upload');
    const file = fileInput.files[0];
    
    if (!file) return;

    uploadStatus.textContent = "Uploading and processing...";
    uploadStatus.style.color = "var(--text-muted)";

    const formData = new FormData();
    formData.append("file", file);

    try {
        const res = await fetch('/upload', {
            method: 'POST',
            body: formData
        });
        const data = await res.json();
        
        if (res.ok) {
            uploadStatus.textContent = "Document Ready!";
            uploadStatus.style.color = "var(--success)";
            addMessage("system", `System: Successfully loaded ${file.name}. Ask me anything!`);
        } else {
            uploadStatus.textContent = "Error: " + data.detail;
            uploadStatus.style.color = "var(--error)";
        }
    } catch (err) {
        uploadStatus.textContent = "Connection error.";
        uploadStatus.style.color = "var(--error)";
    }
}

// Chat functionality
function handleEnter(e) {
    if (e.key === 'Enter') {
        sendMessage();
    }
}

async function sendMessage() {
    const text = chatInput.value.trim();
    if (!text) return;

    if (isRecording) {
        stopRecording();
    }

    // Add user message
    addMessage("user", text);
    addHistoryItem(text);
    chatInput.value = '';

    // Stop speaking if currently speaking
    window.speechSynthesis.cancel();

    // Show typing indicator
    const typingId = "typing-" + Date.now();
    addMessage("assistant", "Thinking...", typingId);

    try {
        const res = await fetch('/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query: text, username: currentUser })
        });
        
        const data = await res.json();
        
        // Replace typing indicator with actual response
        const typingEl = document.getElementById(typingId);
        if (typingEl) {
            typingEl.querySelector('.bubble').textContent = data.answer;
        } else {
            addMessage("assistant", data.answer);
        }

        // Voice output
        if (autoReadCheckbox.checked) {
            speakText(data.answer);
        }

    } catch (err) {
        const typingEl = document.getElementById(typingId);
        if (typingEl) {
            typingEl.querySelector('.bubble').textContent = "Error: Could not reach the server.";
        }
    }
}

function addMessage(role, content, id = null) {
    const msgDiv = document.createElement('div');
    msgDiv.className = `message ${role}`;
    if (id) msgDiv.id = id;
    
    const bubbleDiv = document.createElement('div');
    bubbleDiv.className = 'bubble';
    bubbleDiv.textContent = content;
    
    msgDiv.appendChild(bubbleDiv);
    chatBox.appendChild(msgDiv);
    
    // Auto scroll to bottom
    chatBox.scrollTop = chatBox.scrollHeight;
}

// Voice Functions
function toggleRecording() {
    if (!recognition) return;

    if (isRecording) {
        stopRecording();
    } else {
        startRecording();
    }
}

function startRecording() {
    isRecording = true;
    micBtn.classList.add('recording');
    window.speechSynthesis.cancel(); // Stop talking if we want to listen
    recognition.start();
}

function stopRecording() {
    isRecording = false;
    micBtn.classList.remove('recording');
    recognition.stop();
}

function stopAudio() {
    window.speechSynthesis.cancel();
}

function speakText(text) {
    if ('speechSynthesis' in window) {
        const utterance = new SpeechSynthesisUtterance(text);
        
        const setVoiceAndSpeak = () => {
            const voices = window.speechSynthesis.getVoices();
            
            // Strictly filter for English voices first to avoid weird accents
            const englishVoices = voices.filter(v => v.lang.startsWith('en'));
            
            // Pick only 1 specifically 'Natural' voice
            const bestVoice = englishVoices.find(v => v.name.includes('Natural')) || englishVoices[0];
            
            if (bestVoice) utterance.voice = bestVoice;
            
            // Cancel any stuck previous speech before starting new one
            window.speechSynthesis.cancel();
            
            // Reset to default pitch and rate. Custom values often distort the voice.
            utterance.rate = 1.0; 
            utterance.pitch = 1.0; 
            window.speechSynthesis.speak(utterance);
        };

        // Handle case where voices are not loaded yet
        if (window.speechSynthesis.getVoices().length === 0) {
            window.speechSynthesis.onvoiceschanged = setVoiceAndSpeak;
        } else {
            setVoiceAndSpeak();
        }
    }
}

// Initialize voices (sometimes takes a moment to load)
if ('speechSynthesis' in window) {
    window.speechSynthesis.onvoiceschanged = () => {
        window.speechSynthesis.getVoices();
    };
}
