
// TravelMate AI - Chatbot Service

let currentSessionId = null;

let isSending = false;

let isLoadingConversation = false;


// Initialize Chatbot

document.addEventListener("DOMContentLoaded", async function () {

    try {

        const user = await requireAuth();

        if (!user) {
            return;
        }

    } catch (error) {

        showChatStatus(error.message);

        document.getElementById("sendButton").disabled = true;

        return;

    }

    document.getElementById("chatForm")
        .addEventListener("submit", sendMessage);

    document.getElementById("newChatButton")
        .addEventListener("click", startNewConversation);

    document.querySelectorAll(".suggestion-button")
        .forEach(button => {

            button.addEventListener("click", function () {

                document.getElementById("chatInput").value =
                    button.dataset.question;

                document.getElementById("chatInput").focus();

            });

        });

    document.getElementById("chatInput")
        .addEventListener("keydown", function (event) {

            if (event.key === "Enter" && !event.shiftKey) {

                event.preventDefault();

                document.getElementById("chatForm").requestSubmit();

            }

        });

    await loadConversationHistory();

    const params = new URLSearchParams(window.location.search);

    const sessionId = params.get("session_id");

    if (sessionId) {

        await openConversation(sessionId);

    }

});


// Display Status

function showChatStatus(message) {

    document.getElementById("chatStatus").textContent = message;

}


// Update Loading State

function updateChatControls() {

    const busy = isSending || isLoadingConversation;

    document.getElementById("sendButton").disabled = busy;

    document.getElementById("newChatButton").disabled = busy;

}


// Send Message

async function sendMessage(event) {

    event.preventDefault();

    if (isSending || isLoadingConversation) {
        return;
    }

    const input = document.getElementById("chatInput");

    const question = input.value.trim();

    if (!question) {
        return;
    }

    isSending = true;

    updateChatControls();

    addChatMessage("user", question);

    input.value = "";

    showChatStatus("TravelMate AI is thinking...");

    const payload = {
        question: question
    };

    if (currentSessionId) {

        payload.session_id = currentSessionId;

    }

    try {

        const response = await API.post("/chat", payload);

        if (response.success === false) {

            throw new Error(
                response.error || "AI request failed."
            );

        }

        currentSessionId =
            response.session_id || currentSessionId;

        addChatMessage(

            "assistant",

            response.response || "No response was returned.",

            response.completed_agents || []

        );

        if (currentSessionId) {

            history.replaceState(
                null,
                "",
                "chatbot.html?session_id=" +
                encodeURIComponent(currentSessionId)
            );

        }

        showChatStatus("");

        await loadConversationHistory();

    } catch (error) {

        addChatMessage(
            "assistant",
            "Unable to complete your request. " + error.message
        );

        input.value = question;

        showChatStatus("Request failed. You can try again.");

    } finally {

        isSending = false;

        updateChatControls();

        input.focus();

    }

}


// Display Message Safely

function addChatMessage(role, content, agents = []) {

    const welcome = document.getElementById("chatWelcome");

    if (welcome) {
        welcome.hidden = true;
    }

    const messages = document.getElementById("chatMessages");

    const message = document.createElement("div");

    message.className =
        role === "user"
            ? "chat-message chat-user"
            : "chat-message chat-assistant";

    const label = document.createElement("strong");

    label.textContent =
        role === "user" ? "You" : "TravelMate AI";

    const text = document.createElement("div");

    text.className = "chat-message-text";

    text.textContent = String(content ?? "");

    message.append(label, text);

    if (agents.length > 0) {

        const agentInfo = document.createElement("small");

        agentInfo.className = "chat-agent-info";

        agentInfo.textContent =
            "Completed agents: " + agents.join(", ");

        message.appendChild(agentInfo);

    }

    messages.appendChild(message);

    messages.scrollTop = messages.scrollHeight;

}


// Load Conversation History

async function loadConversationHistory() {

    const container = document.getElementById("chatHistory");

    try {

        const response = await API.get("/chat/sessions");

        const sessions = Array.isArray(response)
            ? response
            : response.sessions || [];

        container.replaceChildren();

        if (sessions.length === 0) {

            container.textContent = "No previous conversations.";

            return;

        }

        sessions.forEach(session => {

            const row = document.createElement("div");

            row.className = "history-row";

            const openButton = document.createElement("button");

            openButton.className = "history-button";

            openButton.textContent =
                session.requirements?.destination ||
                session.intent ||
                "Travel conversation";

            openButton.addEventListener("click", function () {

                openConversation(session.session_id);

            });

            const deleteButton = document.createElement("button");

            deleteButton.className = "history-delete";

            deleteButton.setAttribute(
                "aria-label",
                "Delete conversation"
            );

            deleteButton.innerHTML =
                '<i data-lucide="trash-2"></i>';

            deleteButton.addEventListener("click", function () {

                deleteConversation(session.session_id);

            });

            row.append(openButton, deleteButton);

            container.appendChild(row);

        });

        initializeIcons();

    } catch (error) {

        container.textContent = error.message;

    }

}


// Open Existing Conversation

async function openConversation(sessionId) {

    if (isSending || isLoadingConversation || !sessionId) {
        return;
    }

    isLoadingConversation = true;

    updateChatControls();

    showChatStatus("Loading conversation...");

    try {

        const response = await API.get(
            `/chat/sessions/${encodeURIComponent(sessionId)}`
        );

        const messages =
            response.messages ??
            response.history ??
            response.conversation_history ??
            response.session?.messages ??
            response.data?.messages ??
            [];

        clearChatMessages();

        currentSessionId = sessionId;

        if (Array.isArray(messages)) {

            messages.forEach(message => {

                const role = message.role ?? message.type;

                if (!["user", "human", "assistant", "ai"].includes(role)) {
                    return;
                }

                const content = message.content ?? message.message;

                if (typeof content === "string") {

                    addChatMessage(

                        role === "user" || role === "human"
                            ? "user"
                            : "assistant",

                        content

                    );

                }

            });

        }

        history.replaceState(

            null,

            "",

            "chatbot.html?session_id=" +
            encodeURIComponent(sessionId)

        );

        showChatStatus("");

    } catch (error) {

        showChatStatus(error.message);

    } finally {

        isLoadingConversation = false;

        updateChatControls();

    }

}


// Clear Displayed Messages

function clearChatMessages() {

    document.querySelectorAll(".chat-message")
        .forEach(message => message.remove());

    const welcome = document.getElementById("chatWelcome");

    if (welcome) {
        welcome.hidden = false;
    }

}


// Start New Conversation

function startNewConversation() {

    if (isSending || isLoadingConversation) {
        return;
    }

    currentSessionId = null;

    clearChatMessages();

    document.getElementById("chatInput").value = "";

    showChatStatus("");

    history.replaceState(null, "", "chatbot.html");

}


// Delete Conversation

async function deleteConversation(sessionId) {

    if (isSending || isLoadingConversation) {
        return;
    }

    if (!confirm("Delete this conversation?")) {
        return;
    }

    isLoadingConversation = true;

    updateChatControls();

    try {

        await API.delete(
            `/chat/sessions/${encodeURIComponent(sessionId)}`
        );

        if (currentSessionId === sessionId) {

            currentSessionId = null;

            clearChatMessages();

            history.replaceState(null, "", "chatbot.html");

        }

        await loadConversationHistory();

        showChatStatus("Conversation deleted.");

    } catch (error) {

        showChatStatus(error.message);

    } finally {

        isLoadingConversation = false;

        updateChatControls();

    }

}
