const chatMessages = document.getElementById('chat-messages');
const chatInput = document.getElementById('chat-input');
const sendButton = document.getElementById('send-button');
const emptyState = document.getElementById('empty-state');
const loadingIndicator = document.getElementById('loading-indicator');

let isGenerating = false;
// Generate a random session ID for this user session
const sessionId = 'session_' + Math.random().toString(36).substring(2, 15);
const userId = 'demo-user';

function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function addMessage(role, content) {
    if (emptyState) {
        emptyState.style.display = 'none';
    }

    const messageDiv = document.createElement('div');
    messageDiv.className = `message-container ${role}`;
    
    const bubbleDiv = document.createElement('div');
    if (role === 'user') {
        bubbleDiv.className = 'message-bubble luxury-bubble-user ml-12';
    } else {
        bubbleDiv.className = 'message-bubble luxury-bubble-assistant mr-12';
    }
    
    // Simple markdown to HTML for bolding and line breaks
    let formattedContent = content
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\n/g, '<br>');
        
    bubbleDiv.innerHTML = formattedContent;
    messageDiv.appendChild(bubbleDiv);
    
    // Insert before the loading indicator
    chatMessages.insertBefore(messageDiv, loadingIndicator);
    scrollToBottom();
    
    return bubbleDiv; // Return so we can update it during streaming
}

let serviceKey = "";
async function fetchKey() {
    try {
        const res = await fetch('/api/key');
        const data = await res.json();
        serviceKey = data.key;
    } catch (e) {
        console.error("Failed to fetch service API key:", e);
    }
}
fetchKey();

async function sendMessage() {
    const text = chatInput.value.trim();
    if (!text || isGenerating) return;

    if (!serviceKey) {
        await fetchKey();
    }

    chatInput.value = '';
    isGenerating = true;
    sendButton.disabled = true;
    
    addMessage('user', text);
    loadingIndicator.classList.remove('hidden');
    scrollToBottom();

    // Create the assistant message bubble ahead of time for streaming
    if (emptyState) emptyState.style.display = 'none';
    
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message-container assistant';
    const bubbleDiv = document.createElement('div');
    bubbleDiv.className = 'message-bubble luxury-bubble-assistant mr-12';
    messageDiv.appendChild(bubbleDiv);
    chatMessages.insertBefore(messageDiv, loadingIndicator);
    
    let assistantContent = '';
    
    try {
        const url = `/api/chat/stream`;
        const response = await fetch(url, {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/json',
                'X-Service-Key': serviceKey
            },
            body: JSON.stringify({
                user_id: userId,
                session_id: sessionId,
                message: text
            })
        });
        
        // This simple backend might be returning SSE or just normal JSON stream
        // Assuming SSE based on Fastapi EventSourceResponse
        
        const reader = response.body.getReader();
        const decoder = new TextDecoder("utf-8");
        
        loadingIndicator.classList.add('hidden');
        
        while (true) {
            const { value, done } = await reader.read();
            if (done) break;
            
            const chunk = decoder.decode(value, { stream: true });
            
            // SSE chunks look like "event: message\r\ndata: {JSON}\r\n\r\n"
            const lines = chunk.split('\n');
            for (let line of lines) {
                if (line.startsWith('data:')) {
                    const dataStr = line.replace('data:', '').trim();
                    if (dataStr) {
                        try {
                            const dataObj = JSON.parse(dataStr);
                            if (dataObj.chunk) {
                                assistantContent += dataObj.chunk;
                                // Simple markdown formatting
                                let formattedContent = assistantContent
                                    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
                                    .replace(/\n/g, '<br>');
                                bubbleDiv.innerHTML = formattedContent;
                                scrollToBottom();
                            } else if (dataObj.detail) {
                                console.error('Error:', dataObj.detail);
                            }
                        } catch (e) {
                            // might not be JSON, could be raw string if SSE is setup differently
                            // If it's a raw string:
                            if(dataStr !== "[DONE]") {
                                 let cleanStr = dataStr;
                                 if (cleanStr.startsWith('"') && cleanStr.endsWith('"')) {
                                     try { cleanStr = JSON.parse(cleanStr); } catch(err){}
                                 }
                                 assistantContent += cleanStr;
                                 let formattedContent = assistantContent
                                    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
                                    .replace(/\n/g, '<br>');
                                 bubbleDiv.innerHTML = formattedContent;
                                 scrollToBottom();
                            }
                        }
                    }
                }
            }
        }
        
    } catch (error) {
        console.error('Chat error:', error);
        bubbleDiv.innerHTML = "<em>Sorry, I encountered an error. Please try again.</em>";
    } finally {
        isGenerating = false;
        sendButton.disabled = false;
        loadingIndicator.classList.add('hidden');
        chatInput.focus();
    }
}

sendButton.addEventListener('click', sendMessage);
chatInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        sendMessage();
    }
});
