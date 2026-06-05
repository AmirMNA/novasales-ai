export interface User {
  id: string;
  email: string;
  name: string;
  role: 'admin' | 'sales_rep';
}

export type LeadStatus = 'New' | 'Qualified' | 'Booked' | 'Closed' | 'Lost';

export interface Lead {
  id: string;
  name: string;
  email: string;
  phone: string;
  business_name: string;
  status: LeadStatus;
  score: number;
  source: 'inbound' | 'outbound';
  created_at: string;
  updated_at: string;
  qualification_summary?: string;
  recommended_next_action?: string;
  recommended_next_action_reason?: string;
}

export interface Message {
  id: string;
  lead_id: string;
  sender: 'lead' | 'ai' | 'agent';
  content: string;
  timestamp: string;
}

export interface Meeting {
  id: string;
  lead_id: string;
  title: string;
  start_time: string;
  end_time: string;
  status: 'scheduled' | 'completed' | 'cancelled';
}

export interface OutboundDraft {
  id: string;
  lead_id: string;
  content: string;
  status: 'pending' | 'approved' | 'rejected';
  created_at: string;
}

export interface DashboardStats {
  total_leads: number;
  qualified_leads: number;
  booked_calls: number;
  conversion_rate: number;
  revenue_pipeline: number;
  source_breakdown: {
    inbound: number;
    outbound: number;
  };
}
