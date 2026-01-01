import axios from 'axios';

// Base URL for the backend API
const API_BASE_URL = 'http://127.0.0.1:8000/api';

// Create an axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add token to headers
api.interceptors.request.use(
  (config: any) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error: any) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response: any) => response,
  async (error: any) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      const refreshToken = localStorage.getItem('refresh_token');

      if (refreshToken) {
        try {
          const response = await axios.post(`${API_BASE_URL}/token/refresh/`, {
            refresh: refreshToken,
          });

          const { access } = response.data as { access: string };
          localStorage.setItem('access_token', access);

          // Retry the original request with new token
          originalRequest.headers.Authorization = `Bearer ${access}`;
          return axios(originalRequest);
        } catch (refreshError) {
          // If refresh fails, clear tokens and redirect to login
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          window.location.href = '/login';
        }
      } else {
        // No refresh token, redirect to login
        window.location.href = '/login';
      }
    }

    return Promise.reject(error);
  }
);

// Authentication API functions
export const authAPI = {
  login: (email: string, password: string) => 
    api.post('/auth/login/', { email, password }),
  
  signup: (userData: {
    username: string;
    email: string;
    password: string;
    confirm_password: string;
    first_name?: string;
    last_name?: string;
    role: string;
  }) => api.post('/auth/signup/', userData),
  
  refreshToken: (refresh: string) => 
    axios.post(`${API_BASE_URL}/token/refresh/`, { refresh }),
  
  getCurrentUser: () => 
    api.get('/auth/user/'),
  
  adminOnly: () => 
    api.get('/auth/admin-only/'),
  
  analystOnly: () => 
    api.get('/auth/analyst-only/'),
};

// Account API functions
export const accountAPI = {
  getAccounts: (params?: {
    platform?: string;
    risk_min?: number;
    risk_max?: number;
    search?: string;
  }) => api.get('/osint/accounts/', { params }),
  
  getAccountById: (id: number) => 
    api.get(`/osint/accounts/${id}/`),
  
  createAccount: (accountData: {
    username: string;
    platform: string;
    bio?: string;
    risk_score: number;
  }) => api.post('/osint/accounts/', accountData),
  
  updateAccountRisk: (id: number, risk_score: number) => 
    api.put(`/osint/accounts/${id}/update-risk/`, { risk_score }),
  
  updateAccount: (id: number, accountData: {
    username: string;
    platform: string;
    bio?: string;
    risk_score: number;
    is_suspicious?: boolean;
  }) => api.put(`/osint/accounts/${id}/`, accountData),
};

// Post API functions
export const postAPI = {
  getPosts: (params?: {
    account?: number;
    date_from?: string;
    date_to?: string;
  }) => api.get('/osint/posts/', { params }),
  
  getPostById: (id: number) => 
    api.get(`/osint/posts/${id}/`),
  
  createPost: (postData: {
    account: number;
    post_id: string;
    content: string;
    image_url?: string;
    platform: string;
    posted_at: string;
    risk_score: number;
    is_flagged: boolean;
    flag_type?: 'drug-related' | 'trafficking';
  }) => api.post('/osint/posts/', postData),
  
  updatePost: (id: number, postData: {
    content?: string;
    image_url?: string;
    risk_score?: number;
    is_flagged?: boolean;
    flag_type?: 'drug-related' | 'trafficking';
  }) => api.put(`/osint/posts/${id}/`, postData),
  
  deletePost: (id: number) => 
    api.delete(`/osint/posts/${id}/`),
};

// Alert API functions
export const alertAPI = {
  getAlerts: (params?: {
    status?: string;
    account_id?: number;
    search?: string;
  }) => api.get('/osint/alerts/', { params }),
  
  getAlertById: (id: number) => 
    api.get(`/osint/alerts/${id}/`),
  
  createAlert: (alertData: {
    account: number;
    title: string;
    description: string;
    status: 'new' | 'in_review' | 'closed';
  }) => api.post('/osint/alerts/create/', alertData),
  
  updateAlert: (id: number, alertData: {
    status?: 'new' | 'in_review' | 'closed';
    title?: string;
    description?: string;
  }) => api.put(`/osint/alerts/${id}/`, alertData),
  
  updateAlertStatus: (id: number, status: 'new' | 'in_review' | 'closed') => 
    api.put(`/osint/alerts/${id}/update/`, { status }),
  
  deleteAlert: (id: number) => 
    api.delete(`/osint/alerts/${id}/`),
};

