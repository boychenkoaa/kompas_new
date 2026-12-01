from __future__ import annotations
from geom2d_base import Dim23, Point23, Point23Ext, EPSILON
from graph import BiGraph
from points1 import StrangePoints
from copy import deepcopy
from dataclasses import dataclass
from precondition import Precondition
from typing import Optional, Set, List, Any

# Type definitions
EdgeID = tuple[int, int]

class GeomGraph(Precondition):
    """
    A geometric graph implementation that combines a bidirectional graph with geometric points.
    
    This class serves as a facade/wrapper over a BiGraph and StrangePoints, providing
    a unified interface for working with geometric graphs where vertices are associated
    with points in 2D or 3D space.
    
    Attributes: 
        _points (StrangePoints): Manages the geometric points and their IDs
        _graph (BiGraph): The underlying graph structure
    """
    
    def __init__(self, dim: Dim23, epsilon: float = EPSILON):
        """
        Initialize a new geometric graph.
        
        Args:
            dim (Dim23): The dimension of the space (2D or 3D)
            epsilon (float): The precision for point comparison
        """
        self._points = StrangePoints(epsilon, dim)
        self._graph = BiGraph()
    
    # ===== Queries =====
    @property
    def epsilon(self) -> float:
        """Get the precision value used for point comparison."""
        return self._points.epsilon
    
    @property 
    def dim(self) -> Dim23:
        """Get the dimension of the space (2D or 3D)."""
        return self._points.dim
    
    def degree(self, id_: int) -> int:
        """
        Get the degree of a vertex (number of connected edges).
        
        Args:
            id_ (int): The vertex ID
            
        Returns:
            int: The number of edges connected to the vertex
        """
        return self._graph.degree(id_)
    
    def last_id(self) -> int:
        """Get the last assigned vertex ID."""
        return self._graph.last_id
    
    @Precondition.on
    def find_point(self, point: Point23) -> int:
        """
        Find the ID of a point in the graph.
        
        Args:
            point (Point23): The point to find
            
        Returns:
            int: The ID of the point if found
            
        Raises:
            Exception: If the point is not found (precondition violation)
        """
        id_ = self._points.ext(point)
        self.pre_check(id_ is not None)
        return id_
    
    def has_point(self, point: Point23) -> bool:
        """
        Check if a point exists in the graph.
        
        Args:
            point (Point23): The point to check
            
        Returns:
            bool: True if the point exists, False otherwise
        """
        return self._points.ext(point) is not None
    
    # ===== Commands =====
    @Precondition.on
    def add_vertex(self, point: Point23) -> None:
        """
        Add a new vertex with the given point.
        
        Args:
            point (Point23): The point to add
            
        Raises:
            Exception: If the point already exists (precondition violation)
        """
        id_ = self.find_point(point)
        self.pre_check(not self.is_OK)
        self._graph.add_vertex(point)
        self._points.add(point, id_)
    
    def add_edge(self, id_from: int, id_to: int, edge_value: Any) -> None:
        """
        Add an edge between two vertices.
        
        Args:
            id_from (int): The source vertex ID
            id_to (int): The target vertex ID
            edge_value: The value to associate with the edge
        """
        self._graph.update_edge(id_from, id_to, edge_value)
    
    @property
    def all_vertices(self) -> List[Point23Ext]:
        """
        Get all vertices in the graph with their associated points.
        
        Returns:
            List[Point23Ext]: List of vertices with their points and IDs
        """
        return [Point23Ext(point=self._graph[id_], ext=id_) 
                for id_ in self._graph.vertices_id_set]
    
    @property
    def all_edges(self) -> Set[EdgeID]:
        """
        Get all edges in the graph.
        
        Returns:
            Set[EdgeID]: Set of edge IDs (tuples of vertex IDs)
        """
        return self._graph.edges_id_set
    
    @Precondition.on
    def remove(self, id_: int) -> None:
        """
        Remove a vertex and its associated point from the graph.
        
        Args:
            id_ (int): The ID of the vertex to remove
            
        Raises:
            Exception: If the vertex doesn't exist (precondition violation)
        """
        point = self.get(id_)
        self.pre_check(point is not None)
        self._graph.remove_vertex(id_)
        self._points.remove(point)
    
    @Precondition.on
    def reject(self, id_set: Set[int]) -> None:
        """
        Remove a set of vertices and their associated points from the graph.
        
        Args:
            id_set (Set[int]): Set of vertex IDs to remove
            
        Raises:
            Exception: If the operation fails (precondition violation)
        """
        self._graph.reject(id_set)
        self.pre_check(self._graph.is_OK)
        self._points = StrangePoints(self.epsilon, self.dim)
        for id_ in self._graph.vertices_id_set:
            self._points.add(self._graph.get_vertex_value(id_), id_)
    
    @Precondition.on
    def subgraph(self, id_set: Set[int]) -> 'GeomGraph':
        """
        Create a subgraph containing only the specified vertices.
        
        Args:
            id_set (Set[int]): Set of vertex IDs to include in the subgraph
            
        Returns:
            GeomGraph: A new graph containing only the specified vertices
            
        Raises:
            Exception: If the operation fails (precondition violation)
        """
        ans = deepcopy(self)
        ans.reject(id_set)
        self.pre_check(ans.is_OK)
        return ans
    
    @Precondition.on
    def get(self, item: int) -> Point23Ext:
        """
        Get a vertex's point and ID.
        
        Args:
            item (int): The vertex ID
            
        Returns:
            Point23Ext: The point and its ID
            
        Raises:
            Exception: If the vertex doesn't exist (precondition violation)
        """
        ans = self._graph.get_vertex_value(item)
        self.pre_check(self._graph.is_OK)
        return ans
    
    @property
    def id_set(self) -> Set[int]:
        """
        Get the set of all vertex IDs in the graph.
        
        Returns:
            Set[int]: Set of all vertex IDs
        """
        return self._graph.vertices_id_set