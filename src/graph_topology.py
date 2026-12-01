from graph import *

class ConnectedGraphTopologyType(Enum):
    TopologyGG = 0
    TopologyPline = 1
    TopologyContour = 2
    TopologyPoint = 3
    TopologySegment = 4
    TopologyTree = 5
    
CGTT = ConnectedGraphTopologyType

def graph_degrees_count_list(graph: BiGraph):
    id_list = list(graph.id_set)
    degrees_list = [graph.degree(id_) for id_ in id_list]
    max_degree = max(degrees_list)
    ans = [0] * (max_degree+1)
    for degree in degrees_list:
        ans[degree] += 1
    return ans

def connected_graph_topology_type(connected_graph: BiGraph) -> CGTT:
    DCL = graph_degrees_count_list(connected_graph)
    if len(DCL) == 3 and DCL[0] == 0 and DCL[1] == 0:
        return CGTT.TopologyContour
    
    if len(DCL) == 3 and DCL[0] == 0 and DCL[1] == 2: 
        if DCL[2] > 0:
            return CGTT.TopologyPline
        else:
            return CGTT.TopologySegment
        
    if len(DCL) == 1 and DCL[0] == 1:
        return CGTT.TopologyPoint
    
    return CGTT.TopologyGG

def split_graph_to_connected(graph: BiGraph):
    components = connectivity_components(graph)
    return set([graph.subgraph(component) for component in components])

def topology_dict(graph: BiGraph):
    ans = dict()
    for topology_type in ConnectedGraphTopologyType:
        ans[topology_type] = set()
        
    for component in split_graph_to_connected(graph):
        topology_type = connected_graph_topology_type(component)
        ans[topology_type].add(component)
    
    return ans

def contour_search(contour_graph: BiGraph):
    return graph_dfs_base(contour_graph, lambda x: True)




    
    