import pytest
from src.geomgraph import GeomGraph
from src.geom2d_base import Dim23, Point23, Point23Ext, EPSILON
from typing import Set

@pytest.fixture
def geom_graph():
    """Create a fresh GeomGraph instance for each test.
    
    This fixture ensures that each test starts with a clean state by creating
    a new GeomGraph instance with default 2D dimension.
    
    Returns:
        GeomGraph: A new instance of GeomGraph with 2D dimension
    """
    return GeomGraph(Dim23.D2)

def test_initial_state(geom_graph):
    """Test the initial state of a new geometric graph.
    
    Verifies that a newly created GeomGraph has the correct initial state:
    - Positive epsilon value for point comparison
    - Correct dimension (2D)
    - Zero last_id indicating no vertices
    - Empty vertex and edge collections
    - Empty ID set
    
    Args:
        geom_graph (GeomGraph): The graph instance to test
    """
    assert geom_graph.epsilon > 0
    assert geom_graph.dim == Dim23.D2
    assert geom_graph.last_id == 0
    assert len(geom_graph.all_vertices) == 0
    assert len(geom_graph.all_edges) == 0
    assert len(geom_graph.id_set) == 0

def test_add_vertex(geom_graph):
    """Test adding vertices with points to the graph.
    
    Verifies the vertex addition process:
    - Adding first vertex updates last_id and vertex count
    - Point existence check works correctly
    - Adding second vertex updates state appropriately
    
    Args:
        geom_graph (GeomGraph): The graph instance to test
    """
    point1 = Point23(1.0, 2.0)
    point2 = Point23(3.0, 4.0)
    
    # Add first vertex
    geom_graph.add_vertex(point1)
    assert geom_graph.last_id == 1
    assert len(geom_graph.all_vertices) == 1
    assert geom_graph.has_point(point1)
    assert not geom_graph.has_point(point2)
    
    # Add second vertex
    geom_graph.add_vertex(point2)
    assert geom_graph.last_id == 2
    assert len(geom_graph.all_vertices) == 2
    assert geom_graph.has_point(point2)

def test_find_point(geom_graph):
    """Test finding points in the graph.
    
    Verifies point lookup functionality:
    - Finding an existing point returns correct ID
    - Looking up non-existent point raises exception
    - Precondition violation is handled correctly
    
    Args:
        geom_graph (GeomGraph): The graph instance to test
    """
    point = Point23(1.0, 2.0)
    geom_graph.add_vertex(point)
    
    # Find existing point
    point_id = geom_graph.find_point(point)
    assert point_id == 1
    
    # Try to find non-existent point
    non_existent_point = Point23(3.0, 4.0)
    with pytest.raises(Exception):  # Precondition violation
        geom_graph.find_point(non_existent_point)

def test_add_edge(geom_graph):
    """Test adding edges between vertices.
    
    Verifies edge creation functionality:
    - Adding edge between existing vertices
    - Edge is correctly added to edge set
    - Edge count is updated
    
    Args:
        geom_graph (GeomGraph): The graph instance to test
    """
    point1 = Point23(1.0, 2.0)
    point2 = Point23(3.0, 4.0)
    
    geom_graph.add_vertex(point1)
    geom_graph.add_vertex(point2)
    
    # Add edge
    geom_graph.add_edge(1, 2, "test_value")
    assert len(geom_graph.all_edges) == 1
    assert (1, 2) in geom_graph.all_edges

def test_degree(geom_graph):
    """Test calculating vertex degree.
    
    Verifies degree calculation for vertices:
    - Degree of source vertex with multiple edges
    - Degree of target vertices
    - Degree reflects number of connected edges
    
    Args:
        geom_graph (GeomGraph): The graph instance to test
    """
    point1 = Point23(1.0, 2.0)
    point2 = Point23(3.0, 4.0)
    point3 = Point23(5.0, 6.0)
    
    geom_graph.add_vertex(point1)
    geom_graph.add_vertex(point2)
    geom_graph.add_vertex(point3)
    
    # Add edges
    geom_graph.add_edge(1, 2, "edge1")
    geom_graph.add_edge(1, 3, "edge2")
    
    assert geom_graph.degree(1) == 2
    assert geom_graph.degree(2) == 1
    assert geom_graph.degree(3) == 1

def test_remove_vertex(geom_graph):
    """Test removing vertices from the graph.
    
    Verifies vertex removal functionality:
    - Removing existing vertex updates state
    - Associated edges are removed
    - Point existence check reflects removal
    - Removing non-existent vertex raises exception
    
    Args:
        geom_graph (GeomGraph): The graph instance to test
    """
    point1 = Point23(1.0, 2.0)
    point2 = Point23(3.0, 4.0)
    
    geom_graph.add_vertex(point1)
    geom_graph.add_vertex(point2)
    geom_graph.add_edge(1, 2, "test_edge")
    
    # Remove vertex
    geom_graph.remove(1)
    assert len(geom_graph.all_vertices) == 1
    assert not geom_graph.has_point(point1)
    assert len(geom_graph.all_edges) == 0
    
    # Try to remove non-existent vertex
    with pytest.raises(Exception):  # Precondition violation
        geom_graph.remove(1)

