import React from 'react';

interface MessageBubbleProps {
  role: 'user' | 'bot';
  content: string;
}

const MessageBubble: React.FC<MessageBubbleProps> = ({ role, content }) => {
  const isUser = role === 'user';

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`p-3 rounded-lg max-w-md break-words whitespace-pre-wrap ${
          isUser ? 'bg-blue-500 text-white' : 'bg-gray-200 text-black'
        }`}
      >
        {content}
      </div>
    </div>
  );
};

export default MessageBubble;
