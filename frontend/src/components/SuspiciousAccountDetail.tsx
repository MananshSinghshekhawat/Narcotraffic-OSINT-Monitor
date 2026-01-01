import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAccount, usePosts, useOSINTArtifacts, useNetworkConnections } from '../hooks/useApi';

interface Post {
  id: string;
  content: string;
  image_url?: string;
  flag_type: string;
  risk_score: number;
  posted_at: string;
  // For backward compatibility with mock data
  text?: string;
  classification?: string;
  confidence?: number;
  date?: string;
  imageUrl?: string;
}

interface LinkedAccount {
  platform: string;
  handle: string;
}

interface NetworkConnection {
  id: string;
  handle: string;
  sharedHashtags: string[];
  sharedFollowers: number;
}

const SuspiciousAccountDetail: React.FC = () => {
  const [activeTab, setActiveTab] = useState('overview');
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  
  // Use React Query hooks to fetch data
  const {
    data: accountData,
    isLoading: accountLoading,
    isError: accountError
  } = useAccount(Number(id || 0));
  
  const {
    data: postsData,
    isLoading: postsLoading,
    isError: postsError
  } = usePosts({ account: Number(id || 0) });
  
  const {
    data: osintData,
    isLoading: osintLoading,
    isError: osintError
  } = useOSINTArtifacts({ account_id: Number(id || 0) });
  
  const {
    data: networkConnectionsData,
    isLoading: networkConnectionsLoading,
    isError: networkConnectionsError
  } = useNetworkConnections({ source_account: Number(id || 0) });
  
  const accountInfo = accountData || null;
  const flaggedPosts: Post[] = (postsData?.results as Post[]) || (postsData as Post[]) || [];
  const osintArtifacts = osintData || null;
  const networkConnections = networkConnectionsData || [];
  
  const isLoading = accountLoading || postsLoading || osintLoading || networkConnectionsLoading;
  const hasError = accountError || postsError || osintError || networkConnectionsError;
  
  // Handle loading state
  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading account details...</p>
        </div>
      </div>
    );
  }
  
  // Handle error state
  if (hasError) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-xl font-semibold text-gray-800">Error loading account</h2>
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
  
  // Handle case where account is not found
  if (!accountInfo) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-xl font-semibold text-gray-800">Account not found</h2>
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
  
  // Fetch linked accounts through network connections
  const linkedAccounts: LinkedAccount[] = [];
  
  // Use network connections data from the API

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8 flex justify-between items-center">
          <div className="flex items-center">
            <h1 className="text-2xl font-bold text-gray-900">{accountInfo.username}</h1>
            <span className="ml-4 px-3 py-1 text-sm font-medium text-gray-700 bg-gray-200 rounded-full">
              {accountInfo.platform}
            </span>
            <span className={`ml-4 px-3 py-1 text-sm font-medium text-white rounded-full ${
              (accountInfo.risk_score || 0) >= 90 ? 'bg-red-600' : 
              (accountInfo.risk_score || 0) >= 70 ? 'bg-yellow-600' : 
              'bg-green-600'
            }`}>
              Risk Score: {accountInfo.risk_score || 0}
            </span>
          </div>
          
          <div className="flex space-x-4">
            <button className="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-md text-sm font-medium">
              Create Case
            </button>
            <button className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-md text-sm font-medium">
              Export Report
            </button>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
        {/* Tabs */}
        <div className="border-b border-gray-200">
          <nav className="-mb-px flex space-x-8">
            <button
              onClick={() => setActiveTab('overview')}
              className={`whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'overview'
                  ? 'border-indigo-500 text-indigo-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              Overview
            </button>
            <button
              onClick={() => setActiveTab('evidence')}
              className={`whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'evidence'
                  ? 'border-indigo-500 text-indigo-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              Evidence
            </button>
            <button
              onClick={() => setActiveTab('osint')}
              className={`whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'osint'
                  ? 'border-indigo-500 text-indigo-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              OSINT
            </button>
            <button
              onClick={() => setActiveTab('network')}
              className={`whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'network'
                  ? 'border-indigo-500 text-indigo-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              Network
            </button>
          </nav>
        </div>

        {/* Tab Content */}
        <div className="mt-6">
          {/* Overview Tab */}
          {activeTab === 'overview' && (
            <div className="space-y-6">
              <div className="bg-white p-6 rounded-lg shadow-md">
                <h2 className="text-xl font-bold text-gray-800 mb-4">Basic Profile Info</h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <h3 className="text-sm font-medium text-gray-500">Bio</h3>
                    <p className="mt-1 text-gray-900">{accountInfo.bio || 'No bio available'}</p>
                  </div>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <h3 className="text-sm font-medium text-gray-500">Risk Score</h3>
                      <p className="mt-1 text-gray-900">{accountInfo.risk_score || 0}</p>
                    </div>
                    <div>
                      <h3 className="text-sm font-medium text-gray-500">Is Suspicious</h3>
                      <p className="mt-1 text-gray-900">{accountInfo.is_suspicious ? 'Yes' : 'No'}</p>
                    </div>
                  </div>
                </div>
              </div>

              <div className="bg-white p-6 rounded-lg shadow-md">
                <h2 className="text-xl font-bold text-gray-800 mb-4">Summary</h2>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  <div className="bg-blue-50 p-4 rounded-lg">
                    <h3 className="text-sm font-medium text-blue-800">Flagged Posts</h3>
                    <p className="text-2xl font-bold text-blue-600">{flaggedPosts.length}</p>
                  </div>
                  <div className="bg-purple-50 p-4 rounded-lg">
                    <h3 className="text-sm font-medium text-purple-800">Platform</h3>
                    <div className="mt-2">
                      <span className="px-2 py-1 bg-purple-100 text-purple-800 text-sm rounded">
                        {accountInfo.platform}
                      </span>
                    </div>
                  </div>
                  <div className="bg-yellow-50 p-4 rounded-lg">
                    <h3 className="text-sm font-medium text-yellow-800">Created At</h3>
                    <div className="mt-2">
                      <span className="px-2 py-1 bg-yellow-100 text-yellow-800 text-sm rounded">
                        {new Date(accountInfo.created_at).toLocaleDateString()}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Evidence Tab */}
          {activeTab === 'evidence' && (
            <div className="bg-white p-6 rounded-lg shadow-md">
              <h2 className="text-xl font-bold text-gray-800 mb-4">Flagged Posts</h2>
              <div className="space-y-6">
                {flaggedPosts.map((post) => (
                  <div key={post.id} className="border border-gray-200 rounded-lg p-4">
                    <div className="flex">
                      {(post.image_url || post.imageUrl) && (
                        <div className="flex-shrink-0 mr-4">
                          <img 
                            src={post.image_url || post.imageUrl} 
                            alt="Post content" 
                            className="w-24 h-24 object-cover rounded"
                          />
                        </div>
                      )}
                      <div className="flex-1">
                        <p className="text-gray-700">{post.content || post.text}</p>
                        <div className="mt-2 flex items-center justify-between">
                          <div className="flex space-x-4">
                            <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-red-100 text-red-800">
                              {post.flag_type || post.classification || 'Unknown'}
                            </span>
                            <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-blue-100 text-blue-800">
                              Risk Score: {post.risk_score || post.confidence || 0}%
                            </span>
                          </div>
                          <span className="text-sm text-gray-500">{post.posted_at ? new Date(post.posted_at).toLocaleDateString() : (post.date ? new Date(post.date).toLocaleDateString() : '')}</span>
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* OSINT Tab */}
          {activeTab === 'osint' && (
            <div className="space-y-6">
              <div className="bg-white p-6 rounded-lg shadow-md">
                <h2 className="text-xl font-bold text-gray-800 mb-4">Linked Accounts</h2>
                <div className="overflow-x-auto">
                  <table className="min-w-full divide-y divide-gray-200">
                    <thead className="bg-gray-50">
                      <tr>
                        <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Platform
                        </th>
                        <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Handle
                        </th>
                      </tr>
                    </thead>
                    <tbody className="bg-white divide-y divide-gray-200">
                      {linkedAccounts.map((account, index) => (
                        <tr key={index}>
                          <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                            {account.platform}
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            {account.handle}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="bg-white p-6 rounded-lg shadow-md">
                <h2 className="text-xl font-bold text-gray-800 mb-4">Extracted Information</h2>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  <div>
                    <h3 className="text-sm font-medium text-gray-500">Emails</h3>
                    <ul className="mt-1 space-y-1">
                      {osintArtifacts && osintArtifacts.length > 0 && osintArtifacts[0].extracted_emails ? 
                        osintArtifacts[0].extracted_emails.split(',').map((email: string, index: number) => (
                          <li key={index} className="text-gray-900">{email.trim()}</li>
                        )) : 
                        <li className="text-gray-500">No emails extracted</li>
                      }
                    </ul>
                  </div>
                  <div>
                    <h3 className="text-sm font-medium text-gray-500">Phone Numbers</h3>
                    <ul className="mt-1 space-y-1">
                      {osintArtifacts && osintArtifacts.length > 0 && osintArtifacts[0].extracted_phone_numbers ? 
                        osintArtifacts[0].extracted_phone_numbers.split(',').map((phone: string, index: number) => (
                          <li key={index} className="text-gray-900">{phone.trim()}</li>
                        )) : 
                        <li className="text-gray-500">No phone numbers extracted</li>
                      }
                    </ul>
                  </div>
                  <div>
                    <h3 className="text-sm font-medium text-gray-500">Payment Handles</h3>
                    <ul className="mt-1 space-y-1">
                      {osintArtifacts && osintArtifacts.length > 0 && osintArtifacts[0].extracted_payment_handles ? 
                        osintArtifacts[0].extracted_payment_handles.split(',').map((handle: string, index: number) => (
                          <li key={index} className="text-gray-900">{handle.trim()}</li>
                        )) : 
                        <li className="text-gray-500">No payment handles extracted</li>
                      }
                    </ul>
                  </div>
                </div>
              </div>

              <div className="bg-white p-6 rounded-lg shadow-md">
                <h2 className="text-xl font-bold text-gray-800 mb-4">Reverse Image Matches</h2>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  <div className="border border-gray-200 rounded-lg p-2">
                    <img src="https://via.placeholder.com/100" alt="Match 1" className="w-full h-auto rounded" />
                    <p className="text-xs text-gray-500 mt-1">From: @similar_account</p>
                  </div>
                  <div className="border border-gray-200 rounded-lg p-2">
                    <img src="https://via.placeholder.com/100" alt="Match 2" className="w-full h-auto rounded" />
                    <p className="text-xs text-gray-500 mt-1">From: @another_user</p>
                  </div>
                  <div className="border border-gray-200 rounded-lg p-2">
                    <img src="https://via.placeholder.com/100" alt="Match 3" className="w-full h-auto rounded" />
                    <p className="text-xs text-gray-500 mt-1">From: @copycat</p>
                  </div>
                  <div className="border border-gray-200 rounded-lg p-2">
                    <img src="https://via.placeholder.com/100" alt="Match 4" className="w-full h-auto rounded" />
                    <p className="text-xs text-gray-500 mt-1">From: @duplicate</p>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Network Tab */}
          {activeTab === 'network' && (
            <div className="space-y-6">
              <div className="bg-white p-6 rounded-lg shadow-md">
                <h2 className="text-xl font-bold text-gray-800 mb-4">Connected Accounts</h2>
                <div className="overflow-x-auto">
                  <table className="min-w-full divide-y divide-gray-200">
                    <thead className="bg-gray-50">
                      <tr>
                        <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Account
                        </th>
                        <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Shared Hashtags
                        </th>
                        <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                          Shared Followers
                        </th>
                      </tr>
                    </thead>
                    <tbody className="bg-white divide-y divide-gray-200">
                      {networkConnections.map((connection: any, index: number) => (
                        <tr key={index}>
                          <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                            {connection.label || connection.username || 'N/A'}
                          </td>
                          <td className="px-6 py-4 text-sm text-gray-500">
                            <div className="flex flex-wrap gap-1">
                              {connection.hashtags && Array.isArray(connection.hashtags) ? 
                                connection.hashtags.map((tag: string, tagIndex: number) => (
                                  <span key={tagIndex} className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded">
                                    {tag}
                                  </span>
                                )) : 
                                <span className="px-2 py-1 bg-gray-100 text-gray-800 text-xs rounded">
                                  No hashtags
                                </span>
                              }
                            </div>
                          </td>
                          <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                            {connection.followers_count || connection.sharedFollowers || 'N/A'}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="bg-white p-6 rounded-lg shadow-md">
                <h2 className="text-xl font-bold text-gray-800 mb-4">Network Visualization</h2>
                <div className="h-96 bg-gray-100 rounded-lg flex items-center justify-center">
                  <p className="text-gray-500">Network graph visualization would appear here</p>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default SuspiciousAccountDetail;