from copy import deepcopy
from functools import partial

from precondition import Precondition, Status

from SimpleContainers import Queue, Stack
from base_types import * 

EdgeID = tuple[int, int]

class DiGraph(Precondition):
    def __init__(self):
        super().__init__()
        self._edges_dict = dict()
        self._vertices_dict = dict()
        self._last_id = 0
    
    # ---
    # запросы
    # ---
    
    @property
    def is_empty(self) -> bool:
        return len(self._vertices_dict) == 0    
    
    
    def has_vert_id(self, vert_id: int) -> bool:
        return vert_id in self._vertices_dict
    
    def has_edge_id(self, edge_id: EdgeID) -> bool:
        return edge_id in self._edges_dict      
    
    # предусловие - айдишка есть
    @Precondition.on
    def get_vertex_value(self, vert_id: int):
        self.pre_check(self.has_vert_id(vert_id))
        return self._vertices_dict.get(vert_id)    
    
    @property
    def last_id(self):
        return self._last_id
    
    @property
    def vertices_id_set(self) -> set[int]:
        return set(self._vertices_dict)
    
    @property
    def edges_id_set(self) -> set[int]:
        return set(self._edges_dict)    
    
    
    @property
    def vertices_values(self) -> list:
        return list(self._vertices_dict.values())
    
    # значения ребер
    @property
    def edges_values(self) -> list:
        return list(self._edges_dict.values())    
    
    # з / айди есть
    def get_in_verts(self, vert_id: int) -> set[int] | None:
        if not self.has_vert_id(vert_id):
            self._q_status = Status.ERR
            return None
        
        self._q_status = Status.OK        
        return set([edge[0] for edge in self.edges_id_set if edge[1] == vert_id])
    
    # з / айди есть
    def get_out_verts(self, vert_id: int) -> set[int] | None:
        if not self.has_vert_id(vert_id):
            self._q_status = Status.ERR
            return None
        
        self._q_status = Status.OK        
        return set([edge[1] for edge in self.edges_id_set if edge[0] == vert_id])
    
    # з / айди есть
    def get_neighbours(self, vert_id: int) -> set[int] | None:
        if not self.has_vert_id(vert_id):
            self._q_status = Status.ERR
            return None
        
        self._q_status = Status.OK  
        return self.get_in_verts(vert_id).union(self.get_out_verts(vert_id))
    
    # з / айди есть
    @Precondition.on
    def degree(self, vert_id: int) -> int:
        self.pre_check(self.has_vert_id(vert_id))
        return len(self.get_neighbours(vert_id))
    
    # з / ребро есть
    @Precondition.on
    def get_edge(self, edge_id: EdgeID):
        self.pre_check(self.has_edge_id(edge_id))
        return self._edges_dict.get(edge_id)    
    
    
    # ккк
    
    # к / есть обе вершины
    @Precondition.on
    def update_edge(self, edge_id: EdgeID, new_value = None):
        self.pre_check(self.has_vert_id(edge_id[0]) and self.has_vert_id(edge_id[1]))
        self._edges_dict[edge_id] = new_value
        
    # к / ребро есть
    @Precondition.on
    def remove_edge(self, edge_id: EdgeID):
        self.pre_check(self.has_edge_id(edge_id))
        self._edges_dict.pop(edge_id)    
    
    # к / -
    def add_vertex(self, new_value):
        self._last_id += 1
        self._vertices_dict[self._last_id] = new_value
        
    # к / айдишка есть
    @Precondition.on
    def update_vertex(self, vert_id: int, new_value):
        self.pre_check(self.has_vert_id(vert_id))
        self._vertices_dict[vert_id] = new_value
    
    # к / все айдишки есть в наличии
    def reject(self, vertices_id_subset: set[int]):
        if not (vertices_id_subset.issubset(self.vertices_id_set)):
            self._c_status = Status.ERR
            return

        if len(vertices_id_subset) == 0:
            self._vertices_dict.clear()
            self._edges_dict.clear()
            self._c_status = Status.OK
            return

        for vert_id in self.vertices_id_set.difference(vertices_id_subset):
            self._vertices_dict.pop(vert_id)

        for edge in self.edges_id_set:
            if not (edge[0] in vertices_id_subset and edge[1] in vertices_id_subset):
                self._edges_dict.pop(edge)

        self._last_id = max(vertices_id_subset)
        self._c_status = Status.OK    
    
    # предусловие -- айдишка должна быть
    def remove_vertex(self, vert_id: int):
        if not self.has_vert_id(vert_id):
            self._c_status == Status.ERR
            return
        
        for edge in filter(lambda ed: ed[0] == vert_id or ed[1] == vert_id, self.edges_values):
            self.remove_edge(edge)
            
        self._vertices_dict.pop(vert_id)
        self._c_status == Status.OK
    
    # команда -- предусловий нет
    def clear(self):
        self._edges_dict = dict()
        self._vertices_dict = dict()
        self._last_id = 0
        self._c_status = Status.NIL
        self._q_status = Status.NIL     
    
    
