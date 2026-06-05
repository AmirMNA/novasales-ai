import React, { useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { 
  ArrowLeft, 
  Calendar, 
  Briefcase, 
  Mail, 
  Phone,
  Clock,
  CheckCircle,
  XCircle,
  AlertCircle,
  TrendingUp,
  ChevronRight
} from 'lucide-react';
import { type Lead, type Message } from '../types';

const LeadDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState<'info' | 'conversation' | 'actions'>('info');

  // Mock lead data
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
    updated_at: '2023-06-01T12:00:00Z',
    qualification_summary: 'Owner of a small manufacturing business looking to automate their lead follow-up. Budget is around $1k/mo. High intent.',
    recommended_next_action: 'Book a discovery call to demo the AI receptionist.',
    recommended_next_action_reason: 'Lead has expressed frustration with missed calls during off-hours.'
  };

  // Mock messages
  const messages: Message[] = [
    { id: '1', lead_id: '1', sender: 'lead', content: 'Hi, I saw your ad about AI agents. How does it work?', timestamp: '2023-06-01T10:00:00Z' },
    { id: '2', lead_id: '1', sender: 'ai', content: 'Hello! Our AI agents act as 24/7 receptionists for your business. They can answer questions, capture lead info, and even book meetings directly into your calendar. What kind of business do you run?', timestamp: '2023-06-01T10:00:30Z' },
    { id: '3', lead_id: '1', sender: 'lead', content: 'I run a manufacturing shop. We miss a lot of calls after 5 PM.', timestamp: '2023-06-01T10:01:45Z' },
    { id: '4', lead_id: '1', sender: 'ai', content: 'That\'s a perfect use case. Our agents never sleep and can handle those after-hours inquiries instantly. Would you like to see how we could set this up for Acme Corp?', timestamp: '2023-06-01T10:02:15Z' },
    { id: '5', lead_id: '1', sender: 'lead', content: 'Yes, I\'m interested. What\'s the cost?', timestamp: '2023-06-01T10:05:00Z' },
  ];

  const getScoreColor = (score: number) => {
    if (score >= 8) return 'text-green-600 bg-green-50 border-green-200';
    if (score >= 5) return 'text-yellow-600 bg-yellow-50 border-yellow-200';
    return 'text-red-600 bg-red-50 border-red-200';
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center space-x-4">
        <button 
          onClick={() => navigate('/leads')}
          className="p-2 rounded-full hover:bg-gray-200 text-gray-500 transition-colors"
        >
          <ArrowLeft size={20} />
        </button>
        <div>
          <h2 className="text-2xl font-bold text-gray-900">{lead.name}</h2>
          <p className="text-sm text-gray-500">{lead.business_name} • {lead.source} lead</p>
        </div>
        <div className="ml-auto flex items-center space-x-3">
          <div className={`px-4 py-2 rounded-lg border flex flex-col items-center justify-center ${getScoreColor(lead.score)}`}>
            <span className="text-xs font-semibold uppercase tracking-wider">Score</span>
            <span className="text-xl font-bold">{lead.score}/10</span>
          </div>
          <span className="px-3 py-1 rounded-full text-sm font-medium bg-green-100 text-green-800 border border-green-200">
            {lead.status}
          </span>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column: Details & Summary */}
        <div className="lg:col-span-2 space-y-6">
          {/* Tabs */}
          <div className="bg-white rounded-lg shadow">
            <div className="border-b border-gray-200">
              <nav className="flex -mb-px" aria-label="Tabs">
                <button
                  onClick={() => setActiveTab('info')}
                  className={`w-1/3 py-4 px-1 text-center border-b-2 font-medium text-sm transition-colors ${
                    activeTab === 'info' 
                      ? 'border-indigo-500 text-indigo-600' 
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  Lead Info
                </button>
                <button
                  onClick={() => setActiveTab('conversation')}
                  className={`w-1/3 py-4 px-1 text-center border-b-2 font-medium text-sm transition-colors ${
                    activeTab === 'conversation' 
                      ? 'border-indigo-500 text-indigo-600' 
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  Conversation
                </button>
                <button
                  onClick={() => setActiveTab('actions')}
                  className={`w-1/3 py-4 px-1 text-center border-b-2 font-medium text-sm transition-colors ${
                    activeTab === 'actions' 
                      ? 'border-indigo-500 text-indigo-600' 
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  Actions
                </button>
              </nav>
            </div>

            <div className="p-6">
              {activeTab === 'info' && (
                <div className="space-y-8">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="flex items-start space-x-3">
                      <Mail className="h-5 w-5 text-gray-400 mt-0.5" />
                      <div>
                        <p className="text-sm font-medium text-gray-500">Email</p>
                        <p className="text-base text-gray-900">{lead.email}</p>
                      </div>
                    </div>
                    <div className="flex items-start space-x-3">
                      <Phone className="h-5 w-5 text-gray-400 mt-0.5" />
                      <div>
                        <p className="text-sm font-medium text-gray-500">Phone</p>
                        <p className="text-base text-gray-900">{lead.phone}</p>
                      </div>
                    </div>
                    <div className="flex items-start space-x-3">
                      <Briefcase className="h-5 w-5 text-gray-400 mt-0.5" />
                      <div>
                        <p className="text-sm font-medium text-gray-500">Business</p>
                        <p className="text-base text-gray-900">{lead.business_name}</p>
                      </div>
                    </div>
                    <div className="flex items-start space-x-3">
                      <Clock className="h-5 w-5 text-gray-400 mt-0.5" />
                      <div>
                        <p className="text-sm font-medium text-gray-500">Created</p>
                        <p className="text-base text-gray-900">{new Date(lead.created_at).toLocaleDateString()}</p>
                      </div>
                    </div>
                  </div>

                  <div className="space-y-4 pt-4 border-t border-gray-100">
                    <h3 className="text-lg font-semibold text-gray-900 flex items-center">
                      <AlertCircle className="h-5 w-5 text-indigo-500 mr-2" />
                      AI Qualification Summary
                    </h3>
                    <div className="bg-indigo-50 rounded-lg p-4 text-indigo-900 text-sm leading-relaxed">
                      {lead.qualification_summary}
                    </div>
                  </div>
                </div>
              )}

              {activeTab === 'conversation' && (
                <div className="space-y-4 max-h-[500px] overflow-y-auto pr-2">
                  {messages.map((msg) => (
                    <div 
                      key={msg.id} 
                      className={`flex ${msg.sender === 'lead' ? 'justify-start' : 'justify-end'}`}
                    >
                      <div className={`max-w-[80%] rounded-2xl p-4 ${
                        msg.sender === 'lead' 
                          ? 'bg-gray-100 text-gray-900 rounded-bl-none' 
                          : msg.sender === 'ai' 
                            ? 'bg-indigo-600 text-white rounded-br-none'
                            : 'bg-indigo-100 text-indigo-900 rounded-br-none'
                      }`}>
                        <p className="text-sm">{msg.content}</p>
                        <p className={`text-[10px] mt-1 ${msg.sender === 'ai' ? 'text-indigo-200' : 'text-gray-500'}`}>
                          {new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                        </p>
                      </div>
                    </div>
                  ))}
                  <div className="pt-4 mt-4 border-t border-gray-100">
                    <Link 
                      to={`/leads/${id}/conversation`}
                      className="text-indigo-600 hover:text-indigo-700 font-medium text-sm flex items-center justify-center"
                    >
                      Open Full Chat Interface <ChevronRight size={16} className="ml-1" />
                    </Link>
                  </div>
                </div>
              )}

              {activeTab === 'actions' && (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <button className="flex items-center justify-center space-x-2 p-4 border-2 border-indigo-600 rounded-xl text-indigo-600 font-bold hover:bg-indigo-50 transition-colors">
                    <Calendar size={20} />
                    <span>Book Discovery Call</span>
                  </button>
                  <button className="flex items-center justify-center space-x-2 p-4 border-2 border-gray-200 rounded-xl text-gray-600 font-bold hover:bg-gray-50 transition-colors">
                    <Mail size={20} />
                    <span>Send Nurture Email</span>
                  </button>
                  <button className="flex items-center justify-center space-x-2 p-4 border-2 border-green-600 rounded-xl text-green-600 font-bold hover:bg-green-50 transition-colors">
                    <CheckCircle size={20} />
                    <span>Mark as Won</span>
                  </button>
                  <button className="flex items-center justify-center space-x-2 p-4 border-2 border-red-200 rounded-xl text-red-600 font-bold hover:bg-red-50 transition-colors">
                    <XCircle size={20} />
                    <span>Disqualify Lead</span>
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Right Column: Next Steps & CRM */}
        <div className="space-y-6">
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center">
              <TrendingUp className="h-5 w-5 text-green-500 mr-2" />
              Next Recommended Step
            </h3>
            <div className="space-y-4">
              <div className="p-4 bg-green-50 rounded-lg border border-green-100">
                <p className="text-sm font-bold text-green-900">{lead.recommended_next_action}</p>
                <p className="text-xs text-green-700 mt-2 italic">
                  "{lead.recommended_next_action_reason}"
                </p>
              </div>
              <button className="w-full py-3 bg-indigo-600 text-white rounded-lg font-bold shadow-md hover:bg-indigo-700 transition-colors">
                Take Action Now
              </button>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-bold text-gray-900 mb-4">Quick CRM Updates</h3>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Status</label>
                <select className="w-full border-gray-300 rounded-md shadow-sm focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm">
                  <option>New</option>
                  <option selected>Qualified</option>
                  <option>Booked</option>
                  <option>Closed</option>
                  <option>Lost</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Assignee</label>
                <div className="flex items-center p-2 border rounded-md">
                  <div className="h-6 w-6 rounded-full bg-indigo-100 flex items-center justify-center text-indigo-700 text-xs font-bold mr-2">
                    JD
                  </div>
                  <span className="text-sm text-gray-900">John Doe (Sales)</span>
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Notes</label>
                <textarea 
                  className="w-full border-gray-300 rounded-md shadow-sm focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
                  rows={3}
                  placeholder="Add a private note..."
                ></textarea>
              </div>
              <button className="w-full py-2 bg-gray-100 text-gray-700 rounded-md font-medium hover:bg-gray-200 transition-colors">
                Save Notes
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default LeadDetailPage;
