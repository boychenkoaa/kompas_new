from __future__ import annotations
from copy import deepcopy
from enum import Enum
from functools import partial
from typing import Callable, Dict, List, Optional, Set, Tuple, TypeVar, Generic
from precondition import Precondition, Status
from SimpleContainers import Queue, Stack
from base_types import *
from base import cond

# Type definitions
T = TypeVar('T')  # Vertex value type
EdgeID = Tuple[int, int]

class CCTopo(Enum):
    """Enumeration of possible graph topology types."""
    UNKNOWN = 0
    EMPTY = 1
    POINT = 2
    SEGMENT = 3
    PLINE = 4
    CONTOUR = 5

class DiGraph(Precondition, Generic[T]):
    """
    A directed graph implementation with precondition checks.
    Supports vertices and edges with associated values.
    """
    
    def __init__(self) -> None:
        """Initialize an empty directed graph."""
        super().__init__()
        self._edges_dict: Dict[EdgeID, Optional[T]] = {}
        self._vertices_dict: Dict[int, T] = {}
        self._last_id: int = 0
    
    # ===== Queries =====
    @property
    def is_empty(self) -> bool:
        """Check if the graph is empty."""
        return len(self._vertices_dict) == 0
    
    def has_vert_id(self, vert_id: int) -> bool:
        """Check if a vertex with given ID exists."""
        return vert_id in self._vertices_dict
    
    def has_edge_id(self, edge_id: EdgeID) -> bool:
        """Check if an edge with given ID exists."""
        return edge_id in self._edges_dict
    
    @Precondition.on
    def get_vertex_value(self, vert_id: int) -> T:
        """Get the value associated with a vertex."""
        self.pre_check(self.has_vert_id(vert_id))
        return self._vertices_dict[vert_id]
    
    @property
    def last_id(self) -> int:
        """Get the last assigned vertex ID."""
        return self._last_id
    
    @property
    def vertices_id_set(self) -> Set[int]:
        """Get the set of all vertex IDs."""
        return set(self._vertices_dict)
    
    @property
    def edges_id_set(self) -> Set[EdgeID]:
        """Get the set of all edge IDs."""
        return set(self._edges_dict)
    
    @property
    def vertices_values(self) -> List[T]:
        """Get the list of all vertex values."""
        return list(self._vertices_dict.values())
    
    @property
    def edges_values(self) -> List[Optional[T]]:
        """Get the list of all edge values."""
        return list(self._edges_dict.values())
    
    @Precondition.on
    def get_in_verts(self, vert_id: int) -> Set[int]:
        """Get the set of vertices with edges pointing to the given vertex."""
        self.pre_check(self.has_vert_id(vert_id))
        return {edge[0] for edge in self.edges_id_set if edge[1] == vert_id}
    
    @Precondition.on
    def get_out_verts(self, vert_id: int) -> Set[int]:
        """Get the set of vertices that the given vertex points to."""
        self.pre_check(self.has_vert_id(vert_id))
        return {edge[1] for edge in self.edges_id_set if edge[0] == vert_id}
    
    @Precondition.on
    def get_neighbours(self, vert_id: int) -> Set[int]:
        """Get the set of all neighboring vertices."""
        self.pre_check(self.has_vert_id(vert_id))
        return self.get_in_verts(vert_id).union(self.get_out_verts(vert_id))
    
    @Precondition.on
    def degree(self, vert_id: int) -> int:
        """Get the degree of a vertex (number of connected edges)."""
        self.pre_check(self.has_vert_id(vert_id))
        return len(self.get_neighbours(vert_id))
    
    @Precondition.on
    def get_edge(self, edge_id: EdgeID) -> Optional[T]:
        """Get the value associated with an edge."""
        self.pre_check(self.has_edge_id(edge_id))
        return self._edges_dict[edge_id]
    
    # ===== Commands =====
    @Precondition.on
    def update_edge(self, edge_id: EdgeID, new_value: Optional[T] = None) -> None:
        """Update the value of an existing edge."""
        self.pre_check(self.has_vert_id(edge_id[0]) and self.has_vert_id(edge_id[1]))
        self._edges_dict[edge_id] = new_value
    
    @Precondition.on
    def remove_edge(self, edge_id: EdgeID) -> None:
        """Remove an edge from the graph."""
        self.pre_check(self.has_edge_id(edge_id))
        self._edges_dict.pop(edge_id)
    
    def add_vertex(self, new_value: T) -> None:
        """Add a new vertex with the given value."""
        self._last_id += 1
        self._vertices_dict[self._last_id] = new_value
    
    @Precondition.on
    def update_vertex(self, vert_id: int, new_value: T) -> None:
        """Update the value of an existing vertex."""
        self.pre_check(self.has_vert_id(vert_id))
        self._vertices_dict[vert_id] = new_value
    
    @Precondition.on
    def remove_vertex(self, vert_id: int) -> None:
        """Remove a vertex and all its connected edges."""
        self.pre_check(self.has_vert_id(vert_id))
        self._edges_dict = {edge: val for edge, val in self._edges_dict.items() 
                          if vert_id not in edge}
        self._vertices_dict.pop(vert_id)
    
    def clear(self) -> None:
        """Clear the graph, removing all vertices and edges."""
        self._edges_dict = {}
        self._vertices_dict = {}
        self._last_id = 0
        self._c_status = Status.NIL
        self._q_status = Status.NIL

