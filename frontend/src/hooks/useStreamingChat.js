import { useState, useCallback } from 'react';

export function useStreamingChat(fileId) {
  const [messages, setMessages] = useState([]);
  const [isStreaming, setIsStreaming] = useState(false);

  const sendMessage = useCallback(async (question) => {
    const userMsg = { id: Date.now().toString(), role: 'user', content: question };
    setMessages(prev => [...prev, userMsg]);
    setIsStreaming(true);

    const botMsgId = (Date.now() + 1).toString();
    setMessages(prev => [...prev, { id: botMsgId, role: 'assistant', content: '', sources: [], timestamps: [] }]);

    try {
      const token = localStorage.getItem('access_token');
      
      const response = await fetch(`/api/v1/chat/${fileId}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          question,
          chat_history: messages.map(m => ({
            question: m.role === 'user' ? m.content : '',
            answer: m.role === 'assistant' ? m.content : ''
          })).filter(m => m.question || m.answer)
        })
      });

      const reader = response.body.getReader();
      const decoder = new TextDecoder("utf-8");

      let done = false;
      while (!done) {
        const { value, done: readerDone } = await reader.read();
        done = readerDone;
        if (value) {
          const chunk = decoder.decode(value, { stream: true });
          const lines = chunk.split('\n');
          
          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const dataStr = line.replace('data: ', '').trim();
              if (dataStr) {
                try {
                  const data = JSON.parse(dataStr);
                  if (data.done) {
                    setMessages(prev => prev.map(m => 
                      m.id === botMsgId ? { ...m, sources: data.sources, timestamps: data.timestamps } : m
                    ));
                  } else {
                    setMessages(prev => prev.map(m => 
                      m.id === botMsgId ? { ...m, content: m.content + data.token } : m
                    ));
                  }
                } catch (e) {
                  console.error("Error parsing SSE JSON", e);
                }
              }
            }
          }
        }
      }
    } catch (error) {
      console.error("Chat error:", error);
      setMessages(prev => prev.map(m => 
        m.id === botMsgId ? { ...m, content: m.content + "\n\n**Error:** Failed to reach server." } : m
      ));
    } finally {
      setIsStreaming(false);
    }
  }, [fileId, messages]);

  return { messages, sendMessage, isStreaming };
}
