import React from 'react';
import { 
  TrendingUp, 
  Users, 
  Calendar, 
  DollarSign,
  ArrowUpRight,
  ArrowDownRight
} from 'lucide-react';

const DashboardPage: React.FC = () => {
  const stats = [
    { name: 'Total Leads', value: '128', icon: Users, change: '+12%', changeType: 'increase' },
    { name: 'Qualified Leads', value: '42', icon: TrendingUp, change: '+5%', changeType: 'increase' },
    { name: 'Booked Calls', value: '18', icon: Calendar, change: '-2%', changeType: 'decrease' },
    { name: 'Conversion Rate', value: '14.2%', icon: DollarSign, change: '+2%', changeType: 'increase' },
  ];

  const revenuePipeline = {
    count: 42,
    min: 42 * 700,
    max: 42 * 1200
  };

  const recentLeads = [
    { id: '1', name: 'John Doe', business: 'Acme Corp', status: 'Qualified', score: 8, date: '2 hours ago' },
    { id: '2', name: 'Jane Smith', business: 'Global Tech', status: 'New', score: 6, date: '5 hours ago' },
    { id: '3', name: 'Mike Johnson', business: 'Mike\'s Plumbing', status: 'Booked', score: 9, date: '1 day ago' },
    { id: '4', name: 'Sarah Williams', business: 'Williams Law', status: 'New', score: 4, date: '1 day ago' },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold text-gray-900">Dashboard</h2>
        <div className="flex space-x-3">
          <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-green-100 text-green-800">
            Live
          </span>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map((stat) => (
          <div key={stat.name} className="bg-white overflow-hidden shadow rounded-lg">
            <div className="p-5">
              <div className="flex items-center">
                <div className="flex-shrink-0 bg-indigo-500 rounded-md p-3">
                  <stat.icon className="h-6 w-6 text-white" aria-hidden="true" />
                </div>
                <div className="ml-5 w-0 flex-1">
                  <dl>
                    <dt className="text-sm font-medium text-gray-500 truncate">{stat.name}</dt>
                    <dd className="flex items-baseline">
                      <div className="text-2xl font-semibold text-gray-900">{stat.value}</div>
                      <div className={`ml-2 flex items-baseline text-sm font-semibold ${
                        stat.changeType === 'increase' ? 'text-green-600' : 'text-red-600'
                      }`}>
                        {stat.changeType === 'increase' ? (
                          <ArrowUpRight className="self-center flex-shrink-0 h-4 w-4" aria-hidden="true" />
                        ) : (
                          <ArrowDownRight className="self-center flex-shrink-0 h-4 w-4" aria-hidden="true" />
                        )}
                        <span className="ml-1">{stat.change}</span>
                      </div>
                    </dd>
                  </dl>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Revenue Pipeline Card */}
      <div className="bg-gradient-to-r from-indigo-600 to-blue-600 rounded-lg shadow-lg p-6 text-white">
        <div className="flex flex-col md:flex-row md:items-center justify-between">
          <div>
            <h3 className="text-lg font-bold">Revenue estimate pipeline</h3>
            <p className="text-indigo-100 text-sm mt-1">Based on {revenuePipeline.count} qualified/active opportunities</p>
          </div>
          <div className="mt-4 md:mt-0 text-center md:text-right">
            <div className="text-3xl font-bold">
              ${revenuePipeline.min.toLocaleString()} - ${revenuePipeline.max.toLocaleString()}
            </div>
            <p className="text-indigo-100 text-xs mt-1">Estimating $700 - $1200 per engagement</p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        {/* Recent Leads Table */}
        <div className="bg-white shadow rounded-lg">
          <div className="px-5 py-4 border-b border-gray-200 flex justify-between items-center">
            <h3 className="text-lg font-medium leading-6 text-gray-900">Recent Leads</h3>
            <button className="text-sm font-medium text-indigo-600 hover:text-indigo-500">View all</button>
          </div>
          <div className="px-5 py-3">
            <ul role="list" className="divide-y divide-gray-200">
              {recentLeads.map((lead) => (
                <li key={lead.id} className="py-4 flex items-center justify-between">
                  <div className="flex flex-col">
                    <span className="text-sm font-medium text-gray-900">{lead.name}</span>
                    <span className="text-sm text-gray-500">{lead.business}</span>
                  </div>
                  <div className="flex items-center space-x-4">
                    <div className="flex flex-col items-end">
                      <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                        lead.status === 'Qualified' ? 'bg-green-100 text-green-800' :
                        lead.status === 'Booked' ? 'bg-blue-100 text-blue-800' :
                        'bg-gray-100 text-gray-800'
                      }`}>
                        {lead.status}
                      </span>
                      <span className="text-xs text-gray-400 mt-1">{lead.date}</span>
                    </div>
                    <div className="text-sm font-bold text-indigo-600 bg-indigo-50 px-2 py-1 rounded">
                      {lead.score}/10
                    </div>
                  </div>
                </li>
              ))}
            </ul>
          </div>
        </div>

        {/* Lead Sources breakdown placeholder */}
        <div className="bg-white shadow rounded-lg p-5">
          <h3 className="text-lg font-medium leading-6 text-gray-900 mb-4">Lead Sources</h3>
          <div className="flex items-center justify-center h-64 bg-gray-50 rounded-lg border-2 border-dashed border-gray-200">
            <p className="text-gray-400 text-sm">Lead Source Chart Placeholder</p>
          </div>
          <div className="mt-4 grid grid-cols-2 gap-4">
            <div className="p-3 bg-indigo-50 rounded-lg">
              <div className="text-sm text-indigo-700 font-medium">Inbound</div>
              <div className="text-2xl font-bold text-indigo-900">74%</div>
            </div>
            <div className="p-3 bg-blue-50 rounded-lg">
              <div className="text-sm text-blue-700 font-medium">Outbound</div>
              <div className="text-2xl font-bold text-blue-900">26%</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DashboardPage;
