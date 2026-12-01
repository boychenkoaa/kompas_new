# test graph

from unittest import TestCase, main
from graph import DiGraph, BiGraph

FAKE_ID = -1

class TestDiGraph(TestCase):
    def setUp(self):
        self.g = DiGraph()
        self.g.add_vertex(4)
        self.id0 = self.g.last_id
        self.g.add_vertex(5)
        self.id1 = self.g.last_id
        self.g.add_vertex(6)
        self.id2 = self.g.last_id
        self.g.update_edge((self.id0, self.id1), "01")
        self.g.update_edge((self.id1, self.id2), "12")
        self.g.update_edge((self.id0, self.id2), "02")
        self.aE = self.assertEqual
        self.aT = self.assertTrue
        self.aF = self.assertFalse
 
    def test_is_empty(self):
        self.aF(self.g.is_empty)
        self.g.clear()
        self.aT(self.g.is_empty)
        
    def test_has_vert_id(self):
        self.aT(self.g.has_vert_id(self.id0))
        self.aF(self.g.has_vert_id(FAKE_ID))
    
    def test_has_edge_id(self):
        self.aT(self.g.has_edge_id((self.id0, self.id1)))
        self.aF(self.g.has_edge_id((self.id0, FAKE_ID)))
        self.aF(self.g.has_edge_id((FAKE_ID, self.id1)))
        
    def test_get_vertex_value(self):
        self.aT(self.g.get_vertex_value(self.id0) == 4)
        self.aF(self.g.get_vertex_value(self.id0) == 5)
        self.aT(self.g.is_OK)
        self.aF(self.g.get_vertex_value(FAKE_ID) == 5)
        self.aF(self.g.is_OK)
    
    def test_vertices_id_set(self):
        self.aE(self.g.vertices_id_set, set([self.id0, self.id1, self.id2]))
    
    def test_edges_id_set(self):
        self.aE(self.g.edges_id_set, set([(self.id0, self.id1), (self.id1, self.id2), (self.id0, self.id2)]))
    
    def test_vertices_values(self):
        self.aE(set(self.g.vertices_values), set([4, 5, 6]))
    
    def test_edges_values(self):
        self.aE(set(self.g.edges_values), set(["01", "02", "12"]))
    
    def test_get_in_verts(self):
        self.aE(self.g.get_in_verts(self.id0), set())
        self.aE(self.g.get_in_verts(self.id1), set([self.id0]))
        self.aE(self.g.get_in_verts(self.id2), set([self.id0, self.id1]))
    
    def test_get_out_verts(self) :
        self.aE(self.g.get_out_verts(self.id2), set())
        self.aE(self.g.get_out_verts(self.id1), set([self.id2]))
        self.aE(self.g.get_out_verts(self.id0), set([self.id2, self.id1]))
    
    def test_get_neighbours(self):
        self.aE(self.g.get_neighbours(self.id0), set([self.id2, self.id1]))
        self.aE(self.g.get_neighbours(self.id1), set([self.id0, self.id2]))
        self.aE(self.g.get_neighbours(self.id2), set([self.id0, self.id1]))
        self.aT(self.g.is_OK)
        self.aE(self.g.get_neighbours(FAKE_ID), None)
        self.aF(self.g.is_OK)
        
    def test_degree(self):
        self.aE(self.g.degree(self.id0), 2)
        self.aE(self.g.degree(self.id1), 2)
        self.aE(self.g.degree(self.id2), 2)
        self.aT(self.g.is_OK)
        self.aE(self.g.degree(FAKE_ID), None)
        self.aF(self.g.is_OK)
    
    def test_get_edge(self):
        self.aE(self.g.get_edge((self.id0, self.id1)), "01")
        self.aE(self.g.get_edge((self.id0, self.id2)), "02")
        self.aE(self.g.get_edge((self.id1, self.id2)), "12")
        self.aT(self.g.is_OK)
        self.aE(self.g.get_edge((self.id2, self.id1)), None)
        self.aF(self.g.is_OK)
    
    def test_update_edge(self):
        self.g.update_edge((self.id2, self.id1), new_value="21")
        self.aT(self.g.is_OK)
        self.g.update_edge((self.id2, FAKE_ID), new_value="Uhhhh")
        self.aF(self.g.is_OK)
        self.aE(self.g.get_edge((self.id2, self.id1)), "21")
        self.aT(self.g.is_OK)
    
    def test_remove_edge(self):
        self.g.remove_edge((self.id0, self.id1))
        self.aT(self.g.is_OK)
        self.g.remove_edge((self.id1, self.id2))
        self.aT(self.g.is_OK)
        self.g.remove_edge((self.id0, self.id2))
        self.aT(self.g.is_OK)
        self.g.remove_edge((self.id0, self.id2))
        self.aF(self.g.is_OK)
    
    def test_add_vertex(self):
        self.g.add_vertex(7)
        id3 = self.g.last_id
        self.aT(self.g.has_vert_id(id3))
        self.aE(self.g.get_vertex_value(id3), 7)
    
    def test_update_vertex(self):
        self.g.update_vertex(self.id2, 14)
        self.aT(self.g.has_vert_id(self.id2))
        self.aE(self.g.get_vertex_value(self.id2), 14)        
    
    def test_reject(self):
        #self.g.reject(set([self.id1, self.id0]))
        #self.aE(self.g.degree(self.id0), 1)
        #self.aE(self.g.degree(self.id1), 1)
        #self.aF(self.g.has_vert_id(self.id2))
        ...
        
    def test_remove_vertex(self):
        self.g.remove_vertex(self.id2)
        self.aF(self.g.has_vert_id(self.id2))
        self.g.remove_vertex(self.id1)
        self.g.remove_vertex(self.id0)
        self.aT(self.g.is_OK)
        self.aT(self.g.is_empty)
        self.g.remove_vertex(self.id0)
        self.aF(self.g.is_OK)
    
    def test_clear(self):
        self.g.clear()
        self.aT(self.g.is_empty)
        
        
