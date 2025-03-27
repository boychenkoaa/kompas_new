# test graph

from unittest import TestCase, main
from graph import * 


g = DiGraph()
g.add_vertex(4)
id0 = g.last_id
g.add_vertex(5)
id1 = g.last_id
g.add_vertex(6)
id2 = g.last_id
g.update_edge((id0, id1), "01")
g.update_edge((id1, id2), "12")
g.update_edge((id0, id2), "02")


class TestDiGraph(TestCase):

    def test_is_empty(self):
        g = DiGraph()
        self.assertTrue(g.is_empty)
    
    def test_has_vertex(self):
        g = DiGraph()
        self.assertFalse(g.has_vert_id(4))
    
    def test_add_vertex(self):
        g = DiGraph()
        g.add_vertex(4)
        self.assertEqual(g.vertices_values, [4])
        g.add_vertex(5)
        self.assertEqual(g.vertices_values, [4, 5])
        g.add_vertex(4)
        self.assertEqual(g.vertices_values, [4, 5, 4])
    
    def test_get_vertex(self):
        g = DiGraph()
        g.add_vertex(4)
        id0 = g.last_id
        g.add_vertex(5)
        id1 = g.last_id
        self.assertEqual(g.get_vertex_value(id0), 4)
        self.assertEqual(g.get_vertex_value(id1), 5)
        self.assertTrue(g.has_vert_id(id0))
        self.assertTrue(g.has_vert_id(id1))
        self.assertFalse(g.has_vert_id(id1+id0))
        
    def test_update_edge(self):
        self.assertEqual(Status.OK, Status.OK)
        g = DiGraph()
        g.add_vertex(4)
        id0 = g.last_id
        g.add_vertex(5)
        id1 = g.last_id
        g.add_vertex(6)
        id2 = g.last_id
        g.update_edge((id0, id1), 111)
        self.assertEqual(g.status, Status.OK)
        g.update_edge((id1, id2), 222)
        self.assertEqual(g.status, Status.OK)
        
        id_not_exist = -1
        g.update_edge((id1, id_not_exist), 333)
        self.assertEqual(g.status, Status.ERR)
        g.update_edge((id1, id2), 444)
        self.assertEqual(g.status, Status.OK)

    def test_get_in_out_neigbours(self):
        g = DiGraph()
        g.add_vertex(4)
        id0 = g.last_id
        g.add_vertex(5)
        id1 = g.last_id
        g.add_vertex(6)
        id2 = g.last_id
        g.update_edge((id0, id1), "10")
        g.update_edge((id1, id2), "12")
        g.update_edge((id0, id2), "02")
        self.assertEqual(g.get_out_verts(id0), {id1, id2})
        self.assertEqual(g.get_out_verts(id1), {id2})
        self.assertEqual(g.get_in_verts(id1), {id0})
        self.assertEqual(g.get_in_verts(id2), {id0, id1})
        self.assertEqual(g.get_neighbours(id0), {id1, id2})
        self.assertEqual(g.get_neighbours(id1), {id0, id2})
        self.assertEqual(g.get_neighbours(id2), {id1, id0})
     
    def test_degree(self):
        g = DiGraph()
        g.add_vertex(4)
        id0 = g.last_id
        g.add_vertex(5)
        id1 = g.last_id
        g.add_vertex(6)
        id2 = g.last_id
        g.update_edge((id0, id1), "10")
        g.update_edge((id1, id2), "12")
        g.update_edge((id0, id2), "02")        
        self.assertEqual(g.degree(id0), 2)
        deg = g.degree(-1)
        self.assertEqual(g.status, Status.ERR)
        

    def test_get_edge(self):
        g = DiGraph()
        g.add_vertex(4)
        id0 = g.last_id
        g.add_vertex(5)
        id1 = g.last_id
        g.add_vertex(6)
        id2 = g.last_id
        g.update_edge((id0, id1), "01")
        g.update_edge((id1, id2), "12")
        g.update_edge((id0, id2), "02")        
        self.assertEqual(g.get_edge((id0, id1)),"01")
        self.assertEqual(g.status, Status.OK)
        self.assertEqual(g.get_edge((id0, -1)),None)
        self.assertEqual(g.status, Status.ERR)

    def test_remove_edge(self):
        g1 = deepcopy(g)
        self.assertEqual(g1.get_edge((id0, id1)),"01")
        self.assertEqual(g1.status, Status.OK)
        g1.remove_edge((id0, id1))
        self.assertEqual(g1.status, Status.OK)
        g1.remove_edge((id0, id1))
        self.assertEqual(g1.status, Status.ERR)

    def test_update_vertex(self):
        g2 = DiGraph()
        g2.add_vertex(4)
        id0 = g2.last_id
        g2.add_vertex(5)
        id1 = g2.last_id
        g2.add_vertex(6)
        id2 = g2.last_id
        g2.update_edge((id0, id1), "01")
        g2.update_edge((id1, id2), "12")
        g2.update_edge((id0, id2), "02")        
        g2.update_vertex(id0, "a")
        self.assertEqual(g2.get_vertex_value(id0), "a")
        self.assertEqual(g2.status, Status.OK)
        g2.update_vertex(-1, "bad")
        self.assertEqual(g2.status, Status.ERR)

    def test_reject(self):
        ...
        
    def test_remove_vertex(self):
        ...

    def test_clear(self):
        ...
        

        
        
if __name__ == "__main__":
    main()