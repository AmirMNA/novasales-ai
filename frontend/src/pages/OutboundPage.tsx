import React, { useState } from 'react';
import { 
  Send, 
  Check, 
  X, 
  Edit3, 
  Search, 
  Eye, 
  UserPlus,
  Sparkles,
  ArrowRight
} from 'lucide-react';
import { type OutboundDraft } from '../types';

const OutboundPage: React.FC = () => {
  type ExtendedDraft = OutboundDraft & { name: string; business: string; source: string };
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedDraft, setSelectedDraft] = useState<ExtendedDraft | null>(null);

  const drafts: ExtendedDraft[] = [
    { 
      id: '1', 
      lead_id: '101', 
      name: 'Sarah Miller', 
      business: 'Miller Real Estate',
      source: 'LinkedIn Search',
      content: 'Hi Sarah, I noticed your real estate team is growing rapidly. We help agencies like yours handle after-hours inquiries with AI receptionists so you never miss a hot lead. Would you be open to a 5-min chat about how we can save you 10+ hours a week?', 
      status: 'pending', 
      created_at: '2023-06-05T09:00:00Z' 
    },
    { 
      id: '2', 
      lead_id: '102', 
      name: 'David Chen', 
      business: 'Chen Consulting',
      source: 'Google Maps Search',
      content: 'Hello David, I saw that Chen Consulting is a top-rated service provider in the area. We noticed many consultants miss qualified leads because they are busy in meetings. Our AI system qualifies and books appointments for you while you work. Can I send over a quick demo video?', 
      status: 'pending', 
      created_at: '2023-06-05T10:30:00Z' 
    },
    { 
      id: '3', 
      lead_id: '103', 
      name: 'Elena Rodriguez', 
      business: 'Elena\'s Design Studio',
      source: 'Apollo.io',
      content: 'Hi Elena, your recent work on the urban renewal project was impressive. I think your studio could benefit from an AI assistant that handles the initial design inquiry vetting. It would filter out low-budget leads automatically. Would that be helpful?', 
      status: 'pending', 
      created_at: '2023-06-05T11:15:00Z' 
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between space-y-4 sm:space-y-0">
        <h2 className="text-2xl font-bold text-gray-900">Outbound Assistant</h2>
        <button className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-indigo-600 hover:bg-indigo-700">
          <UserPlus className="mr-2 h-4 w-4" />
          Find New Leads
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Drafts List */}
        <div className="lg:col-span-2 space-y-4">
          <div className="bg-white shadow rounded-lg p-4 flex items-center space-x-4">
            <div className="flex-1 relative">
              <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <Search className="h-5 w-5 text-gray-400" />
              </div>
              <input
                type="text"
                className="block w-full pl-10 pr-3 py-2 border border-gray-300 rounded-md leading-5 bg-white placeholder-gray-500 focus:outline-none focus:placeholder-gray-400 focus:ring-1 focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
                placeholder="Search drafts..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
            </div>
            <div className="text-sm font-medium text-gray-500">
              {drafts.length} Pending Drafts
            </div>
          </div>

          <div className="space-y-4">
            {drafts.map((draft) => (
              <div 
                key={draft.id} 
                className={`bg-white shadow rounded-lg p-6 border-l-4 transition-all cursor-pointer ${
                  selectedDraft?.id === draft.id ? 'border-indigo-600 ring-1 ring-indigo-600' : 'border-purple-400 hover:border-indigo-400'
                }`}
                onClick={() => setSelectedDraft(draft)}
              >
                <div className="flex justify-between items-start mb-4">
                  <div>
                    <h3 className="text-lg font-bold text-gray-900">{draft.name}</h3>
                    <p className="text-sm text-gray-500">{draft.business} • via {draft.source}</p>
                  </div>
                  <div className="flex space-x-2">
                    <button className="p-2 text-green-600 hover:bg-green-50 rounded-full transition-colors border border-green-100 shadow-sm" title="Approve & Send">
                      <Check size={20} />
                    </button>
                    <button className="p-2 text-red-600 hover:bg-red-50 rounded-full transition-colors border border-red-100 shadow-sm" title="Reject">
                      <X size={20} />
                    </button>
                    <button className="p-2 text-gray-400 hover:bg-gray-50 rounded-full transition-colors border border-gray-100 shadow-sm" title="Edit">
                      <Edit3 size={20} />
                    </button>
                  </div>
                </div>
                <div className="bg-gray-50 p-4 rounded-lg text-sm text-gray-700 italic border border-gray-100 line-clamp-2">
                  "{draft.content}"
                </div>
                <div className="mt-4 flex items-center justify-between text-xs text-gray-400">
                  <span className="flex items-center">
                    <Sparkles size={12} className="mr-1 text-purple-400" /> AI Generated
                  </span>
                  <span>{new Date(draft.created_at).toLocaleString()}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Preview / Detail Column */}
        <div className="space-y-6">
          {selectedDraft ? (
            <div className="bg-white shadow-xl rounded-xl p-6 border border-indigo-100 sticky top-6">
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-lg font-bold text-gray-900">Draft Preview</h3>
                <span className="px-2 py-1 bg-purple-100 text-purple-700 text-[10px] font-bold rounded uppercase">Pending Approval</span>
              </div>
              
              <div className="space-y-4">
                <div className="p-4 bg-indigo-50 rounded-lg border border-indigo-100">
                  <label className="block text-[10px] font-bold text-indigo-400 uppercase tracking-wider mb-2">Message Content</label>
                  <textarea 
                    className="w-full bg-transparent border-none focus:ring-0 text-sm text-indigo-900 p-0"
                    rows={8}
                    value={selectedDraft.content}
                    readOnly
                  ></textarea>
                </div>

                <div className="space-y-2">
                  <button className="w-full py-3 bg-indigo-600 text-white rounded-lg font-bold shadow-md hover:bg-indigo-700 transition-all flex items-center justify-center group">
                    <Send size={18} className="mr-2 group-hover:translate-x-1 group-hover:-translate-y-1 transition-transform" />
                    Approve and Send
                  </button>
                  <div className="grid grid-cols-2 gap-2">
                    <button className="py-2 bg-white border border-gray-200 text-gray-600 rounded-lg text-sm font-medium hover:bg-gray-50 transition-colors flex items-center justify-center">
                      <Edit3 size={14} className="mr-1" /> Edit
                    </button>
                    <button className="py-2 bg-white border border-red-100 text-red-500 rounded-lg text-sm font-medium hover:bg-red-50 transition-colors flex items-center justify-center">
                      <X size={14} className="mr-1" /> Discard
                    </button>
                  </div>
                </div>

                <div className="pt-6 border-t border-gray-100">
                  <h4 className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-3">Lead Insight</h4>
                  <div className="flex items-center p-3 bg-gray-50 rounded-lg">
                    <div className="h-10 w-10 bg-indigo-100 rounded-full flex items-center justify-center text-indigo-700 font-bold mr-3">
                      {selectedDraft.name.charAt(0)}
                    </div>
                    <div>
                      <p className="text-sm font-bold text-gray-900">{selectedDraft.name}</p>
                      <button className="text-xs text-indigo-600 hover:underline flex items-center">
                        View Full Lead Profile <ArrowRight size={10} className="ml-1" />
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <div className="bg-gray-50 border-2 border-dashed border-gray-200 rounded-xl p-12 text-center flex flex-col items-center justify-center h-96">
              <Eye size={48} className="text-gray-300 mb-4" />
              <h3 className="text-lg font-medium text-gray-400">Select a draft to preview</h3>
              <p className="text-sm text-gray-400 mt-2">Review and approve AI generated outreach</p>
            </div>
          )}

          <div className="bg-indigo-900 rounded-xl p-6 text-white overflow-hidden relative">
            <Sparkles className="absolute -right-4 -top-4 h-24 w-24 text-indigo-800 opacity-50" />
            <h3 className="text-lg font-bold mb-4 relative z-10">Generate New Outbound Lead</h3>
            <form className="space-y-4 relative z-10">
              <div>
                <label className="block text-xs font-medium text-indigo-200 mb-1">Company Name or Website</label>
                <input 
                  type="text" 
                  className="w-full bg-indigo-800 border-indigo-700 rounded-md text-white text-sm focus:ring-white focus:border-white" 
                  placeholder="e.g. acme.com"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-indigo-200 mb-1">Industry Context</label>
                <input 
                  type="text" 
                  className="w-full bg-indigo-800 border-indigo-700 rounded-md text-white text-sm focus:ring-white focus:border-white" 
                  placeholder="e.g. Real Estate in Chicago"
                />
              </div>
              <button className="w-full py-2 bg-white text-indigo-900 rounded-lg font-bold text-sm hover:bg-indigo-50 transition-colors">
                Analyze and Generate Draft
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
};

export default OutboundPage;
