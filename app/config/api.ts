// API Configuration for connecting to Django backend

export const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const API_ENDPOINTS = {
  // Authentication
  LOGIN: `${API_BASE_URL}/api/accounts/login/`,
  SIGNUP: `${API_BASE_URL}/api/accounts/signup/`,
  LOGOUT: `${API_BASE_URL}/api/accounts/logout/`,
  
  // User Management
  USER_PROFILE: `${API_BASE_URL}/api/accounts/profile/`,
  UPDATE_PROFILE: `${API_BASE_URL}/api/accounts/profile/update/`,
  
  // Investment Data
  INVESTMENTS: `${API_BASE_URL}/api/investments/`,
  OPPORTUNITIES: `${API_BASE_URL}/api/opportunities/`,
  PORTFOLIO: `${API_BASE_URL}/api/portfolio/`,
  
  // Messages
  MESSAGES: `${API_BASE_URL}/api/messages/`,
  SEND_MESSAGE: `${API_BASE_URL}/api/messages/send/`,
  
  // Startup-specific endpoints
  STARTUP_PROFILE: `${API_BASE_URL}/api/accounts/profile/startup/`,
  UPDATE_STARTUP_PROFILE: `${API_BASE_URL}/api/accounts/profile/startup/`,
  
  // Pitch Deck Management
  PITCH_DECKS: `${API_BASE_URL}/api/startup/pitch-decks/`,
  UPLOAD_PITCH_DECK: `${API_BASE_URL}/api/startup/pitch-decks/upload/`,
  DELETE_PITCH_DECK: `${API_BASE_URL}/api/startup/pitch-decks/`,
  DOWNLOAD_PITCH_DECK: `${API_BASE_URL}/api/startup/pitch-decks/download/`,
  
  // Investor Management
  INVESTORS: `${API_BASE_URL}/api/startup/investors/`,
  ADD_INVESTOR: `${API_BASE_URL}/api/startup/investors/`,
  UPDATE_INVESTOR: `${API_BASE_URL}/api/startup/investors/`,
  DELETE_INVESTOR: `${API_BASE_URL}/api/startup/investors/`,
  
  // Funding Rounds
  FUNDING_ROUNDS: `${API_BASE_URL}/api/startup/funding-rounds/`,
  ADD_FUNDING_ROUND: `${API_BASE_URL}/api/startup/funding-rounds/`,
  UPDATE_FUNDING_ROUND: `${API_BASE_URL}/api/startup/funding-rounds/`,
  DELETE_FUNDING_ROUND: `${API_BASE_URL}/api/startup/funding-rounds/`,
  
  // Dashboard Data
  STARTUP_DASHBOARD: `${API_BASE_URL}/api/startup/dashboard/`,
  STARTUP_METRICS: `${API_BASE_URL}/api/startup/metrics/`,
  STARTUP_ACTIVITY: `${API_BASE_URL}/api/startup/activity/`,
  
  // New Enhanced Endpoints
  
  // Registration
  REGISTER_INVESTOR: `${API_BASE_URL}/api/accounts/register/investor/`,
  REGISTER_STARTUP: `${API_BASE_URL}/api/accounts/register/startup/`,
  
  // Profiles
  INVESTOR_PROFILE: `${API_BASE_URL}/api/accounts/profile/investor/`,
  STARTUP_PROFILE: `${API_BASE_URL}/api/accounts/profile/startup/`,
  
  // Search
  SEARCH_INVESTORS: `${API_BASE_URL}/api/accounts/search/investors/`,
  SEARCH_STARTUPS: `${API_BASE_URL}/api/accounts/search/startups/`,
  
  // Connections
  CONNECTIONS: `${API_BASE_URL}/api/accounts/connections/`,
  CONNECTION_ACTION: `${API_BASE_URL}/api/accounts/connections/`,
  CONNECTION_MESSAGES: `${API_BASE_URL}/api/accounts/connections/`,
  
  // Dashboards
  INVESTOR_DASHBOARD: `${API_BASE_URL}/api/accounts/investor-dashboard/`,
  STARTUP_DASHBOARD: `${API_BASE_URL}/api/accounts/startup-dashboard/`,
};

export const API_CONFIG = {
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
};

// Helper function to make API calls
export async function apiCall(endpoint: string, options: RequestInit = {}) {
  const token = typeof window !== 'undefined' ? localStorage.getItem('authToken') : null;
  
  const config: RequestInit = {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token && { 'Authorization': `Bearer ${token}` }),
      ...options.headers,
    },
  };

  try {
    const response = await fetch(endpoint, config);
    
    if (!response.ok) {
      throw new Error(`API call failed: ${response.status} ${response.statusText}`);
    }
    
    return await response.json();
  } catch (error) {
    console.error('API call error:', error);
    throw error;
  }
}

// Helper function for file uploads
export async function uploadFile(endpoint: string, file: File, onProgress?: (progress: number) => void) {
  const token = typeof window !== 'undefined' ? localStorage.getItem('authToken') : null;
  
  const formData = new FormData();
  formData.append('file', file);
  
  try {
    const response = await fetch(endpoint, {
      method: 'POST',
      headers: {
        ...(token && { 'Authorization': `Bearer ${token}` }),
      },
      body: formData,
    });
    
    if (!response.ok) {
      throw new Error(`Upload failed: ${response.status} ${response.statusText}`);
    }
    
    return await response.json();
  } catch (error) {
    console.error('Upload error:', error);
    throw error;
  }
}

// Helper function for file downloads
export async function downloadFile(endpoint: string, filename: string) {
  const token = typeof window !== 'undefined' ? localStorage.getItem('authToken') : null;
  
  try {
    const response = await fetch(endpoint, {
      headers: {
        ...(token && { 'Authorization': `Bearer ${token}` }),
      },
    });
    
    if (!response.ok) {
      throw new Error(`Download failed: ${response.status} ${response.statusText}`);
    }
    
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);
  } catch (error) {
    console.error('Download error:', error);
    throw error;
  }
}

// Helper function to check user role and redirect appropriately
export function getRedirectUrl(userRole: string): string {
  switch (userRole) {
    case 'investor':
      return '/investor/dashboard';
    case 'startup':
      return '/startup/dashboard';
    case 'admin':
      return '/admin/dashboard';
    default:
      return '/';
  }
}

// Helper function to validate user access to portal
export function validatePortalAccess(userRole: string, portalType: 'investor' | 'startup'): boolean {
  if (portalType === 'investor' && userRole === 'investor') {
    return true;
  }
  if (portalType === 'startup' && userRole === 'startup') {
    return true;
  }
  return false;
}
