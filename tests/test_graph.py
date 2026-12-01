import pytest
from src.graph import DiGraph, BiGraph, CCTopo

@pytest.fixture
def digraph():
    """Create a fresh DiGraph instance for each test."""
    return DiGraph[int]()

@pytest.fixture
def bigraph():
    """Create a fresh BiGraph instance for each test."""
    return BiGraph[int]()

def test_initial_state(digraph):
    """Test the initial state of a new graph."""
    assert digraph.is_empty
    assert digraph.last_id == 0
    assert digraph.vertices_id_set == set()
    assert digraph.edges_id_set == set()
    assert digraph.vertices_values == []
    assert digraph.edges_values == []

def test_add_vertex(digraph):
    """Test adding vertices to the graph."""
    digraph.add_vertex(5)
    assert digraph.last_id == 1
    assert digraph.vertices_id_set == {1}
    assert digraph.vertices_values == [5]
    
    digraph.add_vertex(10)
    assert digraph.last_id == 2
    assert digraph.vertices_id_set == {1, 2}
    assert digraph.vertices_values == [5, 10]

def test_has_vert_id(digraph):
    """Test vertex existence checking."""
    digraph.add_vertex(5)
    assert digraph.has_vert_id(1)
    assert not digraph.has_vert_id(2)

def test_get_vertex_value(digraph):
    """Test retrieving vertex values."""
    digraph.add_vertex(5)
    assert digraph.get_vertex_value(1) == 5
    
    with pytest.raises(Exception):  # Precondition violation
        digraph.get_vertex_value(2)

def test_update_vertex(digraph):
    """Test updating vertex values."""
    digraph.add_vertex(5)
    digraph.update_vertex(1, 10)
    assert digraph.get_vertex_value(1) == 10
    
    with pytest.raises(Exception):  # Precondition violation
        digraph.update_vertex(2, 10)

def test_remove_vertex(digraph):
    """Test removing vertices."""
    digraph.add_vertex(5)
    digraph.add_vertex(10)
    digraph.remove_vertex(1)
    assert digraph.vertices_id_set == {2}
    assert digraph.vertices_values == [10]
    
    with pytest.raises(Exception):  # Precondition violation
        digraph.remove_vertex(1)

def test_add_and_remove_edge(digraph):
    """Test adding and removing edges."""
    digraph.add_vertex(5)
    digraph.add_vertex(10)
    
    # Add edge
    digraph.update_edge((1, 2), 100)
    assert digraph.edges_id_set == {(1, 2)}
    assert digraph.edges_values == [100]
    
    # Remove edge
    digraph.remove_edge((1, 2))
    assert digraph.edges_id_set == set()
    assert digraph.edges_values == []
    
    with pytest.raises(Exception):  # Precondition violation
        digraph.remove_edge((1, 2))

def test_get_edge(digraph):
    """Test retrieving edge values."""
    digraph.add_vertex(5)
    digraph.add_vertex(10)
    digraph.update_edge((1, 2), 100)
    
    assert digraph.get_edge((1, 2)) == 100
    
    with pytest.raises(Exception):  # Precondition violation
        digraph.get_edge((2, 1))

def test_get_in_out_verts(digraph):
    """Test getting incoming and outgoing vertices."""
    digraph.add_vertex(5)  # 1
    digraph.add_vertex(10)  # 2
    digraph.add_vertex(15)  # 3
    
    digraph.update_edge((1, 2), 100)
    digraph.update_edge((3, 2), 200)
    
    assert digraph.get_in_verts(2) == {1, 3}
    assert digraph.get_out_verts(1) == {2}
    assert digraph.get_out_verts(3) == {2}
    
    with pytest.raises(Exception):  # Precondition violation
        digraph.get_in_verts(4)

