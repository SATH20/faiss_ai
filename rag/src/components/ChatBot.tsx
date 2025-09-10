import React, { useState, useEffect, useRef } from 'react';
import MessageBubble from './Message';

const ChatBox = () => {
  const [messages, setMessages] = useState<{ role: 'user' | 'bot'; content: string }[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Scroll chat to bottom on each message update
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    const userMessage = { role: 'user' as const, content: input };
    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const res = await fetch('http://127.0.0.1:8000/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: input }),
      });

      if (!res.ok) {
        throw new Error(`HTTP error ${res.status}`);
      }

      const data = await res.json();

      const botMessage = {
        role: 'bot' as const,
        content: data.response?.trim() || 'Sorry, I did not receive a valid response.',
      };
      setMessages((prev) => [...prev, botMessage]);
    } catch (error) {
      const errMessage = {
        role: 'bot' as const,
        content: 'Error fetching response. Please try again.',
      };
      setMessages((prev) => [...prev, errMessage]);
      console.error('Fetch error:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      e.preventDefault(); // Prevents form submission or newline input
      sendMessage();
    }
  };

  return (
    <div className="h-screen w-full flex flex-col justify-between bg-gray-100 p-4">
      <div
        className="flex-1 overflow-y-auto space-y-3 px-2"
        aria-live="polite"
        aria-label="Chat conversation"
      >
        {messages.length === 0 && (
          <p className="text-center text-gray-500 mt-10 select-none">
            Ask me anything about the documentation!
          </p>
        )}
        {messages.map((msg, idx) => (
          <MessageBubble key={idx} role={msg.role} content={msg.content} />
        ))}
        <div ref={messagesEndRef} />
      </div>

      <div className="flex mt-4">
        <input
          type="text"
          className="flex-1 p-3 border rounded-l focus:outline-none focus:ring-2 focus:ring-blue-400"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder={loading ? 'Waiting for response...' : 'Ask something...'}
          onKeyDown={handleKeyDown}    // <-- Enter key handler here
          aria-label="User question input"
          disabled={loading}
          autoFocus
        />
        <button
          onClick={sendMessage}
          disabled={loading || !input.trim()}
          className={`px-5 rounded-r text-white ${
            loading || !input.trim()
              ? 'bg-blue-300 cursor-not-allowed'
              : 'bg-blue-600 hover:bg-blue-700'
          } transition-colors duration-200`}
          aria-label="Send message"
          type="button"
        >
          {loading ? 'Sending...' : 'Send'}
        </button>
      </div>
    </div>
  );
};

export default ChatBox;
