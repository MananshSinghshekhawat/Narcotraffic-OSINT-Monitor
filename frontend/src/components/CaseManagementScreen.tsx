import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useCases, useCase, useCreateCaseFromAlert, useAlerts } from '../hooks/useApi';

interface Case {
  id: string;
  mainAccount: string;
  riskLevel: 'High' | 'Medium' | 'Low';
  owner: string;
  status: 'Open' | 'In Progress' | 'Closed' | 'Archived';
  createdDate: string;
}

interface EvidenceItem {
  id: string;
  description: string;
  type: string;
  date: string;
}

interface Note {
  id: string;
  author: string;
  content: string;
  date: string;
}

interface CaseDetail {
  id: string;
  title: string;
  summary: string;
  linkedAccounts: string[];
  evidence: EvidenceItem[];
  notes: Note[];
}

const CaseManagementScreen: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'list' | 'detail'>('list');
  const [selectedCase, setSelectedCase] = useState<any>(null);
  const [selectedCaseId, setSelectedCaseId] = useState<number | null>(null);
  const navigate = useNavigate();
  
  const {
    data: casesData,
    isLoading,
    isError,
    refetch
  } = useCases();
  
  const {
    data: selectedCaseData,
    isLoading: selectedCaseLoading,
    isError: selectedCaseError
  } = useCase(selectedCaseId || 0);
  
  // Ensure cases is always an array - handle both paginated and non-paginated responses
  const cases = Array.isArray(casesData) ? casesData : (casesData?.results || []);
  
  // Debug logging
  console.log('Cases data:', casesData);
  console.log('Cases array:', cases);
  console.log('Number of cases:', cases.length);
  
  const handleCaseClick = (caseId: string | number) => {
    const caseIdNum = typeof caseId === 'string' ? Number(caseId.replace('C', '')) : caseId;
    setSelectedCaseId(caseIdNum);
    setActiveTab('detail');
  };
  
  const handleBackToList = () => {
    setActiveTab('list');
    setSelectedCase(null);
    setSelectedCaseId(null);
  };
  
  const handleExport = async (format: 'PDF' | 'DOC') => {
    if (selectedCase) {
      try {
        // For now, using a placeholder since the export functionality might need special handling
        alert(`Exporting case as ${format}...`);
        // In a real implementation, this would call the API and handle the file download
        alert(`Exporting case as ${format}...`);
      } catch (err) {
        console.error(`Error exporting case as ${format}:`, err);
        alert(`Failed to export case as ${format}`);
      }
    }
  };
  
  const createCaseFromAlertMutation = useCreateCaseFromAlert();
  const { data: alertsData } = useAlerts() as { data?: any };
  
  const handleCreateCaseFromAlert = async () => {
    const alerts = (alertsData as any)?.results || alertsData || [];
    
    if (alerts.length > 0) {
      const firstAlert = alerts[0];
      
      // Create a new case from the alert
      const newCaseData = {
        case_id: `CASE-${Date.now()}`,
        title: `Case from Alert ${firstAlert.id || 'N/A'}`,
        summary: `Case created from alert: ${firstAlert.title || 'No title'}`,
        main_account: firstAlert.account?.id || firstAlert.account_id || 1,
        status: 'open' as const,
      };
      
      try {
        await createCaseFromAlertMutation.mutateAsync(newCaseData);
        alert('Case created successfully from alert!');
        refetch(); // Refresh the cases list
      } catch (err) {
        console.error('Error creating case from alert:', err);
        alert('Failed to create case from alert');
      }
    } else {
      alert('No alerts available to create a case from');
    }
  };



  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-gray-900">Narcotraffic OSINT Monitor</h1>
          <div className="flex items-center space-x-4">
            <span className="text-sm font-medium text-gray-700">Case Management</span>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
        {activeTab === 'list' ? (
          <div className="bg-white p-6 rounded-lg shadow-md">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-xl font-bold text-gray-800">Cases</h2>
              <button className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-md text-sm font-medium">
                Create New Case
              </button>
            </div>

            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Case ID
                    </th>
                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Main Account
                    </th>
                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Risk Level
                    </th>
                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Owner Analyst
                    </th>
                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Status
                    </th>
                    <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Created Date
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {cases.map((caseItem: any) => (
                    <tr 
                      key={caseItem.id} 
                      className="hover:bg-gray-50 cursor-pointer"
                      onClick={() => handleCaseClick(caseItem.id)}
                    >
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                        {caseItem.id}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {caseItem.main_account ? (
                          <Link 
                            to={`/account/${caseItem.main_account.id}`}
                            className="text-indigo-600 hover:text-indigo-900 font-medium"
                          >
                            {caseItem.main_account.username || caseItem.main_account}
                          </Link>
                        ) : 'N/A'}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                          caseItem.riskLevel === 'High' ? 'bg-red-100 text-red-800' : 
                          caseItem.riskLevel === 'Medium' ? 'bg-yellow-100 text-yellow-800' : 
                          'bg-green-100 text-green-800'
                        }`}>
                          {caseItem.riskLevel}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {caseItem.owner ? (
                          <Link 
                            to={`/account/${caseItem.owner.id}`}
                            className="text-indigo-600 hover:text-indigo-900 font-medium"
                          >
                            {caseItem.owner.username || caseItem.owner}
                          </Link>
                        ) : 'N/A'}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        <span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${
                          caseItem.status === 'Open' ? 'bg-blue-100 text-blue-800' : 
                          caseItem.status === 'In Progress' ? 'bg-purple-100 text-purple-800' : 
                          caseItem.status === 'Closed' ? 'bg-gray-100 text-gray-800' : 
                          'bg-indigo-100 text-indigo-800'
                        }`}>
                          {caseItem.status}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {caseItem.createdDate}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        ) : activeTab === 'detail' && selectedCaseData ? (
          <div className="bg-white p-6 rounded-lg shadow-md">
            <div className="flex justify-between items-center mb-6">
              <div>
                <h2 className="text-xl font-bold text-gray-800">{selectedCaseData.title || selectedCaseData.summary || 'Case Details'}</h2>
                <p className="text-gray-600">Case ID: {selectedCaseData.case_id || selectedCaseData.id}</p>
              </div>
              <div className="flex space-x-3">
                <button 
                  onClick={handleBackToList}
                  className="bg-gray-600 hover:bg-gray-700 text-white px-4 py-2 rounded-md text-sm font-medium"
                >
                  Back to Cases
                </button>
                <button 
                  onClick={() => handleExport('PDF')}
                  className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-md text-sm font-medium"
                >
                  Export PDF
                </button>
                <button 
                  onClick={() => handleExport('DOC')}
                  className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md text-sm font-medium"
                >
                  Export DOC
                </button>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
              <div className="md:col-span-2">
                <h3 className="text-lg font-semibold text-gray-800 mb-3">Summary</h3>
                <p className="text-gray-700 bg-gray-50 p-4 rounded">
                  {selectedCaseData.summary || 'No summary available'}
                </p>
              </div>
              <div>
                <h3 className="text-lg font-semibold text-gray-800 mb-3">Case Details</h3>
                <div className="bg-gray-50 p-4 rounded">
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <p className="text-sm text-gray-500">Main Account</p>
                      {selectedCaseData.main_account ? (
                        <Link 
                          to={`/account/${selectedCaseData.main_account.id}`}
                          className="font-medium text-indigo-600 hover:text-indigo-900"
                        >
                          {selectedCaseData.main_account.username || selectedCaseData.mainAccount || 'N/A'}
                        </Link>
                      ) : (
                        <p className="font-medium">N/A</p>
                      )}
                    </div>
                    <div>
                      <p className="text-sm text-gray-500">Risk Level</p>
                      <p className="font-medium">{selectedCaseData.risk_level || selectedCaseData.riskLevel || 'N/A'}</p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-500">Owner Analyst</p>
                      {selectedCaseData.owner ? (
                        <Link 
                          to={`/account/${selectedCaseData.owner.id}`}
                          className="font-medium text-indigo-600 hover:text-indigo-900"
                        >
                          {selectedCaseData.owner.username || selectedCaseData.owner || selectedCaseData.assigned_to || 'N/A'}
                        </Link>
                      ) : (
                        <p className="font-medium">N/A</p>
                      )}
                    </div>
                    <div>
                      <p className="text-sm text-gray-500">Status</p>
                      <p className="font-medium">{selectedCaseData.status || 'N/A'}</p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-500">Created Date</p>
                      <p className="font-medium">{selectedCaseData.created_at ? new Date(selectedCaseData.created_at).toLocaleDateString() : 'N/A'}</p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-500">Updated Date</p>
                      <p className="font-medium">{selectedCaseData.updated_at ? new Date(selectedCaseData.updated_at).toLocaleDateString() : 'N/A'}</p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-500">Case ID</p>
                      <p className="font-medium">{selectedCaseData.case_id || selectedCaseData.id || 'N/A'}</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h3 className="text-lg font-semibold text-gray-800 mb-3">Linked Accounts</h3>
                <div className="bg-gray-50 p-4 rounded">
                  <ul className="space-y-2">
                    {(selectedCaseData.linked_accounts || []).map((account: any, index: number) => (
                      <li key={index} className="flex justify-between items-center">
                        <span>{account?.username || account?.handle || account || 'N/A'}</span>
                        <Link to={`/account/${account?.id || index}`} className="text-indigo-600 hover:text-indigo-900 text-sm">
                          View Details
                        </Link>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>

              <div>
                <h3 className="text-lg font-semibold text-gray-800 mb-3">Evidence</h3>
                <div className="bg-gray-50 p-4 rounded">
                  <ul className="space-y-3">
                    {(selectedCaseData.evidence || []).map((item: any, index: number) => (
                      <li key={item.id || index} className="border-b pb-2 last:border-0 last:pb-0">
                        <div className="flex justify-between">
                          <span className="font-medium">{item.description || item.content || 'No description'}</span>
                          <span className="text-sm text-gray-500">{item.date || item.created_at || 'N/A'}</span>
                        </div>
                        <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-blue-100 text-blue-800">
                          {item.type || item.flag_type || 'Evidence'}
                        </span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>

            <div className="mt-6">
              <h3 className="text-lg font-semibold text-gray-800 mb-3">Notes</h3>
              <div className="bg-gray-50 p-4 rounded">
                <div className="space-y-4">
                  {(selectedCaseData.notes || []).map((note: any, index: number) => (
                    <div key={note.id || index} className="border-l-4 border-indigo-500 pl-4 py-1">
                      <div className="flex justify-between">
                        <span className="font-medium">{note.author?.username || note.author || note.user || 'Unknown'}</span>
                        <span className="text-sm text-gray-500">{note.date || note.created_at || 'N/A'}</span>
                      </div>
                      <p className="text-gray-700">{note.content || note.note || 'No content'}</p>
                    </div>
                  ))}
                </div>
                <div className="mt-4">
                  <textarea 
                    className="w-full border border-gray-300 rounded-md p-3 text-sm" 
                    rows={3} 
                    placeholder="Add a new note..."
                  ></textarea>
                  <button className="mt-2 bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-md text-sm font-medium">
                    Add Note
                  </button>
                </div>
              </div>
            </div>
          </div>
        ) : null}
      </div>
    </div>
  );
};

export default CaseManagementScreen;