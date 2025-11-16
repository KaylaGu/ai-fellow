import React, { useState, useEffect, useRef } from 'react';
import './App.css';
import VoiceInterface from './components/VoiceInterface';
import ChatInterface from './components/ChatInterface';
import EmotionModeToggle from './components/EmotionModeToggle';
import StyleAnalysis from './components/StyleAnalysis';

interface Message {
  id: string;
  text: string;
  sender: 'user' | 'assistant';
  timestamp: Date;
  emotionAnalysis?: any;
}

function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isListening, setIsListening] = useState(false);
  const [isEmotionMode, setIsEmotionMode] = useState(false);
  const [styleAnalysis, setStyleAnalysis] = useState<any>(null);
  const [userId] = useState<number | null>(null); // In production, get from auth

  const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

  useEffect(() => {
    // Load conversation history
    loadConversations();
    // Load style analysis
    loadStyleAnalysis();
  }, []);

  const loadConversations = async () => {
    try {
      const url = userId ? `${API_BASE_URL}/api/conversations?user_id=${userId}` : `${API_BASE_URL}/api/conversations`;
      const response = await fetch(url);
      const data = await response.json();
      
      const loadedMessages: Message[] = [];
      data.conversations.forEach((conv: any) => {
        loadedMessages.push({
          id: `user-${conv.id}`,
          text: conv.transcript,
          sender: 'user',
          timestamp: new Date(conv.created_at)
        });
        loadedMessages.push({
          id: `assistant-${conv.id}`,
          text: conv.ai_response,
          sender: 'assistant',
          timestamp: new Date(conv.created_at),
          emotionAnalysis: conv.emotion_scores
        });
      });
      
      setMessages(loadedMessages);
    } catch (error) {
      console.error('Error loading conversations:', error);
    }
  };

  const loadStyleAnalysis = async () => {
    try {
      const url = userId ? `${API_BASE_URL}/api/style/analyze?user_id=${userId}` : `${API_BASE_URL}/api/style/analyze`;
      const response = await fetch(url);
      const data = await response.json();
      setStyleAnalysis(data);
    } catch (error) {
      console.error('Error loading style analysis:', error);
    }
  };

  const handleSendMessage = async (text: string) => {
    if (!text.trim()) return;

    // Add user message
    const userMessage: Message = {
      id: `user-${Date.now()}`,
      text,
      sender: 'user',
      timestamp: new Date()
    };
    setMessages(prev => [...prev, userMessage]);

    try {
      const response = await fetch(`${API_BASE_URL}/api/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: text,
          user_id: userId,
          mode: isEmotionMode ? 'emotion' : 'general'
        })
      });

      const data = await response.json();
      
      const assistantMessage: Message = {
        id: `assistant-${Date.now()}`,
        text: data.response,
        sender: 'assistant',
        timestamp: new Date(),
        emotionAnalysis: data.emotion_analysis
      };
      
      setMessages(prev => [...prev, assistantMessage]);
      
      // Reload style analysis after new conversation
      loadStyleAnalysis();
    } catch (error) {
      console.error('Error sending message:', error);
      const errorText = error instanceof Error && error.message.includes('quota') 
        ? 'OpenAI API quota exceeded. Please check your billing at https://platform.openai.com/account/billing'
        : 'Sorry, I encountered an error. Please try again.';
      const errorMessage: Message = {
        id: `error-${Date.now()}`,
        text: errorText,
        sender: 'assistant',
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    }
  };

  const handleVoiceTranscript = (transcript: string) => {
    handleSendMessage(transcript);
  };

  return (
    <div className="App">
      <div className="app-container">
        <header className="app-header">
          <h1>Physician AI Assistant</h1>
          <p className="subtitle">Personalized Writing & Emotion Processing</p>
        </header>

        <div className="main-content">
          <div className="left-panel">
            <EmotionModeToggle
              isEmotionMode={isEmotionMode}
              onToggle={setIsEmotionMode}
            />
            <StyleAnalysis analysis={styleAnalysis} />
          </div>

          <div className="center-panel">
            <ChatInterface
              messages={messages}
              onSendMessage={handleSendMessage}
            />
            <VoiceInterface
              isListening={isListening}
              onListeningChange={setIsListening}
              onTranscript={handleVoiceTranscript}
              apiBaseUrl={API_BASE_URL}
            />
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;

