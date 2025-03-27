from enum import Enum
from graph import BiGraph
from typing import Any

class ConnectivityComponentTopology(Enum):
    EMPTY = -1
    UNKNOWN = 0
    PLINE = 1
    CONTOUR = 2
    POINT = 3
    SEGMENT = 4

CCTopo = ConnectivityComponentTopology

ConditionValue = tuple[bool, Any]

def cond(condition_values: list[ConditionValue], default_value: Any) -> Any:
    for condition, value in condition_values:
        if condition:
            return value
    return default_value
    


def getCCTopo(connected_graph: BiGraph) -> CCTopo:
    Ne = len(connected_graph.edges_id_set)
    degrees = [connected_graph.degree(vert_id) for vert_id in connected_graph.vertices_id_set]
    Nv = len(degrees)
    condition_values = [(Nv == 0, CCTopo.EMPTY),
                  (Nv == 1, CCTopo.POINT), 
                  ((Nv == 2) and (Ne == 1), CCTopo.SEGMENT),
                  (all([degree == 2 for degree in degrees]), CCTopo.CONTOUR),
                  (Nv == Ne - 1, CCTopo.PLINE)
                  ]
    return cond(condition_values, CCTopo.UNKNOWN)
    
    