class BiGraph(DiGraph[T]):
    """
    A bidirectional graph implementation that extends DiGraph.
    Automatically handles edge direction symmetry.
    """
    
    def get_edge(self, edge_id: EdgeID) -> Optional[T]:
        """Get the value of an edge, handling bidirectional symmetry."""
        return super().get_edge(tuple(sorted(edge_id)))
    
    def has_edge_id(self, edge_id: EdgeID) -> bool:
        """Check if an edge exists, handling bidirectional symmetry."""
        return super().has_edge_id(tuple(sorted(edge_id)))
    
    def dfs_base(self, walk_action: Callable[[int], bool], 
                start_vert_id: Optional[int] = None) -> List[int]:
        """
        Perform a depth-first search starting from the given vertex.
        
        Args:
            walk_action: Function to call for each visited vertex
            start_vert_id: Optional starting vertex ID
            
        Returns:
            List of visited vertex IDs
        """
        if self.is_empty:
            return []
        
        graph = deepcopy(self)
        vert_id = start_vert_id if start_vert_id is not None else graph.vertices_id_set.pop()
        if start_vert_id is not None:
            graph.vertices_id_set.remove(start_vert_id)
        
        stack = Stack()
        stack.push(vert_id)
        visited = []
        
        while not stack.is_empty:
            vert_id = stack.pop()
            visited.append(vert_id)
            
            if not walk_action(vert_id):
                break
            
            adj_set = graph.get_neighbours(vert_id)
            adj_set = adj_set.difference(visited)
            for id1 in adj_set:
                stack.push(id1)
        return visited
    
    def bfs_all(self, walk_action: Callable[[int], bool]) -> List[List[int]]:
        """
        Perform breadth-first search on all components.
        
        Args:
            walk_action: Function to call for each visited vertex
            
        Returns:
            List of lists containing visited vertices for each component
        """
        result = []
        if self.is_empty:
            return result
        
        graph = deepcopy(self)
        for vert_id in graph.vertices_id_set:
            graph.update_vertex(vert_id, False)
        
        while not graph.is_empty:
            vert_id = graph.vertices_id_set.pop()
            queue = Queue()
            queue.push(vert_id)
            graph.update_vertex(vert_id, True)
            visited = []
            
            while not queue.is_empty:
                vert_id = queue.pop()
                neighbours = graph.get_neighbours(vert_id)
                non_visited = [nb_id for nb_id in neighbours 
                             if not graph.get_vertex_value(nb_id)]
                visited.append(vert_id)
                
                if not walk_action(vert_id):
                    break
                    
                for nb_vert_id in non_visited:
                    queue.push(nb_vert_id)
                    graph.update_vertex(nb_vert_id, True)
            
            result.append(visited)
            for visited_id in visited:
                graph.remove_vertex(visited_id)
        
        return result
    
    @property
    def cc(self) -> List[BiGraph[T]]:
        """
        Get the connected components of the graph.
        
        Returns:
            List of BiGraph objects, each representing a connected component
        """
        bfs_result = self.bfs_all(lambda _: True)
        
        # Map vertex IDs to component indices
        component_map = {vert_id: idx 
                        for idx, component in enumerate(bfs_result)
                        for vert_id in component}
        
        # Create new graphs for each component
        result: List[BiGraph[T]] = []
        old_new_map = {}
        
        for component_idx, component in enumerate(bfs_result):
            result.append(BiGraph())
            for old_vert_id in component:
                result[-1].add_vertex(self.get_vertex_value(old_vert_id))
                old_new_map[old_vert_id] = result[-1].last_id
        
        # Add edges to components
        for edge_id in self.edges_id_set:
            new_edge_id = (old_new_map[edge_id[0]], old_new_map[edge_id[1]])
            component_idx = component_map[edge_id[0]]
            result[component_idx].update_edge(new_edge_id, self.get_edge(edge_id))
        
        return result
    
    def update_edge(self, edge_id: EdgeID, new_value: Optional[T] = None) -> None:
        """Update an edge, handling bidirectional symmetry."""
        super().update_edge(tuple(sorted(edge_id)), new_value)
    
    def remove_edge(self, edge_id: EdgeID) -> None:
        """Remove an edge, handling bidirectional symmetry."""
        super().remove_edge(tuple(sorted(edge_id)))
    
    def topology(self) -> CCTopo:
        """
        Determine the topology type of the graph.
        
        Returns:
            CCTopo enum value indicating the graph's topology
        """
        edge_count = len(self._edges_dict)
        degrees = [self.degree(vert_id) for vert_id in self.vertices_id_set]
        vertex_count = len(self._vertices_dict)
        
        conditions = [
            (vertex_count == 0, CCTopo.EMPTY),
            (vertex_count == 1, CCTopo.POINT),
            ((vertex_count == 2) and (edge_count == 1), CCTopo.SEGMENT),
            (all(degree == 2 for degree in degrees), CCTopo.CONTOUR),
            (vertex_count == edge_count - 1, CCTopo.PLINE)
        ]
        
        return cond(conditions, CCTopo.UNKNOWN)
    
    @property
    def components_topology_list(self) -> List[CCTopo]:
        """Get the topology type of each connected component."""
        return [component.topology() for component in self.cc]        