// Case API functions
export const caseAPI = {
  getCases: (params?: {
    status?: string;
    owner_id?: number;
    account_id?: number;
    search?: string;
  }) => api.get('/osint/cases/', { params }),
  
  getCaseById: (id: number) => 
    api.get(`/osint/cases/${id}/`),
  
  createCase: (caseData: {
    case_id: string;
    title: string;
    summary: string;
    main_account: number;
    status: 'open' | 'in_progress' | 'closed' | 'archived';
  }) => api.post('/osint/cases/create/', caseData),
  
  createCaseFromAlert: (caseData: {
    case_id: string;
    title: string;
    summary: string;
    main_account: number;
    status: 'open' | 'in_progress' | 'closed' | 'archived';
  }) => api.post('/osint/cases/create-from-alert/', caseData),
  
  updateCase: (id: number, caseData: {
    title?: string;
    summary?: string;
    status?: 'open' | 'in_progress' | 'closed' | 'archived';
  }) => api.put(`/osint/cases/${id}/update/`, caseData),
  
  deleteCase: (id: number) => 
    api.delete(`/osint/cases/${id}/`),
};

// OSINT Artifact API functions
export const osintArtifactAPI = {
  getOSINTArtifacts: (params?: {
    account_id?: number;
  }) => api.get('/osint/osint-artifacts/', { params }),
  
  getOSINTArtifactById: (id: number) => 
    api.get(`/osint/osint-artifacts/${id}/`),
  
  createOSINTArtifact: (artifactData: {
    account: number;
    extracted_emails?: string;
    extracted_phone_numbers?: string;
    extracted_payment_handles?: string;
  }) => api.post('/osint/osint-artifacts/', artifactData),
  
  updateOSINTArtifact: (id: number, artifactData: {
    extracted_emails?: string;
    extracted_phone_numbers?: string;
    extracted_payment_handles?: string;
  }) => api.put(`/osint/osint-artifacts/${id}/`, artifactData),
  
  deleteOSINTArtifact: (id: number) => 
    api.delete(`/osint/osint-artifacts/${id}/`),
};

// Network Connection API functions
export const networkConnectionAPI = {
  getNetworkConnections: (params?: {
    type?: string;
    source_account?: number;
    target_account?: number;
  }) => api.get('/osint/network-connections/', { params }),
  
  getNetworkConnectionById: (id: number) => 
    api.get(`/osint/network-connections/${id}/`),
  
  createNetworkConnection: (connectionData: {
    source_account: number;
    target_account: number;
    connection_type: 'follow' | 'mention' | 'comment' | 'share' | 'message' | 'hashtag' | 'other';
    strength: number;
  }) => api.post('/osint/network-connections/', connectionData),
  
  updateNetworkConnection: (id: number, connectionData: {
    connection_type?: 'follow' | 'mention' | 'comment' | 'share' | 'message' | 'hashtag' | 'other';
    strength?: number;
  }) => api.put(`/osint/network-connections/${id}/`, connectionData),
  
  deleteNetworkConnection: (id: number) => 
    api.delete(`/osint/network-connections/${id}/`),
};

// Network Graph API functions
export const networkGraphAPI = {
  getNetworkGraph: (params?: {
    risk_min?: number;
    risk_max?: number;
    platform?: string;
    days?: number;
  }) => api.get('/osint/network-graph/', { params }),
};

// Dashboard API functions
export const dashboardAPI = {
  getDashboardStats: () => 
    api.get('/osint/dashboard-stats/'),
};

// Search API functions
export const searchAPI = {
  searchAccounts: (query: string, params?: {
    platform?: string;
    risk_min?: number;
    risk_max?: number;
  }) => api.get('/osint/search/accounts/', { 
    params: { ...params, search: query } 
  }),
  
  searchCases: (query: string, params?: {
    status?: string;
    owner_id?: number;
    account_id?: number;
  }) => api.get('/osint/search/cases/', { 
    params: { ...params, search: query } 
  }),
  
  searchAlerts: (query: string, params?: {
    status?: string;
    account_id?: number;
  }) => api.get('/osint/search/alerts/', { 
    params: { ...params, search: query } 
  }),
};

// Report API functions
export const reportAPI = {
  exportCase: (id: number, format: 'pdf' | 'doc' = 'pdf') => 
    api.get(`/osint/cases/${id}/export/`, { 
      params: { format },
      responseType: 'blob' // For file download
    }),
  
  generateReport: (params?: {
    report_type?: string;
    date_from?: string;
    date_to?: string;
  }) => api.get('/osint/reports/generate/', { params }),
};

export default api;