class BiGraph(DiGraph):
    # запрос, предусловий нет
    def get_edge(self, edge_id: EdgeID):
        return super().get_edge(tuple(sorted(edge_id)))
    
    # запрос, предусловий нет
    def has_edge_id(self, edge_id: EdgeID):
        return super().has_edge_id(tuple(sorted(edge_id)))
    
    # запрос, предусловий нет
    def bfs_base(self, action: callable, start_vert_id: int|None = None) -> list[int]:
        if self.is_empty:
            return set()
        
        bigraph: BiGraph = deepcopy(self)
        vert_id = None
        if start_vert_id != None:
            bigraph.vertices_id_set.remove(start_vert_id)
            vert_id =  start_vert_id
        else:
            vert_id = bigraph.vertices_id_set.pop()
        
        queue = Queue()
        queue.push(vert_id)
        visited = []
        
        while not queue.is_empty:
            vert_id = queue.pop()
            visited.append(vert_id)
            
            if not action(vert_id):
                break
            
            adj_set = bigraph.get_neighbours(vert_id)
            adj_set = adj_set.difference(visited)
            for id1 in adj_set:
                queue.push(id1)
                
        return visited
    
    # запрос, предусловий нет    
    def dfs_base(self, action: callable, start_vert_id: int|None = None) -> list[int]:
        if self.is_empty:
            return set()
        
        bigraph: BiGraph = deepcopy(self)
        vert_id = None
        if start_vert_id != None:
            bigraph.vertices_id_set.remove(start_vert_id)
            vert_id =  start_vert_id
        else:
            vert_id = bigraph.vertices_id_set.pop()
        
        stack = Stack()
        stack.push(vert_id)
        visited = []
        
        while not stack.is_empty:
            vert_id = stack.pop()
            visited.append(vert_id)
            
            if not action(vert_id):
                break
            
            adj_set = bigraph.get_neighbours(vert_id)
            adj_set = adj_set.difference(visited)
            for id1 in adj_set:
                stack.push(id1)
        return visited


    def bfs_all(action: callable, start_vertex_id: int|None = None) -> list[int]:
        ...
        
    
    # для большого количества компонентов работает неэффективно, но на практике их будет немного, в среднем 5-6, от силы 25
    # запрос, предусловий нет
    @property
    def connectivity_components(self) -> list[set[int]]:
        components = []
        bg: BiGraph = deepcopy(self)
        
        while not bg.is_empty:
            component = bg.bfs_base(action = lambda id_: True)
            components.append(component)
            bg.reject(bg.vertices_id_set.difference(component))
            
        return components        

    # ккк
    
    # к / без предусловий
    def update_edge(self, edge_id: EdgeID, new_value):
        super().update_edge(tuple(sorted(edge_id)), new_value)
    
    # к / без предусловий
    def remove_edge(self, edge_id: EdgeID):
        super().remove_edge(tuple(sorted(edge_id)))        