import React, { useState, useRef, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { 
  ArrowLeft, 
  Send, 
  User, 
  Bot,
  Info,
  ChevronRight,
  Database,
  Sparkles
} from 'lucide-react';
import { type Message, type Lead } from '../types';

const ChatPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [inputValue, setInputValue] = useState('');
  const scrollRef = useRef<HTMLDivElement>(null);

  // Mock lead
  const lead: Lead = { 
    id: '1', 
    name: 'John Doe', 
    email: 'john@example.com', 
    phone: '123-456-7890',
    business_name: 'Acme Corp', 
    status: 'Qualified', 
    score: 8, 
    source: 'inbound',
    created_at: '2023-06-01T10:00:00Z',
    updated_at: '2023-06-01T12:00:00Z'
  };

  // Mock messages
  const [messages, setMessages] = useState<Message[]>([
    { id: '1', lead_id: '1', sender: 'lead', content: 'Hi, I saw your ad about AI agents. How does it work?', timestamp: '2023-06-01T10:00:00Z' },
    { id: '2', lead_id: '1', sender: 'ai', content: 'Hello! Our AI agents act as 24/7 receptionists for your business. They can answer questions, capture lead info, and even book meetings directly into your calendar. What kind of business do you run?', timestamp: '2023-06-01T10:00:30Z' },
    { id: '3', lead_id: '1', sender: 'lead', content: 'I run a manufacturing shop. We miss a lot of calls after 5 PM.', timestamp: '2023-06-01T10:01:45Z' },
    { id: '4', lead_id: '1', sender: 'ai', content: 'That\'s a perfect use case. Our agents never sleep and can handle those after-hours inquiries instantly. Would you like to see how we could set this up for Acme Corp?', timestamp: '2023-06-01T10:02:15Z' },
    { id: '5', lead_id: '1', sender: 'lead', content: 'Yes, I\'m interested. What\'s the cost?', timestamp: '2023-06-01T10:05:00Z' },
    { id: '6', lead_id: '1', sender: 'ai', content: 'We have packages starting from $700 for a basic setup. For a manufacturing business like yours, our Business Growth Package at $900 might be the best fit as it includes enhanced lead management. Shall I send you a detailed breakdown?', timestamp: '2023-06-01T10:05:30Z' },
  ]);

  const extractedData = [
    { field: 'Business Name', value: 'Acme Corp', confidence: 'High' },
    { field: 'Industry', value: 'Manufacturing', confidence: 'High' },
    { field: 'Pain Point', value: 'After-hours missed calls', confidence: 'High' },
    { field: 'Budget', value: '$900-$1000 range', confidence: 'Medium' },
  ];

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSendMessage = (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputValue.trim()) return;

    const newMessage: Message = {
      id: Date.now().toString(),
      lead_id: id || '1',
      sender: 'agent',
      content: inputValue,
      timestamp: new Date().toISOString()
    };

    setMessages([...messages, newMessage]);
    setInputValue('');
  };

  return (
    <div className="h-[calc(100vh-8rem)] flex flex-col space-y-4">
      <div className="flex items-center space-x-4 flex-shrink-0">
        <button 
          onClick={() => navigate(`/leads/${id}`)}
          className="p-2 rounded-full hover:bg-gray-200 text-gray-500 transition-colors"
        >
          <ArrowLeft size={20} />
        </button>
        <div>
          <h2 className="text-xl font-bold text-gray-900">Conversation with {lead.name}</h2>
          <p className="text-xs text-gray-500">AI Receptionist Active • Acme Corp</p>
        </div>
      </div>

      <div className="flex-1 flex overflow-hidden gap-6">
        {/* Chat Area */}
        <div className="flex-1 flex flex-col bg-white rounded-xl shadow-lg overflow-hidden border border-gray-100">
          <div 
            ref={scrollRef}
            className="flex-1 overflow-y-auto p-6 space-y-4 bg-gray-50"
          >
            {messages.map((msg) => (
              <div 
                key={msg.id} 
                className={`flex items-start space-x-3 ${msg.sender === 'lead' ? '' : 'flex-row-reverse space-x-reverse'}`}
              >
                <div className={`flex-shrink-0 h-8 w-8 rounded-full flex items-center justify-center ${
                  msg.sender === 'lead' ? 'bg-indigo-100 text-indigo-700' : 
                  msg.sender === 'ai' ? 'bg-purple-100 text-purple-700' : 'bg-gray-100 text-gray-700'
                }`}>
                  {msg.sender === 'lead' ? <User size={16} /> : 
                   msg.sender === 'ai' ? <Bot size={16} /> : <Info size={16} />}
                </div>
                <div className={`max-w-[70%] group`}>
                  <div className={`p-4 rounded-2xl shadow-sm ${
                    msg.sender === 'lead' 
                      ? 'bg-white text-gray-900 rounded-tl-none border border-gray-100' 
                      : msg.sender === 'ai' 
                        ? 'bg-indigo-600 text-white rounded-tr-none'
                        : 'bg-indigo-100 text-indigo-900 rounded-tr-none border border-indigo-200'
                  }`}>
                    <p className="text-sm leading-relaxed">{msg.content}</p>
                  </div>
                  <p className={`text-[10px] mt-1 ${msg.sender === 'lead' ? 'text-gray-400 text-left' : 'text-gray-400 text-right'}`}>
                    {msg.sender === 'ai' ? 'AI Assistant • ' : msg.sender === 'agent' ? 'Sales Rep • ' : ''}
                    {new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </p>
                </div>
              </div>
            ))}
          </div>

          {/* Input */}
          <div className="p-4 bg-white border-t border-gray-100">
            <form onSubmit={handleSendMessage} className="flex space-x-2">
              <input
                type="text"
                className="flex-1 border-gray-200 rounded-full px-4 py-2 focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
                placeholder="Take over the conversation..."
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
              />
              <button 
                type="submit"
                className="bg-indigo-600 text-white p-2 rounded-full hover:bg-indigo-700 transition-colors shadow-sm"
              >
                <Send size={18} />
              </button>
            </form>
            <p className="text-[10px] text-center text-gray-400 mt-2">
              Note: Sending a message will pause the AI Receptionist for this lead.
            </p>
          </div>
        </div>

        {/* Sidebar Data Extraction */}
        <div className="w-80 flex flex-col space-y-4 flex-shrink-0 overflow-y-auto">
          <div className="bg-white rounded-xl shadow-lg p-5 border border-gray-100">
            <h3 className="text-sm font-bold text-gray-900 mb-4 flex items-center">
              <Sparkles className="h-4 w-4 text-purple-500 mr-2" />
              Real-time Extraction
            </h3>
            <div className="space-y-3">
              {extractedData.map((data, i) => (
                <div key={i} className="p-3 bg-gray-50 rounded-lg border border-gray-100">
                  <p className="text-[10px] uppercase tracking-wider font-bold text-gray-400">{data.field}</p>
                  <div className="flex justify-between items-center mt-1">
                    <p className="text-sm font-medium text-gray-900">{data.value}</p>
                    <span className="text-[10px] bg-green-100 text-green-700 px-1.5 rounded font-bold">{data.confidence}</span>
                  </div>
                </div>
              ))}
            </div>
            <button className="w-full mt-4 py-2 text-xs font-bold text-indigo-600 hover:text-indigo-700 flex items-center justify-center">
              View All Data <ChevronRight size={14} className="ml-1" />
            </button>
          </div>

          <div className="bg-white rounded-xl shadow-lg p-5 border border-gray-100">
            <h3 className="text-sm font-bold text-gray-900 mb-4 flex items-center">
              <Database className="h-4 w-4 text-indigo-500 mr-2" />
              AI Memory
            </h3>
            <div className="space-y-4">
              <div className="text-xs text-gray-600 leading-relaxed">
                Lead mentioned they are a "manufacturing shop" and "miss a lot of calls after 5 PM". 
                Expressed interest in pricing and set up time.
              </div>
              <div className="pt-4 border-t border-gray-50">
                <p className="text-[10px] font-bold text-gray-400 uppercase tracking-wider mb-2">Internal Tags</p>
                <div className="flex flex-wrap gap-2">
                  <span className="px-2 py-1 bg-blue-50 text-blue-700 rounded text-[10px] font-bold">#manufacturing</span>
                  <span className="px-2 py-1 bg-purple-50 text-purple-700 rounded text-[10px] font-bold">#after-hours-need</span>
                  <span className="px-2 py-1 bg-green-50 text-green-700 rounded text-[10px] font-bold">#price-sensitive</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ChatPage;
