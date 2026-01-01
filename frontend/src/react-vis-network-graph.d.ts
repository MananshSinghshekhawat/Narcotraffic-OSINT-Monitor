declare module 'react-vis-network-graph' {
  import { Network as VisNetwork, DataSet, Data, Options } from 'vis-network';
  
  export interface NetworkProps {
    graph: {
      nodes: any[];
      edges: any[];
    };
    options?: Options;
    events?: any;
    style?: React.CSSProperties;
    getNetwork?: (network: VisNetwork) => void;
    getNodes?: (nodes: DataSet<any>) => void;
    getEdges?: (edges: DataSet<any>) => void;
  }
  
  export class Network extends React.Component<NetworkProps> {}
}