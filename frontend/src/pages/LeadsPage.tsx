import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Search, 
  Filter, 
  ChevronRight,
  UserPlus
} from 'lucide-react';
import { type Lead, type LeadStatus } from '../types';

const LeadsPage: React.FC = () => {
  const navigate = useNavigate();
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState<LeadStatus | 'All'>('All');

  // Mock data
  const leads: Lead[] = [
    { 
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
    },
    { 
      id: '2', 
      name: 'Jane Smith', 
      email: 'jane@techglobal.com',
      phone: '987-654-3210',
      business_name: 'Global Tech', 
      status: 'New', 
      score: 6, 
      source: 'inbound',
      created_at: '2023-06-02T14:30:00Z',
      updated_at: '2023-06-02T14:30:00Z'
    },
    { 
      id: '3', 
      name: 'Mike Johnson', 
      email: 'mike@plumbing.com',
      phone: '555-123-4567',
      business_name: 'Mike\'s Plumbing', 
      status: 'Booked', 
      score: 9, 
      source: 'outbound',
      created_at: '2023-05-28T09:00:00Z',
      updated_at: '2023-06-01T15:00:00Z'
    },
    { 
      id: '4', 
      name: 'Sarah Williams', 
      email: 'sarah@lawyer.com',
      phone: '555-987-6543',
      business_name: 'Williams Law', 
      status: 'New', 
      score: 4, 
      source: 'inbound',
      created_at: '2023-06-03T11:20:00Z',
      updated_at: '2023-06-03T11:20:00Z'
    },
    { 
      id: '5', 
      name: 'Robert Brown', 
      email: 'robert@bakery.com',
      phone: '555-222-3333',
      business_name: 'Bob\'s Bakery', 
      status: 'Closed', 
      score: 10, 
      source: 'inbound',
      created_at: '2023-05-20T10:00:00Z',
      updated_at: '2023-05-25T14:00:00Z'
    },
  ];

  const filteredLeads = leads.filter(lead => {
    const matchesSearch = lead.name.toLowerCase().includes(searchTerm.toLowerCase()) || 
                          lead.business_name.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesStatus = statusFilter === 'All' || lead.status === statusFilter;
    return matchesSearch && matchesStatus;
  });

  const getStatusColor = (status: LeadStatus) => {
    switch (status) {
      case 'New': return 'bg-gray-100 text-gray-800';
      case 'Qualified': return 'bg-green-100 text-green-800';
      case 'Booked': return 'bg-blue-100 text-blue-800';
      case 'Closed': return 'bg-indigo-100 text-indigo-800';
      case 'Lost': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between space-y-4 sm:space-y-0">
        <h2 className="text-2xl font-bold text-gray-900">Lead Management</h2>
        <button className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-indigo-600 hover:bg-indigo-700">
          <UserPlus className="mr-2 h-4 w-4" />
          Add Lead
        </button>
      </div>

      {/* Filters */}
      <div className="bg-white p-4 shadow rounded-lg flex flex-col md:flex-row md:items-center space-y-4 md:space-y-0 md:space-x-4">
        <div className="flex-1 relative">
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
            <Search className="h-5 w-5 text-gray-400" />
          </div>
          <input
            type="text"
            className="block w-full pl-10 pr-3 py-2 border border-gray-300 rounded-md leading-5 bg-white placeholder-gray-500 focus:outline-none focus:placeholder-gray-400 focus:ring-1 focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
            placeholder="Search leads by name or business..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
        <div className="flex items-center space-x-2">
          <Filter className="h-5 w-5 text-gray-400" />
          <select
            className="block w-full pl-3 pr-10 py-2 text-base border-gray-300 focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm rounded-md"
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value as any)}
          >
            <option value="All">All Statuses</option>
            <option value="New">New</option>
            <option value="Qualified">Qualified</option>
            <option value="Booked">Booked</option>
            <option value="Closed">Closed</option>
            <option value="Lost">Lost</option>
          </select>
        </div>
      </div>

      {/* Table */}
      <div className="bg-white shadow overflow-hidden sm:rounded-md">
        <ul role="list" className="divide-y divide-gray-200">
          {filteredLeads.map((lead) => (
            <li key={lead.id}>
              <div 
                className="block hover:bg-gray-50 cursor-pointer transition-colors"
                onClick={() => navigate(`/leads/${lead.id}`)}
              >
                <div className="flex items-center px-4 py-4 sm:px-6">
                  <div className="min-w-0 flex-1 flex items-center">
                    <div className="flex-shrink-0">
                      <div className="h-12 w-12 rounded-full bg-indigo-100 flex items-center justify-center text-indigo-700 font-bold text-lg">
                        {lead.name.charAt(0)}
                      </div>
                    </div>
                    <div className="min-w-0 flex-1 px-4 md:grid md:grid-cols-2 md:gap-4">
                      <div>
                        <p className="text-sm font-medium text-indigo-600 truncate">{lead.name}</p>
                        <p className="mt-1 flex items-center text-sm text-gray-500">
                          <span className="truncate">{lead.business_name}</span>
                        </p>
                      </div>
                      <div className="hidden md:block">
                        <div>
                          <p className="text-sm text-gray-900">
                            Score: <span className="font-bold text-indigo-600">{lead.score}/10</span>
                          </p>
                          <p className="mt-1 flex items-center text-sm text-gray-500">
                            Source: {lead.source}
                          </p>
                        </div>
                      </div>
                    </div>
                  </div>
                  <div className="flex items-center space-x-4">
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(lead.status)}`}>
                      {lead.status}
                    </span>
                    <ChevronRight className="h-5 w-5 text-gray-400" />
                  </div>
                </div>
              </div>
            </li>
          ))}
        </ul>
        {filteredLeads.length === 0 && (
          <div className="py-12 text-center">
            <p className="text-gray-500">No leads found matching your criteria.</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default LeadsPage;
