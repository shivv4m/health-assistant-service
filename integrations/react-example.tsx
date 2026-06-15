import React, { useState } from 'react';

// Assuming you're fetching through your Spring Boot backend which proxies the request
// The backend should forward the SSE stream to the frontend

interface Message {
    role: 'user' | 'assistant';
    content: string;
}

export const HealthChat: React.FC = () => {
    const [messages, setMessages] = useState<Message[]>([]);
    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);

    const handleSend = async () => {
        if (!input.trim()) return;
        
        const userMsg = input;
        setInput('');
        setMessages(prev => [...prev, { role: 'user', content: userMsg }]);
        setIsLoading(true);

        // We append a placeholder for the assistant message
        setMessages(prev => [...prev, { role: 'assistant', content: '' }]);

        try {
            // Making a POST request to the Spring Boot Gateway which streams from Python
            const response = await fetch('/api/gateway/chat/stream', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ 
                    user_id: 'user-uuid', 
                    session_id: 'session-uuid', 
                    message: userMsg 
                })
            });

            if (!response.body) throw new Error('No readable stream');

            const reader = response.body.getReader();
            const decoder = new TextDecoder();

            let assistantMessage = '';

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;
                
                const chunk = decoder.decode(value, { stream: true });
                
                // Parsing SSE event format: "data: {...}\n\n"
                const lines = chunk.split('\n');
                for (const line of lines) {
                    if (line.startsWith('data: ')) {
                        try {
                            const data = JSON.parse(line.substring(6));
                            if (data.chunk) {
                                assistantMessage += data.chunk;
                                setMessages(prev => {
                                    const newMessages = [...prev];
                                    newMessages[newMessages.length - 1].content = assistantMessage;
                                    return newMessages;
                                });
                            }
                        } catch (e) {
                            // ignore incomplete JSON parsing errors during stream
                        }
                    }
                }
            }
        } catch (error) {
            console.error("Chat Error:", error);
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="chat-container flex flex-col h-[600px] w-full max-w-md mx-auto border rounded-lg p-4 bg-white shadow-lg">
            <div className="flex-1 overflow-y-auto mb-4 space-y-4">
                {messages.map((msg, i) => (
                    <div key={i} className={`p-3 rounded-lg ${msg.role === 'user' ? 'bg-blue-100 ml-8' : 'bg-gray-100 mr-8'}`}>
                        {msg.content}
                    </div>
                ))}
                {isLoading && messages[messages.length-1].content === '' && (
                    <div className="text-gray-400 animate-pulse">Typing...</div>
                )}
            </div>
            <div className="flex gap-2">
                <input 
                    type="text" 
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyPress={(e) => e.key === 'Enter' && handleSend()}
                    className="flex-1 border rounded p-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                    placeholder="Ask about your health..."
                    disabled={isLoading}
                />
                <button 
                    onClick={handleSend}
                    disabled={isLoading}
                    className="bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600 disabled:opacity-50"
                >
                    Send
                </button>
            </div>
        </div>
    );
};
