// State Management
let characterName = "";
let personality = "";
let neverSay = "";
let chatHistory = []; // [{role: 'user'|'model', content: string}]
let limitReached = false;

// DOM Elements
const definitionPanel = document.getElementById("definition-panel");
const chatPanel = document.getElementById("chat-panel");
const characterForm = document.getElementById("character-form");
const chatForm = document.getElementById("chat-form");
const chatMessages = document.getElementById("chat-messages");
const chatInput = document.getElementById("chat-input");
const chatInputArea = document.getElementById("chat-input-area");
const chatTitle = document.getElementById("chat-title");
const messageCounter = document.getElementById("message-counter");
const btnRestart = document.getElementById("btn-restart");
const btnSubmit = document.getElementById("btn-submit");
const btnSend = document.getElementById("btn-send");
const chatLimitMessage = document.getElementById("chat-limit-message");
const chatErrorMessage = document.getElementById("chat-error-message");
const constraintGroup = document.querySelector(".constraint-group");

// Form Submission - Bring Character to Life
characterForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    
    // 1. Get values
    characterName = document.getElementById("char-name").value.trim();
    personality = document.getElementById("char-personality").value.trim();
    neverSay = document.getElementById("char-never-say").value.trim();
    
    if (!characterName || !personality || !neverSay) return;
    
    // 2. Lock definition panel
    definitionPanel.classList.add("locked");
    btnSubmit.disabled = true;
    
    // 3. Show chat panel
    chatPanel.classList.remove("hidden");
    chatTitle.textContent = characterName;
    btnRestart.classList.add("hidden");
    chatLimitMessage.classList.add("hidden");
    chatErrorMessage.classList.add("hidden");
    
    // 4. Initialize session
    chatHistory = [];
    limitReached = false;
    updateCounter();
    
    // 5. Fetch first greeting message from AI
    await fetchResponse("System: Please initiate the conversation in character by greeting the user.", true);
});

// Send Chat Message
chatForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (limitReached) return;
    
    const userMessage = chatInput.value.trim();
    if (!userMessage) return;
    
    // Clear input immediately
    chatInput.value = "";
    
    // Append to UI and state
    appendMessage("user", userMessage);
    chatHistory.push({ role: "user", content: userMessage });
    updateCounter();
    
    // Fetch response
    await fetchResponse(userMessage, false);
});

// Restart Session
btnRestart.addEventListener("click", () => {
    // Unlock panel
    definitionPanel.classList.remove("locked");
    btnSubmit.disabled = false;
    
    // Reset Form
    document.getElementById("char-name").focus();
    
    // Hide chat panel
    chatPanel.classList.add("hidden");
    chatMessages.innerHTML = "";
    chatHistory = [];
    limitReached = false;
});

// Fetch Response from FastAPI Server
async function fetchResponse(messageText, isInitialGreeting = false) {
    showTypingIndicator();
    chatErrorMessage.classList.add("hidden");
    
    // Disable inputs during fetch
    chatInput.disabled = true;
    btnSend.disabled = true;
    
    try {
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                characterName: characterName,
                personality: personality,
                neverSay: neverSay,
                chatHistory: chatHistory,
                newMessage: messageText
            })
        });
        
        removeTypingIndicator();
        
        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.detail || "Server error");
        }
        
        const data = await response.json();
        
        // Append response to UI & history (do not add the hidden system trigger to history)
        appendMessage("model", data.reply);
        
        if (!isInitialGreeting) {
            // Already added user message to history, now add model reply
            chatHistory.push({ role: "model", content: data.reply });
        } else {
            // For the initial greeting, the backend reply is the first message in history
            chatHistory.push({ role: "model", content: data.reply });
        }
        
        limitReached = data.limitReached;
        updateCounter();
        
        // Visual cue showing the constraint is active
        triggerConstraintPulse();
        
        if (limitReached) {
            lockChatInput();
        }
        
    } catch (error) {
        console.error("Error generating reply:", error);
        removeTypingIndicator();
        chatErrorMessage.classList.remove("hidden");
        
        // If we failed on user message, remove it from state so they can retry
        if (!isInitialGreeting && chatHistory.length > 0 && chatHistory[chatHistory.length - 1].role === "user") {
            chatHistory.pop();
            updateCounter();
        }
    } finally {
        if (!limitReached) {
            chatInput.disabled = false;
            btnSend.disabled = false;
            chatInput.focus();
        }
    }
}

// Helper: Append Message to Chat Bubble Area
function appendMessage(role, content) {
    const bubble = document.createElement("div");
    bubble.classList.add("bubble", role);
    bubble.textContent = content;
    chatMessages.appendChild(bubble);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Helper: Typing Indicator
function showTypingIndicator() {
    const indicator = document.createElement("div");
    indicator.classList.add("bubble", "model", "typing");
    indicator.id = "typing-indicator";
    indicator.innerHTML = '<span class="dot"></span><span class="dot"></span><span class="dot"></span>';
    chatMessages.appendChild(indicator);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function removeTypingIndicator() {
    const indicator = document.getElementById("typing-indicator");
    if (indicator) {
        indicator.remove();
    }
}

// Helper: Update Message Counter
function updateCounter() {
    // Each exchange (1 user + 1 model message) counts as 1.
    // Initial greeting is model only (0 user messages).
    // Let's count the number of user messages sent.
    const userMessageCount = chatHistory.filter(m => m.role === "user").length;
    messageCounter.textContent = `Message ${userMessageCount} of 5`;
}

// Helper: Pulse Constraint Group
function triggerConstraintPulse() {
    constraintGroup.classList.remove("constraint-pulse");
    void constraintGroup.offsetWidth; // Trigger reflow to restart animation
    constraintGroup.classList.add("constraint-pulse");
}

// Helper: Lock Chat Input on Session End
function lockChatInput() {
    chatInput.disabled = true;
    btnSend.disabled = true;
    chatInputArea.classList.add("hidden");
    chatLimitMessage.classList.remove("hidden");
    btnRestart.classList.remove("hidden");
}
