import unittest
from hypothesis import given, strategies as st, assume
from points1 import * 

@st.composite
def draw_point2(draw):
    x = draw(st.floats(min_value=-1e7, max_value=1e7))
    y = draw(st.floats(min_value = -1e7, max_value=1e7))
    return (x, y)

FLOAT_XY = st.floats(min_value=-1e7, max_value=1e7)
POINT2 = st.builds(Point2, FLOAT_XY, FLOAT_XY)
FLOAT_EPS = st.floats(min_value=1e-7, max_value=1)

# пробуем три стратегии
class TestPointsDistance(unittest.TestCase):
    @given(point1 = draw_point2(), point2 = draw_point2(), eps = FLOAT_EPS)
    def test_dist2(self, point1 , point2, eps):
        p1 = StrangePoints(eps, 2)
        p1.dist(point1, point2)
    
    @given(point1 = POINT2, point2 = POINT2, eps = FLOAT_EPS)
    def test_dist3(self, point1 , point2, eps):
        p1 = StrangePoints(eps, 2)
        p1.dist(point1, point2)    
    
    @given(point1 = st.from_type(Point23), point2 = st.from_type(Point23), eps = FLOAT_EPS)
    def test_dist_failed(self, point1, point2, eps):
        assume(len(point1) == 2 and len(point2) == 2)
        p1 = StrangePoints(eps, 2)
        p1.dist(point1, point2)
        
    @given(x=st.floats(min_value = -1e7, max_value=1e7), eps = st.floats(min_value = 1e-8, max_value= 1.0))
    def test_approx(self, x, eps):
        p1 = StrangePoints(eps, 2)
        p1._approx_x(x)
        
    @given(point_list = st.lists(st.from_type(Point2)))
    def test_add_point(self):
        pass


if __name__ == "__main__":
    unittest.main()