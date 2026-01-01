import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAlerts, useCreateCaseFromAlert } from '../hooks/useApi';

interface Alert {
  id: number;
  account: {
    id: number;
    username: string;
    platform: string;
    risk_score: number;
  };
  title: string;
  description: string;
  status: 'new' | 'in_review' | 'closed';
  created_at: string;
}

const AlertManagementScreen: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'list' | 'detail'>('list');
  const [selectedAlertId, setSelectedAlertId] = useState<number | null>(null);
  const navigate = useNavigate();

  const {
    data: alertsData,
    isLoading,
    isError,
    refetch
  } = useAlerts();

  const createCaseFromAlertMutation = useCreateCaseFromAlert();

  // Ensure alerts is always an array - handle both paginated and non-paginated responses
  const alerts: Alert[] = Array.isArray(alertsData) ? alertsData : (alertsData && typeof alertsData === 'object' && 'results' in alertsData ? (alertsData as any).results : []);

  // Debug logging
  console.log('Alerts data:', alertsData);
  console.log('Alerts array:', alerts);
  console.log('Number of alerts:', alerts.length);

  const handleCreateCaseFromAlert = async (alertId: number, accountId: number) => {
    // Create a new case from the alert
    const newCaseData = {
      case_id: `CASE-${Date.now()}`,
      title: `Case from Alert ${alertId}`,
      summary: `Case created from alert ID: ${alertId}`,
      main_account: accountId,
      status: 'open' as const,
    };

    try {
      await createCaseFromAlertMutation.mutateAsync(newCaseData);
      alert('Case created successfully from alert!');
      refetch(); // Refresh the alerts list
    } catch (err) {
      console.error('Error creating case from alert:', err);
      alert('Failed to create case from alert');
    }
  };

  const handleAlertClick = (alertId: number) => {
    setSelectedAlertId(alertId);
    setActiveTab('detail');
  };

  const handleBackToList = () => {
    setActiveTab('list');
    setSelectedAlertId(null);
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading alerts...</p>
        </div>
      </div>
    );
  }

  if (isError) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-xl font-semibold text-gray-800">Error loading alerts</h2>
          <button 
            onClick={() => navigate('/dashboard')}
            className="mt-4 bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-md"
          >
            Back to Dashboard
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-gray-900">Narcotraffic OSINT Monitor</h1>
          <div className="flex items-center space-x-4">
            <span className="text-sm font-medium text-gray-700">Alert Management</span>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
        {activeTab === 'list' ? (
          <div className="bg-white p-6 rounded-lg shadow-md">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-xl font-bold text-gray-800">Recent Alerts</h2>
            </div>

            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Alert ID
                    </th>
                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Account
                    </th>
                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Title
                    </th>
                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Description
                    </th>
                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Status
                    </th>
                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Created Date
                    </th>
                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {alerts.map((alert: Alert) => (
                    <tr 
                      key={alert.id} 
                      className="hover:bg-gray-50"
                    >
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                        {alert.id}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        <Link 
                          to={`/account/${alert.account?.id || alert.account?.id || 'N/A'}`} 
                          className="text-indigo-600 hover:text-indigo-900 font-medium"
                        >
                          {alert.account?.username || 'N/A'}
                        </Link>
                        <div className="text-xs text-gray-500 mt-1">
                          {alert.account?.platform || 'N/A'} | Risk: {alert.account?.risk_score || 0}
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        {alert.title}
                      </td>
                      <td className="px-6 py-4 text-sm text-gray-500 max-w-xs truncate">
                        {alert.description}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm">
                        <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                          alert.status === 'new' ? 'bg-red-100 text-red-800' : 
                          alert.status === 'in_review' ? 'bg-yellow-100 text-yellow-800' : 
                          'bg-green-100 text-green-800'
                        }`}>
                          {alert.status}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {alert.created_at ? new Date(alert.created_at).toLocaleDateString() : 'N/A'}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                        <button
                          onClick={() => handleCreateCaseFromAlert(alert.id, alert.account?.id || 0)}
                          className="text-indigo-600 hover:text-indigo-900 mr-3"
                        >
                          Create Case
                        </button>
                        <button
                          onClick={() => handleAlertClick(alert.id)}
                          className="text-blue-600 hover:text-blue-900"
                        >
                          View
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            
            {alerts.length === 0 && (
              <div className="text-center py-8">
                <p className="text-gray-500">No alerts found</p>
              </div>
            )}
          </div>
        ) : activeTab === 'detail' && selectedAlertId ? (
          <div className="bg-white p-6 rounded-lg shadow-md">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-xl font-bold text-gray-800">Alert Details</h2>
              <button 
                onClick={handleBackToList}
                className="bg-gray-600 hover:bg-gray-700 text-white px-4 py-2 rounded-md text-sm font-medium"
              >
                Back to Alerts
              </button>
            </div>

            {(() => {
              const alert = alerts.find((a: any) => a.id === selectedAlertId);
              if (!alert) return <div>Alert not found</div>;

              return (
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  <div className="md:col-span-2">
                    <h3 className="text-lg font-semibold text-gray-800 mb-3">Alert Information</h3>
                    <div className="bg-gray-50 p-4 rounded">
                      <div className="grid grid-cols-2 gap-4 mb-4">
                        <div>
                          <p className="text-sm text-gray-500">Alert ID</p>
                          <p className="font-medium">{alert.id}</p>
                        </div>
                        <div>
                          <p className="text-sm text-gray-500">Status</p>
                          <p className="font-medium">
                            <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                              alert.status === 'new' ? 'bg-red-100 text-red-800' : 
                              alert.status === 'in_review' ? 'bg-yellow-100 text-yellow-800' : 
                              'bg-green-100 text-green-800'
                            }`}>
                              {alert.status}
                            </span>
                          </p>
                        </div>
                      </div>
                      
                      <div className="mb-4">
                        <p className="text-sm text-gray-500">Title</p>
                        <p className="font-medium">{alert.title}</p>
                      </div>
                      
                      <div className="mb-4">
                        <p className="text-sm text-gray-500">Description</p>
                        <p className="text-gray-700">{alert.description}</p>
                      </div>
                      
                      <div>
                        <p className="text-sm text-gray-500">Created Date</p>
                        <p className="font-medium">{alert.created_at ? new Date(alert.created_at).toLocaleDateString() : 'N/A'}</p>
                      </div>
                    </div>
                  </div>
                  
                  <div>
                    <h3 className="text-lg font-semibold text-gray-800 mb-3">Account Details</h3>
                    <div className="bg-gray-50 p-4 rounded">
                      <div className="mb-4">
                        <p className="text-sm text-gray-500">Account</p>
                        <Link 
                          to={`/account/${alert.account?.id || 'N/A'}`} 
                          className="text-indigo-600 hover:text-indigo-900 font-medium text-lg"
                        >
                          {alert.account?.username || 'N/A'}
                        </Link>
                      </div>
                      
                      <div className="grid grid-cols-2 gap-4 mb-4">
                        <div>
                          <p className="text-sm text-gray-500">Platform</p>
                          <p className="font-medium">{alert.account?.platform || 'N/A'}</p>
                        </div>
                        <div>
                          <p className="text-sm text-gray-500">Risk Score</p>
                          <p className="font-medium">{alert.account?.risk_score || 0}</p>
                        </div>
                      </div>
                      
                      <div className="mt-6">
                        <button
                          onClick={() => navigate(`/account/${alert.account?.id || 'N/A'}`)}
                          className="w-full bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-md text-sm font-medium"
                        >
                          View Full Account Profile
                        </button>
                      </div>
                    </div>
                    
                    <div className="mt-6">
                      <button
                        onClick={() => handleCreateCaseFromAlert(alert.id, alert.account?.id || 0)}
                        className="w-full bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-md text-sm font-medium"
                      >
                        Create Case from Alert
                      </button>
                    </div>
                  </div>
                </div>
              );
            })()}
          </div>
        ) : null}
      </div>
    </div>
  );
};

export default AlertManagementScreen;