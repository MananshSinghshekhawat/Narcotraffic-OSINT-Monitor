import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  authAPI,
  accountAPI,
  postAPI,
  alertAPI,
  caseAPI,
  osintArtifactAPI,
  networkConnectionAPI,
  networkGraphAPI,
  dashboardAPI,
  searchAPI,
  reportAPI,
} from '../services/api';

// Authentication hooks
export const useLogin = () => {
  return useMutation({
    mutationFn: async ({ email, password }: { email: string; password: string }) => {
      const response = await authAPI.login(email, password);
      return response.data;
    },
  });
};

export const useSignup = () => {
  return useMutation({
    mutationFn: async (userData: {
      username: string;
      email: string;
      password: string;
      confirm_password: string;
      first_name?: string;
      last_name?: string;
      role: string;
    }) => {
      const response = await authAPI.signup(userData);
      return response.data;
    },
  });
};

export const useGetCurrentUser = () => {
  return useQuery({
    queryKey: ['currentUser'],
    queryFn: async () => {
      const response = await authAPI.getCurrentUser();
      return response.data;
    },
  });
};

// Account hooks
export const useAccounts = (params?: {
  platform?: string;
  risk_min?: number;
  risk_max?: number;
  search?: string;
}) => {
  return useQuery({
    queryKey: ['accounts', params],
    queryFn: () => accountAPI.getAccounts(params).then((res: any) => res.data),
  });
};

export const useAccount = (id: number) => {
  return useQuery({
    queryKey: ['account', id],
    queryFn: () => accountAPI.getAccountById(id).then((res: any) => res.data),
  });
};

export const useCreateAccount = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (accountData: {
      username: string;
      platform: string;
      bio?: string;
      risk_score: number;
    }) => {
      const response = await accountAPI.createAccount(accountData);
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['accounts'] });
    },
  });
};

export const useUpdateAccountRisk = (id: number) => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (risk_score: number) => {
      const response = await accountAPI.updateAccountRisk(id, risk_score);
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['account', id] });
      queryClient.invalidateQueries({ queryKey: ['accounts'] });
    },
  });
};

// Post hooks
export const usePosts = (params?: {
  account?: number;
  date_from?: string;
  date_to?: string;
}) => {
  return useQuery({
    queryKey: ['posts', params],
    queryFn: () => postAPI.getPosts(params).then((res: any) => res.data),
  });
};

export const usePost = (id: number) => {
  return useQuery({
    queryKey: ['post', id],
    queryFn: () => postAPI.getPostById(id).then((res: any) => res.data),
  });
};

export const useCreatePost = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (postData: {
      account: number;
      post_id: string;
      content: string;
      image_url?: string;
      platform: string;
      posted_at: string;
      risk_score: number;
      is_flagged: boolean;
      flag_type?: 'drug-related' | 'trafficking';
    }) => {
      const response = await postAPI.createPost(postData);
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['posts'] });
    },
  });
};

// Alert hooks
export const useAlerts = (params?: {
  status?: string;
  account_id?: number;
  search?: string;
}) => {
  return useQuery({
    queryKey: ['alerts', params],
    queryFn: () => alertAPI.getAlerts(params).then(res => res.data),
  });
};

export const useAlert = (id: number) => {
  return useQuery({
    queryKey: ['alert', id],
    queryFn: () => alertAPI.getAlertById(id).then((res: any) => res.data),
  });
};

export const useCreateAlert = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (alertData: {
      account: number;
      title: string;
      description: string;
      status: 'new' | 'in_review' | 'closed';
    }) => {
      const response = await alertAPI.createAlert(alertData);
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['alerts'] });
    },
  });
};

// Case hooks
export const useCases = (params?: {
  status?: string;
  owner_id?: number;
  account_id?: number;
  search?: string;
}) => {
  return useQuery({
    queryKey: ['cases', params],
    queryFn: () => caseAPI.getCases(params).then((res: any) => res.data),
  });
};

export const useCase = (id: number) => {
  return useQuery({
    queryKey: ['case', id],
    queryFn: () => caseAPI.getCaseById(id).then((res: any) => res.data),
  });
};

export const useCreateCase = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (caseData: {
      case_id: string;
      title: string;
      summary: string;
      main_account: number;
      status: 'open' | 'in_progress' | 'closed' | 'archived';
    }) => {
      const response = await caseAPI.createCase(caseData);
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['cases'] });
    },
  });
};

export const useCreateCaseFromAlert = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (caseData: {
      case_id: string;
      title: string;
      summary: string;
      main_account: number;
      status: 'open' | 'in_progress' | 'closed' | 'archived';
    }) => {
      const response = await caseAPI.createCaseFromAlert(caseData);
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['cases'] });
      queryClient.invalidateQueries({ queryKey: ['alerts'] });
    },
  });
};

// OSINT Artifact hooks
export const useOSINTArtifacts = (params?: {
  account_id?: number;
}) => {
  return useQuery({
    queryKey: ['osintArtifacts', params],
    queryFn: () => osintArtifactAPI.getOSINTArtifacts(params).then((res: any) => res.data),
  });
};

export const useOSINTArtifact = (id: number) => {
  return useQuery({
    queryKey: ['osintArtifact', id],
    queryFn: () => osintArtifactAPI.getOSINTArtifactById(id).then((res: any) => res.data),
  });
};

// Network Connection hooks
export const useNetworkConnections = (params?: {
  type?: string;
  source_account?: number;
  target_account?: number;
}) => {
  return useQuery({
    queryKey: ['networkConnections', params],
    queryFn: () => networkConnectionAPI.getNetworkConnections(params).then((res: any) => res.data),
  });
};

// Network hooks
export const useNetworkGraph = (params?: {
  risk_min?: number;
  risk_max?: number;
  platform?: string;
  days?: number;
}) => {
  return useQuery({
    queryKey: ['networkGraph', params],
    queryFn: () => networkGraphAPI.getNetworkGraph(params).then((res: any) => res.data),
  });
};

// Dashboard hooks
export const useDashboardStats = () => {
  return useQuery({
    queryKey: ['dashboardStats'],
    queryFn: () => dashboardAPI.getDashboardStats().then((res: any) => res.data),
  });
};

// Search hooks
export const useSearchAccounts = (query: string, params?: {
  platform?: string;
  risk_min?: number;
  risk_max?: number;
}) => {
  return useQuery({
    queryKey: ['searchAccounts', query, params],
    queryFn: () => searchAPI.searchAccounts(query, params).then((res: any) => res.data),
  });
};

export const useSearchCases = (query: string, params?: {
  status?: string;
  owner_id?: number;
  account_id?: number;
}) => {
  return useQuery({
    queryKey: ['searchCases', query, params],
    queryFn: () => searchAPI.searchCases(query, params).then((res: any) => res.data),
  });
};

export const useSearchAlerts = (query: string, params?: {
  status?: string;
  account_id?: number;
}) => {
  return useQuery({
    queryKey: ['searchAlerts', query, params],
    queryFn: () => searchAPI.searchAlerts(query, params).then((res: any) => res.data),
  });
};