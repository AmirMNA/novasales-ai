import React from 'react';
import { 
  Calendar as CalendarIcon, 
  Clock, 
  Video, 
  ExternalLink,
  ChevronLeft,
  ChevronRight,
  Plus
} from 'lucide-react';

const MeetingsPage: React.FC = () => {
  const meetings = [
    { id: '1', title: 'Discovery Call: John Doe', date: 'Today', time: '2:00 PM', duration: '30 min', type: 'Video Call', status: 'Upcoming' },
    { id: '2', title: 'Sales Demo: Acme Corp', date: 'Tomorrow', time: '10:00 AM', duration: '45 min', type: 'Video Call', status: 'Upcoming' },
    { id: '3', title: 'Onboarding: Mike Johnson', date: 'Jun 10, 2023', time: '11:30 AM', duration: '60 min', type: 'Phone Call', status: 'Scheduled' },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between space-y-4 sm:space-y-0">
        <h2 className="text-2xl font-bold text-gray-900">Meetings & Calendar</h2>
        <button className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md shadow-sm text-white bg-indigo-600 hover:bg-indigo-700">
          <Plus className="mr-2 h-4 w-4" />
          Schedule Meeting
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Calendar Column */}
        <div className="lg:col-span-2 space-y-6">
          <div className="bg-white shadow rounded-lg overflow-hidden">
            <div className="px-6 py-4 border-b border-gray-200 flex items-center justify-between">
              <h3 className="text-lg font-medium text-gray-900">June 2023</h3>
              <div className="flex space-x-2">
                <button className="p-1 rounded-md hover:bg-gray-100 border border-gray-300">
                  <ChevronLeft size={20} />
                </button>
                <button className="p-1 rounded-md hover:bg-gray-100 border border-gray-300">
                  <ChevronRight size={20} />
                </button>
              </div>
            </div>
            <div className="p-4">
              <div className="grid grid-cols-7 gap-1 text-center text-xs font-bold text-gray-500 uppercase tracking-wide mb-2">
                <div>Sun</div><div>Mon</div><div>Tue</div><div>Wed</div><div>Thu</div><div>Fri</div><div>Sat</div>
              </div>
              <div className="grid grid-cols-7 gap-1">
                {/* Dummy days */}
                {Array.from({ length: 35 }).map((_, i) => {
                  const day = i - 3; // Offset to start at June 1st (Thursday)
                  const isCurrentMonth = day >= 1 && day <= 30;
                  const isToday = day === 5; // Assuming June 5th
                  return (
                    <div 
                      key={i} 
                      className={`h-24 p-2 border border-gray-100 rounded-md transition-colors ${
                        !isCurrentMonth ? 'bg-gray-50 text-gray-300' : 'bg-white text-gray-900 hover:bg-indigo-50'
                      } ${isToday ? 'ring-2 ring-indigo-500 bg-indigo-50' : ''}`}
                    >
                      <span className="text-sm font-medium">{isCurrentMonth ? day : ''}</span>
                      {day === 5 && (
                        <div className="mt-1 p-1 bg-indigo-600 text-white text-[10px] rounded truncate font-bold">
                          2:00 PM Discovery...
                        </div>
                      )}
                      {day === 6 && (
                        <div className="mt-1 p-1 bg-blue-500 text-white text-[10px] rounded truncate font-bold">
                          10:00 AM Sales De...
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        </div>

        {/* Sidebar: Upcoming Meetings */}
        <div className="space-y-6">
          <div className="bg-white shadow rounded-lg p-6">
            <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center">
              <CalendarIcon className="h-5 w-5 text-indigo-500 mr-2" />
              Upcoming Meetings
            </h3>
            <div className="space-y-4">
              {meetings.map((meeting) => (
                <div key={meeting.id} className="p-4 bg-gray-50 rounded-xl border border-gray-100 hover:border-indigo-200 transition-colors cursor-pointer group">
                  <div className="flex justify-between items-start">
                    <div>
                      <h4 className="text-sm font-bold text-gray-900 group-hover:text-indigo-600 transition-colors">
                        {meeting.title}
                      </h4>
                      <div className="flex items-center text-xs text-gray-500 mt-2">
                        <Clock size={14} className="mr-1" />
                        {meeting.date} at {meeting.time} ({meeting.duration})
                      </div>
                      <div className="flex items-center text-xs text-gray-500 mt-1">
                        <Video size={14} className="mr-1" />
                        {meeting.type}
                      </div>
                    </div>
                    <span className="bg-green-100 text-green-700 text-[10px] px-1.5 py-0.5 rounded font-bold uppercase tracking-wider">
                      {meeting.status}
                    </span>
                  </div>
                  <div className="mt-4 flex space-x-2">
                    <button className="flex-1 py-1.5 bg-indigo-600 text-white text-xs font-bold rounded hover:bg-indigo-700 transition-colors flex items-center justify-center">
                      Join Meeting
                    </button>
                    <button className="p-1.5 bg-white border border-gray-200 text-gray-500 rounded hover:bg-gray-50 transition-colors">
                      <ExternalLink size={14} />
                    </button>
                  </div>
                </div>
              ))}
              <button className="w-full py-2 text-sm font-medium text-gray-500 hover:text-indigo-600 transition-colors">
                View all scheduled meetings
              </button>
            </div>
          </div>

          <div className="bg-white shadow rounded-lg p-6">
            <h3 className="text-lg font-bold text-gray-900 mb-4">Book New Time Slot</h3>
            <form className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Select Lead</label>
                <select className="w-full border-gray-300 rounded-md shadow-sm focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm">
                  <option>John Doe (Acme Corp)</option>
                  <option>Jane Smith (Global Tech)</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Date & Time</label>
                <input 
                  type="datetime-local" 
                  className="w-full border-gray-300 rounded-md shadow-sm focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
                />
              </div>
              <button type="button" className="w-full py-2 bg-indigo-600 text-white rounded-md font-bold hover:bg-indigo-700 transition-colors">
                Confirm Booking
              </button>
            </form>
          </div>

          <div className="bg-white shadow rounded-lg p-6">
            <h3 className="text-lg font-bold text-gray-900 mb-4">Availability Sync</h3>
            <div className="flex items-center justify-between p-3 bg-indigo-50 rounded-lg">
              <div className="flex items-center">
                <div className="h-8 w-8 bg-white rounded-full flex items-center justify-center mr-3">
                  <img src="https://www.gstatic.com/images/branding/product/1x/calendar_2020q4_48dp.png" alt="Google Calendar" className="h-5 w-5" />
                </div>
                <div>
                  <p className="text-sm font-bold text-indigo-900">Google Calendar</p>
                  <p className="text-[10px] text-indigo-700">Last synced 5 mins ago</p>
                </div>
              </div>
              <div className="h-2 w-2 rounded-full bg-green-500"></div>
            </div>
            <button className="w-full mt-4 py-2 border border-gray-200 rounded text-sm font-medium text-gray-600 hover:bg-gray-50 transition-colors">
              Manage Calendar Sync
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MeetingsPage;