def test_reject(geom_graph):
    """Test removing multiple vertices from the graph.
    
    Verifies bulk vertex removal functionality:
    - Removing set of vertices updates state
    - Associated edges are removed
    - Point existence checks reflect removals
    - Remaining vertices are preserved
    
    Args:
        geom_graph (GeomGraph): The graph instance to test
    """
    points = [Point23(i, i) for i in range(1, 4)]
    for point in points:
        geom_graph.add_vertex(point)
    
    # Add some edges
    geom_graph.add_edge(1, 2, "edge1")
    geom_graph.add_edge(2, 3, "edge2")
    
    # Remove vertices 1 and 2
    geom_graph.reject({1, 2})
    assert len(geom_graph.all_vertices) == 1
    assert len(geom_graph.all_edges) == 0
    assert geom_graph.has_point(points[2])
    assert not geom_graph.has_point(points[0])
    assert not geom_graph.has_point(points[1])

def test_subgraph(geom_graph):
    """Test creating a subgraph from the graph.
    
    Verifies subgraph creation functionality:
    - Subgraph contains only specified vertices
    - Associated edges are preserved
    - Point existence checks reflect subgraph state
    - Original graph remains unchanged
    
    Args:
        geom_graph (GeomGraph): The graph instance to test
    """
    points = [Point23(i, i) for i in range(1, 4)]
    for point in points:
        geom_graph.add_vertex(point)
    
    # Add edges
    geom_graph.add_edge(1, 2, "edge1")
    geom_graph.add_edge(2, 3, "edge2")
    
    # Create subgraph with vertices 1 and 2
    subgraph = geom_graph.subgraph({1, 2})
    assert len(subgraph.all_vertices) == 2
    assert len(subgraph.all_edges) == 1
    assert subgraph.has_point(points[0])
    assert subgraph.has_point(points[1])
    assert not subgraph.has_point(points[2])

def test_get_vertex(geom_graph):
    """Test getting vertex information from the graph.
    
    Verifies vertex information retrieval:
    - Getting existing vertex returns correct data
    - Point and ID information is accurate
    - Getting non-existent vertex raises exception
    
    Args:
        geom_graph (GeomGraph): The graph instance to test
    """
    point = Point23(1.0, 2.0)
    geom_graph.add_vertex(point)
    
    # Get existing vertex
    vertex = geom_graph.get(1)
    assert vertex.point == point
    assert vertex.ext == 1
    
    # Try to get non-existent vertex
    with pytest.raises(Exception):  # Precondition violation
        geom_graph.get(2)

def test_all_vertices_property(geom_graph):
    """Test the all_vertices property of the graph.
    
    Verifies vertex collection functionality:
    - Property returns all vertices
    - Points and IDs are correctly associated
    - Order of vertices is maintained
    
    Args:
        geom_graph (GeomGraph): The graph instance to test
    """
    points = [Point23(i, i) for i in range(1, 4)]
    for point in points:
        geom_graph.add_vertex(point)
    
    vertices = geom_graph.all_vertices
    assert len(vertices) == 3
    assert all(v.point == points[i] for i, v in enumerate(vertices))
    assert all(v.ext == i + 1 for i, v in enumerate(vertices))

def test_all_edges_property(geom_graph):
    """Test the all_edges property of the graph.
    
    Verifies edge collection functionality:
    - Property returns all edges
    - Edge IDs are correctly represented
    - Edge count is accurate
    
    Args:
        geom_graph (GeomGraph): The graph instance to test
    """
    points = [Point23(i, i) for i in range(1, 4)]
    for point in points:
        geom_graph.add_vertex(point)
    
    # Add edges
    geom_graph.add_edge(1, 2, "edge1")
    geom_graph.add_edge(2, 3, "edge2")
    
    edges = geom_graph.all_edges
    assert len(edges) == 2
    assert (1, 2) in edges
    assert (2, 3) in edges

def test_id_set_property(geom_graph):
    """Test the id_set property of the graph.
    
    Verifies vertex ID collection functionality:
    - Property returns all vertex IDs
    - IDs are unique and sequential
    - Set contains correct number of IDs
    
    Args:
        geom_graph (GeomGraph): The graph instance to test
    """
    points = [Point23(i, i) for i in range(1, 4)]
    for point in points:
        geom_graph.add_vertex(point)
    
    id_set = geom_graph.id_set
    assert len(id_set) == 3
    assert id_set == {1, 2, 3} 