def test_get_neighbours(digraph):
    """Test getting all neighboring vertices."""
    digraph.add_vertex(5)  # 1
    digraph.add_vertex(10)  # 2
    digraph.add_vertex(15)  # 3
    
    digraph.update_edge((1, 2), 100)
    digraph.update_edge((2, 3), 200)
    
    assert digraph.get_neighbours(2) == {1, 3}
    
    with pytest.raises(Exception):  # Precondition violation
        digraph.get_neighbours(4)

def test_degree(digraph):
    """Test calculating vertex degree."""
    digraph.add_vertex(5)  # 1
    digraph.add_vertex(10)  # 2
    digraph.add_vertex(15)  # 3
    
    digraph.update_edge((1, 2), 100)
    digraph.update_edge((2, 3), 200)
    digraph.update_edge((3, 2), 300)
    
    assert digraph.degree(2) == 3  # 1 in, 2 out
    
    with pytest.raises(Exception):  # Precondition violation
        digraph.degree(4)

def test_clear(digraph):
    """Test clearing the graph."""
    digraph.add_vertex(5)
    digraph.add_vertex(10)
    digraph.update_edge((1, 2), 100)
    
    digraph.clear()
    assert digraph.is_empty
    assert digraph.last_id == 0
    assert digraph.vertices_id_set == set()
    assert digraph.edges_id_set == set()

def test_edge_symmetry(bigraph):
    """Test that edges are treated as bidirectional."""
    bigraph.add_vertex(5)  # 1
    bigraph.add_vertex(10)  # 2
    
    bigraph.update_edge((1, 2), 100)
    assert bigraph.has_edge_id((2, 1))
    assert bigraph.get_edge((2, 1)) == 100

def test_dfs_base(bigraph):
    """Test depth-first search."""
    bigraph.add_vertex(5)  # 1
    bigraph.add_vertex(10)  # 2
    bigraph.add_vertex(15)  # 3
    
    bigraph.update_edge((1, 2), 100)
    bigraph.update_edge((2, 3), 200)
    
    visited = []
    def walk_action(vert_id):
        visited.append(vert_id)
        return True
    
    bigraph.dfs_base(walk_action)
    assert set(visited) == {1, 2, 3}

def test_bfs_all(bigraph):
    """Test breadth-first search on all components."""
    bigraph.add_vertex(5)  # 1
    bigraph.add_vertex(10)  # 2
    bigraph.add_vertex(15)  # 3
    bigraph.add_vertex(20)  # 4
    
    bigraph.update_edge((1, 2), 100)
    bigraph.update_edge((2, 3), 200)
    
    visited = []
    def walk_action(vert_id):
        visited.append(vert_id)
        return True
    
    bigraph.bfs_all(walk_action)
    assert len(visited) == 4

def test_connected_components(bigraph):
    """Test finding connected components."""
    bigraph.add_vertex(5)  # 1
    bigraph.add_vertex(10)  # 2
    bigraph.add_vertex(15)  # 3
    bigraph.add_vertex(20)  # 4
    
    bigraph.update_edge((1, 2), 100)
    bigraph.update_edge((3, 4), 200)
    
    components = bigraph.cc
    assert len(components) == 2
    assert len(components[0].vertices_id_set) == 2
    assert len(components[1].vertices_id_set) == 2

def test_topology(bigraph):
    """Test topology detection."""
    # Empty graph
    assert bigraph.topology() == CCTopo.EMPTY
    
    # Point
    bigraph.add_vertex(5)
    assert bigraph.topology() == CCTopo.POINT
    
    # Segment
    bigraph.add_vertex(10)
    bigraph.update_edge((1, 2), 100)
    assert bigraph.topology() == CCTopo.SEGMENT
    
    # Contour
    bigraph.add_vertex(15)
    bigraph.add_vertex(20)
    bigraph.update_edge((2, 3), 200)
    bigraph.update_edge((3, 4), 300)
    bigraph.update_edge((4, 1), 400)
    assert bigraph.topology() == CCTopo.CONTOUR