class TestBigraph(TestCase):
    def setUp(self):
        self.bg1 = BiGraph()
        self.id_list = []
        verts_values = ["v" + str(i) for i in range(50)]
        for vv in verts_values:
            self.id_list.append(self.bg1.last_id)
            self.bg1.add_vertex(vv)
            
        # полилиния 1-4-3-8
        pline1 = [(1, 4), (3, 8), (4, 3)]
        # полилиния 2-5-7-9-6
        pline2 = [(2, 5), (7, 9), (5, 7), (9, 6)]        
        
        # контур 10-12-15-19-10
        contour1 =  [(10, 12), (15, 19), (12, 15), (19, 10)] 
        # контур 11-13-14-11
        contour2 =  [(11, 13), (13, 14), (14, 11)]         
        
        # отрезок 26-27
        segment1 = [(26, 27)]
        # отрезок 20-21
        segment2 = [(20, 21)]
        
        # произвольная топология на вершинах 30-35
        unknown1 = [(30, 31), (31, 32), (32, 33), (33, 34), (34, 35), (30, 32), (30, 33), (30, 34), (30, 35), (31, 33)]
        
        # произвольная топология на вершинах 36-39 (прямоугольник с диагоналями)
        unknown2 = [(36, 37), (37, 38), (38, 39), (39, 36), (37, 39)]
        
        # заполнение с автоматической генерацией значений
        for component in [pline1, pline2, contour1, contour2, segment1, segment2, unknown1, unknown2]:
            for beg, end in component:
                self.bg1.update_edge((self.id_list[beg], self.id_list[end]), "edge"+str(beg)+str(end))
                
    
    def test_bfs_all(self):
        bfs_result = self.bg1.bfs_all(lambda id_: True)
        self.assertEqual( len(list((filter(lambda a: len(a) > 1, bfs_result)))), 8)
        self.assertEqual( len(list((filter(lambda a: len(a) == 1, bfs_result)))), 20)
        
    def test_connectivity_components(self):
        components = self.bg1.cc
        self.assertEqual()

if __name__ == "__main__":
    main()