from __future__ import annotations
from geom2d_base import * 
from graph import *
from points1 import *
from copy import deepcopy
from dataclasses import dataclass

from precondition import Precondition, Status
Edge = tuple[int, int]

# геом граф -- враппер (фасад) над графом и точками

class GeomGraph(Precondition):
    def __init__(self, epsilon: float = EPSILON, dim: Dim23):
        self._points = StrangePoints(epsilon, dim)
        self._graph = BiGraph()

    # запросы
    @property
    def epsilon(self) -> float:
        return self._points.epsilon
    
    @property 
    def dim(self) -> Dim23:
        return self._points.dim
    
    # степень вершины
    # предусловие - точка есть
    @Precondition.on
    def degree(self, id_: int) -> int:
        return self._graph.degree(id_)
    
    # предусловие: точка есть
    # None если не найден
    @Precondition.on
    def find_point(self, point: Point23) -> int:
        self.pre_check(ans != None, message="Point is not founded")
        ans = self._points.ext(point)
        return ans
    
    def has_point(self, point: Point23) -> bool:
        return self._points.has_point(point)
    
    @Precondition.on
    def add_vertex(self, point: Point23):
        self.pre_check(not self.has_point(point), "Point is already exist")
        new_id = self._graph.add_vertex(point)
        self._points.add(point, new_id)
        return new_id 
    
    @Precondition.on
    def add_edge(self, id_from: int, id_to: int, edge_value):
        self._graph.update_edge(id_from, id_to, edge_value)
        
    @property
    def all_vertices(self) -> list[Point23Ext]:
        return [Point23Ext(point=self._graph[id_], ext=id_) for id_ in self._graph.vertices_id_set]
    
    @property
    def all_edges(self) -> list(Edge):
        return self._graph.edges_id_set
    
    @Precondition.on
    def remove(self, id_: int):
        point = self.get(id_)
        self.pre_check(point != None, message="Point is not exist")
        self._graph.remove_vertex(id_)
        self._points.remove(point)
    
    @Precondition.on
    def reject(self, id_set: set[int]):
        self.pre_check(id_set.issubset(self.id_set), message="Reject: id_set is not subset")
        self._graph.reject(id_set)
        self._points = StrangePoints(self.epsilon, self.dim)
        for id_ in self._graph.vertices_id_set:
            self._points.add(self._graph[id_])
    
    @Precondition.on
    def subgraph(self, id_set: set[int]) -> GeomGraph:
        self.pre_check(id_set.issubset(self.id_set), message="subgraph: id_set is not subset")
        return deepcopy(self).reject(id_set)
    
    def get(self, item: int) -> Point23Ext | None:
        return self._graph.get(item)
    
    @property
    def id_set(self) -> set[int]:
        return self._graph.vertices_id_set
    

