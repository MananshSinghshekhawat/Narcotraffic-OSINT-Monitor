import React, { useState, useEffect, useRef } from 'react';
import { Network } from 'vis-network/standalone';
import 'vis-network/styles/vis-network.css';
import { useNetworkGraph } from '../hooks/useApi';
import { useNavigate } from 'react-router-dom';

interface Node {
  id: string;
  label: string;
  group: string;
  riskLevel?: number;
  risk_level?: number;
  platform?: string;
}

interface Edge {
  from: string;
  to: string;
  label?: string;
  type: string;
}

interface NetworkData {
  nodes: Node[];
  edges: Edge[];
}

const NetworkGraphScreen: React.FC = () => {
  const [riskLevelRange, setRiskLevelRange] = useState<[number, number]>([0, 100]);
  const [platformFilter, setPlatformFilter] = useState<string>('all');
  const [dateRange, setDateRange] = useState<string>('all');
  
  const networkRef = useRef<HTMLDivElement>(null);
  const networkInstance = useRef<any>(null);
  const navigate = useNavigate();
  
  // Map date range to days
  const dateRangeToDays: Record<string, number> = {
    'all': 365,
    'today': 1,
    'week': 7,
    'month': 30,
    '3months': 90,
  };
  
  const {
    data: networkData,
    isLoading,
    isError
  } = useNetworkGraph({
    risk_min: riskLevelRange[0],
    risk_max: riskLevelRange[1],
    platform: platformFilter !== 'all' ? platformFilter : undefined,
    days: dateRangeToDays[dateRange],
  });
  
  // Provide a default value when networkData is undefined
  const currentNetworkData: NetworkData = networkData || { nodes: [], edges: [] };
  
  // Debug logging
  console.log('Network data:', networkData);
  console.log('Current network data:', currentNetworkData);
  console.log('Nodes count:', currentNetworkData.nodes?.length || 0);
  console.log('Edges count:', currentNetworkData.edges?.length || 0);

  useEffect(() => {
    // Initialize network when component mounts
    if (networkRef.current && !isLoading && !isError && networkInstance.current === null) {
      // Create network instance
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
          'high-risk': { color: { border: '#d32f2f', background: '#ef5350' } },
          'medium-risk': { color: { border: '#f57c00', background: '#ffb74d' } },
          'low-risk': { color: { border: '#388e3c', background: '#81c784' } },
          'hashtag': { color: { border: '#1976d2', background: '#64b5f6', highlight: { border: '#1565c0', background: '#42a5f5' } }, shape: 'star' }
        },
        physics: {
          stabilization: {
            enabled: true,
            iterations: 1000,
            updateInterval: 25,
          },
          barnesHut: {
            gravitationalConstant: -8000,
            centralGravity: 0.3,
            springLength: 95,
            springConstant: 0.04,
            damping: 0.09,
          },
        },
        height: '800px',
        interaction: {
          hover: true,
          tooltipDelay: 300,
        }
      };

      networkInstance.current = new Network(networkRef.current, data, options);

      // Add tooltip functionality
      networkInstance.current.on("hoverNode", function (params: any) {
        // In a real app, you might show more detailed information here
      });

      // Add click functionality to navigate to account detail page
      networkInstance.current.on('click', function(params: any) {
        if (params.nodes.length > 0) {
          const nodeId = params.nodes[0];
          // Navigate to the account detail page using the node ID
          navigate(`/account/${nodeId}`);
        }
      });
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
    if (networkInstance.current && !isLoading && !isError) {
      // Filter nodes based on risk level and platform
      const filteredNodes = currentNetworkData.nodes.filter(node => {
        // Determine risk level for filtering
        const riskLevel = node.risk_level !== undefined ? node.risk_level : (node.riskLevel !== undefined ? node.riskLevel : 0);
        const riskMatch = riskLevel !== undefined 
          ? riskLevel >= riskLevelRange[0] && riskLevel <= riskLevelRange[1]
          : true;
        const platformMatch = platformFilter === 'all' || node.platform === platformFilter;
        return riskMatch && platformMatch;
      });

      // Filter edges based on filtered nodes
      const nodeIds = filteredNodes.map(node => node.id);
      const filteredEdges = currentNetworkData.edges.filter(edge => 
        nodeIds.includes(edge.from) && nodeIds.includes(edge.to)
      );

      // Update the network with new data
      // Ensure node IDs are strings for vis-network
      const nodesWithFormattedIds = filteredNodes.map(node => ({
        ...node,
        id: String(node.id),
      }));
      
      // Ensure edge from/to are strings for vis-network
      const edgesWithFormattedIds = filteredEdges.map(edge => ({
        ...edge,
        from: String(edge.from),
        to: String(edge.to),
      }));
      
      networkInstance.current.setData({
        nodes: nodesWithFormattedIds,
        edges: edgesWithFormattedIds,
      });
    }
  }, [currentNetworkData, riskLevelRange, platformFilter, dateRange, isLoading, isError]);

  const handleRiskLevelChange = (e: React.ChangeEvent<HTMLInputElement>, index: number) => {
    const value = parseInt(e.target.value);
    const newRange = [...riskLevelRange] as [number, number];
    newRange[index] = value;
    setRiskLevelRange(newRange);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-gray-900">Narcotraffic OSINT Monitor</h1>
          <div className="flex items-center space-x-4">
            <span className="text-sm font-medium text-gray-700">Network Graph</span>
          </div>
        </div>
      </header>

      <div className="flex">
        {/* Left sidebar filters */}
        <div className="w-64 bg-white shadow p-4 h-screen overflow-y-auto">
          <h2 className="text-lg font-semibold text-gray-800 mb-4">Filters</h2>
          
          <div className="mb-6">
            <h3 className="text-md font-medium text-gray-700 mb-2">Risk Level</h3>
            <div className="px-2">
              <div className="flex justify-between text-xs text-gray-600 mb-1">
                <span>Low ({riskLevelRange[0]})</span>
                <span>High ({riskLevelRange[1]})</span>
              </div>
              <div className="space-y-3">
                <input
                  type="range"
                  min="0"
                  max="100"
                  value={riskLevelRange[0]}
                  onChange={(e) => handleRiskLevelChange(e, 0)}
                  className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
                />
                <input
                  type="range"
                  min="0"
                  max="100"
                  value={riskLevelRange[1]}
                  onChange={(e) => handleRiskLevelChange(e, 1)}
                  className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
                />
              </div>
            </div>
          </div>

          <div className="mb-6">
            <h3 className="text-md font-medium text-gray-700 mb-2">Platform</h3>
            <select 
              value={platformFilter}
              onChange={(e) => setPlatformFilter(e.target.value)}
              className="w-full border border-gray-300 rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-indigo-500 focus:border-indigo-500"
            >
              <option value="all">All Platforms</option>
              <option value="twitter">Twitter</option>
              <option value="instagram">Instagram</option>
              <option value="facebook">Facebook</option>
              <option value="telegram">Telegram</option>
            </select>
          </div>

          <div className="mb-6">
            <h3 className="text-md font-medium text-gray-700 mb-2">Date Range</h3>
            <select 
              value={dateRange}
              onChange={(e) => setDateRange(e.target.value)}
              className="w-full border border-gray-300 rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-indigo-500 focus:border-indigo-500"
            >
              <option value="all">All Time</option>
              <option value="today">Today</option>
              <option value="week">This Week</option>
              <option value="month">This Month</option>
              <option value="3months">Last 3 Months</option>
            </select>
          </div>

          <div className="mb-6">
            <h3 className="text-md font-medium text-gray-700 mb-2">Legend</h3>
            <div className="space-y-2">
              <div className="flex items-center">
                <div className="w-4 h-4 rounded-full bg-red-400 mr-2"></div>
                <span className="text-sm">High Risk</span>
              </div>
              <div className="flex items-center">
                <div className="w-4 h-4 rounded-full bg-yellow-400 mr-2"></div>
                <span className="text-sm">Medium Risk</span>
              </div>
              <div className="flex items-center">
                <div className="w-4 h-4 rounded-full bg-green-400 mr-2"></div>
                <span className="text-sm">Low Risk</span>
              </div>
              <div className="flex items-center">
                <div className="w-4 h-4 rounded bg-blue-400 mr-2"></div>
                <span className="text-sm">Hashtag</span>
              </div>
            </div>
          </div>

          <div className="mb-6">
            <h3 className="text-md font-medium text-gray-700 mb-2">Graph Settings</h3>
            <div className="space-y-4">
              <div>
                <label className="text-sm text-gray-600">Node Size</label>
                <input
                  type="range"
                  min="10"
                  max="50"
                  defaultValue="20"
                  className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
                  onChange={(e) => {
                    const size = parseInt(e.target.value);
                    if (networkInstance.current) {
                      const options = {
                        nodes: { size: size },
                      };
                      networkInstance.current.setOptions(options);
                    }
                  }}
                />
              </div>
              
              <div>
                <label className="text-sm text-gray-600">Edge Width</label>
                <input
                  type="range"
                  min="1"
                  max="10"
                  defaultValue="2"
                  className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
                  onChange={(e) => {
                    const width = parseInt(e.target.value);
                    if (networkInstance.current) {
                      const options = {
                        edges: { width: width },
                      };
                      networkInstance.current.setOptions(options);
                    }
                  }}
                />
              </div>
              
              <div>
                <label className="text-sm text-gray-600">Physics</label>
                <select 
                  className="w-full border border-gray-300 rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-indigo-500 focus:border-indigo-500"
                  onChange={(e) => {
                    const physicsEnabled = e.target.value === 'true';
                    if (networkInstance.current) {
                      const options = {
                        physics: { enabled: physicsEnabled },
                      };
                      networkInstance.current.setOptions(options);
                    }
                  }}
                >
                  <option value="true">Enabled</option>
                  <option value="false">Disabled</option>
                </select>
              </div>
            </div>
          </div>
        </div>

        {/* Main graph area */}
        <main className="flex-1 p-6">
          <div className="bg-white p-6 rounded-lg shadow-md h-full">
            <h2 className="text-xl font-bold text-gray-800 mb-4">Network Visualization</h2>
            {isLoading ? (
              <div className="flex items-center justify-center h-[800px]">
                <div className="text-center">
                  <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto"></div>
                  <p className="mt-4 text-gray-600">Loading network data...</p>
                </div>
              </div>
            ) : isError ? (
              <div className="flex items-center justify-center h-[800px]">
                <div className="text-center">
                  <h3 className="text-lg font-semibold text-gray-800">Error loading network</h3>
                  <p className="mt-2 text-gray-600">Please try again later.</p>
                </div>
              </div>
            ) : (
              <div 
                ref={networkRef}
                className="w-full"
                style={{ height: '800px' }}
              />
            )}
          </div>
        </main>
      </div>
    </div>
  );
};

export default NetworkGraphScreen;