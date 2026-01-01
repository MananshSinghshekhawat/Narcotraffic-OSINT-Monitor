import React, { useState, useEffect, useRef } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Network } from 'vis-network/standalone';
import 'vis-network/styles/vis-network.css';
import { dashboardAPI, alertAPI, accountAPI, networkGraphAPI } from '../services/api';
import { useDashboardStats, useAlerts, useNetworkGraph } from '../hooks/useApi';

// Define types for our data
interface Node {
  id: string;
  label: string;
  group: string;
}

interface Edge {
  from: string;
  to: string;
  label?: string;
}

interface NetworkData {
  nodes: Node[];
  edges: Edge[];
}

interface Account {
  id: number;
  username: string;
  platform: string;
  risk_score: number;
}

interface Alert {
  id: string;
  account: Account;
  accountHandle?: string;
  platform?: string;
  riskScore?: number;
  lastActivity?: string;
  created_at?: string;
  status: 'new' | 'in_review' | 'closed' | 'New' | 'In review' | 'Closed';
}

const InvestigatorDashboard: React.FC = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [platformFilter, setPlatformFilter] = useState('all');
  const [riskFilter, setRiskFilter] = useState('all');
  const [timeFilter, setTimeFilter] = useState('all');
  
  const networkRef = useRef<HTMLDivElement>(null);
  const networkInstance = useRef<any>(null);

  const {
    data: dashboardStats = {
      total_monitored_posts_today: 0,
      total_monitored_posts_7_days: 0,
      high_risk_accounts: 0,
      new_cases_created: 0,
      recent_alerts: 0,
    },
    isLoading: statsLoading,
    isError: statsError
  } = useDashboardStats();
    
  const {
    data: alertsData,
    isLoading: alertsLoading,
    isError: alertsError
  } = useAlerts();
    
  const {
    data: networkGraphData,
    isLoading: networkLoading,
    isError: networkError
  } = useNetworkGraph();
    
  const alerts: Alert[] = (alertsData as any)?.results || alertsData || [];
  const networkData: NetworkData = networkGraphData || { nodes: [], edges: [] };
    
  useEffect(() => {
    // Initialize network when component mounts
    if (networkRef.current && networkInstance.current === null) {
      const data = {
        nodes: [],
        edges: [],
      };
      
      const options = {
        nodes: {
          shape: 'dot',
          size: 20,
          color: {
            border: '#2e7d32',
            background: '#81c784',
          },
          font: {
            size: 14,
            color: '#000',
          },
        },
        edges: {
          width: 2,
          color: '#9e9e9e',
          arrows: {
            to: { enabled: true, scaleFactor: 0.8 },
          },
          font: {
            size: 12,
            color: '#555',
          },
          smooth: {
            enabled: true,
            type: 'curvedCW',
            roundness: 0.2
          },
        },
        groups: {
          sources: { color: { border: '#1976d2', background: '#64b5f6' } },
          transit: { color: { border: '#f57c00', background: '#ffb74d' } },
          destinations: { color: { border: '#d32f2f', background: '#ef5350' } },
        },
        physics: {
          stabilization: false,
        },
        height: '500px',
      };
      
      networkInstance.current = new Network(networkRef.current, data, options);
    }
    
    return () => {
      if (networkInstance.current) {
        networkInstance.current.destroy();
        networkInstance.current = null;
      }
    };
  }, []); // Only run on mount
  
  // Update network data when it changes
  useEffect(() => {
    if (networkInstance.current && networkData?.nodes && networkData?.edges) {
      // Ensure node IDs are strings for vis-network
      const nodesWithFormattedIds = (networkData.nodes || []).map(node => ({
        ...node,
        id: String(node.id),
      }));
      
      // Ensure edge from/to are strings for vis-network
      const edgesWithFormattedIds = (networkData.edges || []).map(edge => ({
        ...edge,
        from: String(edge.from),
        to: String(edge.to),
      }));
      
      networkInstance.current.setData({
        nodes: nodesWithFormattedIds,
        edges: edgesWithFormattedIds,
      });
    }
  }, [networkData?.nodes, networkData?.edges]);



  // Menu items
  const menuItems = [
    { id: 'dashboard', label: 'Dashboard', path: '/dashboard' },
    { id: 'alerts', label: 'Alerts', path: '#' },
    { id: 'accounts', label: 'Accounts', path: '#' },
    { id: 'network', label: 'Network Graph', path: '/network' },
    { id: 'cases', label: 'Cases', path: '/cases' },
    { id: 'settings', label: 'Settings', path: '#' },
  ];

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Top bar */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-gray-900">Narcotraffic OSINT Monitor</h1>
          
          <div className="flex-1 max-w-2xl mx-6">
            <div className="relative">
              <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <svg className="h-5 w-5 text-gray-400" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M8 4a4 4 0 100 8 4 4 0 000-8zM2 8a6 6 0 1110.89 3.476l4.817 4.817a1 1 0 01-1.414 1.414l-4.816-4.816A6 6 0 012 8z" clipRule="evenodd" />
                </svg>
              </div>
              <input
                type="text"
                placeholder="Search by username, hashtag, case ID..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="block w-full pl-10 pr-3 py-2 border border-gray-300 rounded-md leading-5 bg-white placeholder-gray-500 focus:outline-none focus:placeholder-gray-400 focus:ring-1 focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
              />
            </div>
          </div>
          
          <div className="flex space-x-4">
            <select 
              value={platformFilter}
              onChange={(e) => setPlatformFilter(e.target.value)}
              className="border border-gray-300 rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-indigo-500 focus:border-indigo-500"
            >
              <option value="all">All Platforms</option>
              <option value="twitter">Twitter</option>
              <option value="instagram">Instagram</option>
              <option value="facebook">Facebook</option>
              <option value="telegram">Telegram</option>
            </select>
            
            <select 
              value={riskFilter}
              onChange={(e) => setRiskFilter(e.target.value)}
              className="border border-gray-300 rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-indigo-500 focus:border-indigo-500"
            >
              <option value="all">All Risk Levels</option>
              <option value="high">High Risk</option>
              <option value="medium">Medium Risk</option>
              <option value="low">Low Risk</option>
            </select>
            
            <select 
              value={timeFilter}
              onChange={(e) => setTimeFilter(e.target.value)}
              className="border border-gray-300 rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-indigo-500 focus:border-indigo-500"
            >
              <option value="all">All Time</option>
              <option value="today">Today</option>
              <option value="week">This Week</option>
              <option value="month">This Month</option>
            </select>
          </div>
        </div>
      </header>

      <div className="flex">
        {/* Left sidebar */}
        <nav className="w-64 bg-white shadow min-h-screen">
          <div className="p-4">
            <ul className="space-y-2">
              {menuItems.map((item) => (
                <li key={item.id}>
                  <Link
                    to={item.path}
                    className={`flex items-center p-2 text-base font-normal text-gray-900 rounded-lg hover:bg-gray-100 ${
                      item.id === 'dashboard' ? 'bg-gray-200' : ''
                    }`}
                  >
                    <span className="ml-3">{item.label}</span>
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </nav>

        {/* Main content */}
        <main className="flex-1 p-6">
          {/* KPIs Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <div className="bg-white p-6 rounded-lg shadow-md">
              <h3 className="text-lg font-semibold text-gray-700">Total monitored posts (today)</h3>
              <p className="text-3xl font-bold text-blue-600">{dashboardStats.total_monitored_posts_today}</p>
            </div>
            <div className="bg-white p-6 rounded-lg shadow-md">
              <h3 className="text-lg font-semibold text-gray-700">Total monitored posts (7 days)</h3>
              <p className="text-3xl font-bold text-green-600">{dashboardStats.total_monitored_posts_7_days}</p>
            </div>
            <div className="bg-white p-6 rounded-lg shadow-md">
              <h3 className="text-lg font-semibold text-gray-700">High-risk accounts</h3>
              <p className="text-3xl font-bold text-yellow-600">{dashboardStats.high_risk_accounts}</p>
            </div>
            <div className="bg-white p-6 rounded-lg shadow-md">
              <h3 className="text-lg font-semibold text-gray-700">New cases created</h3>
              <p className="text-3xl font-bold text-red-600">{dashboardStats.new_cases_created}</p>
            </div>
          </div>

          {/* Network Graph */}
          <div className="bg-white p-6 rounded-lg shadow-md mb-8">
            <h2 className="text-xl font-bold text-gray-800 mb-4">Network Visualization</h2>
            <div 
              ref={networkRef}
              className="h-[500px] w-full"
              style={{ height: '500px' }}
            />
          </div>

          {/* Recent Alerts Table */}
          <div className="bg-white p-6 rounded-lg shadow-md">
            <h2 className="text-xl font-bold text-gray-800 mb-4">Recent Alerts</h2>
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Alert ID
                    </th>
                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Account handle
                    </th>
                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Platform
                    </th>
                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Risk score
                    </th>
                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Last activity time
                    </th>
                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Status
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {alerts.map((alert) => (
                    <tr key={alert.id}>
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                        {alert.id}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        <Link 
                          to={`/account/${alert.account?.id || 'unknown'}`}
                          className="text-indigo-600 hover:text-indigo-900"
                        >
                          {alert.account?.username || alert.accountHandle || 'N/A'}
                        </Link>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {alert.account?.platform || alert.platform || 'N/A'}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                          (alert.account?.risk_score !== undefined && alert.account.risk_score >= 90) || (alert.riskScore !== undefined && alert.riskScore >= 90) ? 'bg-red-100 text-red-800' : 
                          (alert.account?.risk_score !== undefined && alert.account.risk_score >= 70) || (alert.riskScore !== undefined && alert.riskScore >= 70) ? 'bg-yellow-100 text-yellow-800' : 
                          'bg-green-100 text-green-800'
                        }`}>
                          {alert.account?.risk_score !== undefined ? alert.account.risk_score : alert.riskScore || 0}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {alert.created_at || alert.lastActivity || 'N/A'}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                          (alert.status === 'new' || alert.status === 'New') ? 'bg-blue-100 text-blue-800' : 
                          (alert.status === 'in_review' || alert.status === 'In review') ? 'bg-yellow-100 text-yellow-800' : 
                          'bg-gray-100 text-gray-800'
                        }`}>
                          {alert.status.charAt(0).toUpperCase() + alert.status.slice(1)}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
};

export default InvestigatorDashboard;