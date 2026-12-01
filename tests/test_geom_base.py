from unittest import TestCase, main
from geom2d_base import * 
from math import pi, atan

class TestGeomBase(TestCase):
    def test_neg(self):
        self.assertAlmostEqual(neg((1, 2, 3, 4, 5)), (-1, -2, -3, -4, -5))
        
    def test_sub(self):
        self.assertAlmostEqual(sub((1, 2, 3, 4, 5), (5, 4, 3, 2, 1)), (-4, -2, 0, 2, 4))
        
    def test_add(self):
        self.assertEqual(add((1, 2, 3, 4, 5), (5, 4, 3, 2, 1)), (6, 6, 6, 6, 6))    
    
    def test_skew(self):
        self.assertAlmostEqual(skew((1, 1), (-1, 1)), 2)
        self.assertAlmostEqual(skew((1, -1), (1, 1)), 2)
        self.assertAlmostEqual(skew((1, 1), (1, -1)), -2)
    
    def test_dot(self):
        self.assertAlmostEqual(dot((1, 1), (-1, 1)), 0)                        
        self.assertAlmostEqual(dot((1, 1), (1, 1)), 2)
        
    def test_sign_eps(self):
        self.assertEqual(sign_eps(5), 1)
        self.assertEqual(sign_eps(-5), -1)
        self.assertEqual(sign_eps(0), 0)
        # нетривиальные случаи
        self.assertEqual(sign_eps(0.000001), 0)
        self.assertEqual(sign_eps(0.01), 1)
    
    def test_matrix_2_to_3(self):
        self.assertEqual(matrix_2_to_3(((1, 2), (3, 4)), (5, 6)), ((1, 2, 5), (3, 4, 6), (0, 0, 1)))
     
    def rotation_matrix2(self):
        self.assertAlmostEquals(rotation_matrix2(pi / 4), ((sqrt(2)/2, -sqrt(2)/2), (sqrt(2)/2, sqrt(2)/2)))
        self.assertAlmostEquals(rotation_matrix2(pi / 3), ((sqrt(3)/2, -0.5), (0.5, sqrt(3)/2)))
        
    def test_length_v2(self):
        self.assertAlmostEqual(length_v2((1, 1)), 2)
        
    def test_length_v(self):
        self.assertAlmostEqual(length_v((1, 1)), sqrt(2))
        
    def test_distance_pp(self):
        self.assertAlmostEqual(distance_pp((1, 1), (2, 2)), sqrt(2))
        
    def test_distance_pp2(self):
        self.assertAlmostEqual(distance_pp2((1, 1), (2, 2)), 2)
        
    def test_mul(self):
        self.assertAlmostEqual(mul((1, 2, 3, 4, 5) , 2), (2, 4, 6, 8, 10))
        
    def test_dim_m(self):
        self.assertEqual(dim_m(((1, 2, 3), (4, 5, 6), (7, 8, 9))), 3)
        self.assertEqual(dim_m(((1, 1), (2, 2))), 2)
    
    def test_dim_v(self):
        self.assertEqual(dim_v((1, 2, 3, 4, 5)), 5)
        
    def test_dot_mv(self):
        self.assertEqual(dot_mv(((1, 2), (3, 4)), (5, 6)), (17, 39))
        
    def test_transform2(self):
        self.assertEqual(transform2((1, 2), matrix_2_to_3(rotation_matrix2(atan(0.5)), (3, 4))), (3, 4+sqrt(5)))
        self.assertEqual(transform2((1, 1), matrix_2_to_3(rotation_matrix2(pi/4), (3, 4) )), (3, 4+sqrt(2)))
    
    def test_scale2(self):
        a =  scale2((2, 3), (1, 1), 4)
        self.assertEqual(a, (5, 9))
    
    def test_angle_by_sincos(self):
        self.assertAlmostEqual(angle_by_sincos(0.5, -sqrt(3)/2), 5*pi/6)
        self.assertAlmostEqual(angle_by_sincos(-0.5, -sqrt(3)/2), -5*pi/6)
        
    def test_angle_between_vectors(self):
        self.assertAlmostEqual(angle_bw_vectors((0, 1), (1, 0)), -pi/2)
        self.assertAlmostEqual(angle_bw_vectors( (1, 0), (0, 1)), pi/2)
        
    def test_angle_between_lines(self):
        self.assertAlmostEqual(angle_bw_lines(Line2(p=(1, 2), v = (3, 4)), Line2(p=(-5, -10), v = (-4, 3) )), pi/2)
        self.assertAlmostEqual(angle_bw_lines(Line2(p=(1, 2), v = (3, 4)), Line2(p=(-5, -10), v = (4, -3) )), -pi/2)
        self.assertAlmostEqual(angle_bw_lines(Line2(p=(1, 2), v = (1, 0)), Line2(p=(-5, -10), v = (1, 1) )), pi/4)
    
    def test_angle_by_3points(self):
        self.assertEqual(angle_by_3points((1, 1), (0, 0), (1, -1)), -pi/2)
        self.assertEqual(angle_by_3points((1, -2), (0, 0), (2, 1)), pi/2)
        self.assertAlmostEqual(angle_by_3points((2, 2), (0, 0), (7, 0)), -pi/4)
        
    def test_left_turn_predicate(self):
        self.assertEqual(ltp((0, 0), (5, 5), (10, 10)), 0)
        self.assertEqual(ltp((0, 0), (5, 6), (10, 10)), 1)
        self.assertEqual(ltp((0, 0), (5, 14), (10, 10)), 1)
        
    
    def test_is_collinear_3p(self):
        self.assertTrue(are_collinear_3p((0, 0), (5, 5), (10, 10)), 0)
        self.assertFalse(are_collinear_3p((0, 0), (5, 6), (10, 10)), 0)
    
    def test_is_collinear_vv2(self):
        self.assertEqual(is_collinear_vv2((1, 1), (2, 2)), True)
        self.assertEqual(is_collinear_vv2((1, 1), (2, 3)), False)
        
    def test_move_pline(self):
        self.assertEqual(move_pline([(1, 2), (3, 4), (5, 6), (7, 8)], (9, 10)), [(10, 12), (12, 14), (14, 16), (16, 18)])
        
    def test_rotate_point2(self):
        self.assertAlmostEqual(length_v(sub(rotate_point2((1, 0), (1, 1), pi), (1, 2))), 0)

    def test_rotate_pline(self):
        pline2 = [(0, 0), (2, 0), (2, 2), (0, 2)]
        rotated2 =  rotate_pline2(pline2, (1, 1), pi/2)
        rotated_check = [(2, 0), (2, 2), (0, 2), (0, 0)]
        
        self.assertAlmostEqual( all(length_v(sub(a, b)) for a, b in zip(rotated2, rotated_check)), 0)
        
    def test_rotate_line(self):
        a = Line2(p=(1, 2), v=(3, 4))
        rot_a = rotate_line2(a, pi/2)
        ok = Line2(p=(1, 2), v=(-4, 3))
        self.assertAlmostEqual(distance_pp(rot_a.p, ok.p), 0)
        self.assertAlmostEqual(distance_pp(rot_a.v, ok.v), 0)
        
    def test_get_point_in_line2(self):
        line2 = Line2(p=(1, 2), v=(3, 4))
        self.assertAlmostEqual(distance_pp(second_point_in_line2(line2), (4, 6)), 0)
        
        
    def test_is_point_in_line2(self):
        line2 = Line2(p=(1, 2), v=(3, 4))
        self.assertEqual(line2.p, (1, 2))
        self.assertEqual(is_point_in_line2( (2.5, 4), line2), True)
        self.assertEqual(is_point_in_line2((7, 10), line2), True)
        self.assertEqual(is_point_in_line2((5, 5), line2), False)
        
    def test_are_lines2_equal(self):
        self.assertTrue(are_lines2_equal(Line2(p = (1, 2), v = (3, 4)), Line2(p = (4, 6), v = (6, 8))))
        self.assertFalse(are_lines2_equal(Line2(p = (1, 2), v = (3, 4)), Line2(p = (4, 5), v = (6, 8))))
    
    def test_is_zero_vector(self):
        self.assertTrue(is_zero_vector((0, 0)))
        self.assertFalse(is_zero_vector((1, 0)))
        
    def test_t_by_point2(self):
        # точка на прямой
        self.assertAlmostEqual(t_by_point2(Line2(p = (1, 2), v = (3, 4)), (7, 10)), 2)
        # точка на перпендикулярной прямой
        self.assertAlmostEqual(t_by_point2(Line2(p = (1, 2), v = (3, 4)), (3, 13)), 2)
        # просто пример
        self.assertAlmostEqual(t_by_point2(Line2(p = (0, 0), v = (3, 3)), (6, 0)), 1)
        
    def test_point2_by_t(self):
        line2 = Line2(p=(1, 2), v=(3, 4))
        self.assertAlmostEqual(point2_by_t(line2, 1), (4, 6))
        self.assertAlmostEqual(point2_by_t(line2, 2), (7, 10))
        self.assertAlmostEqual(point2_by_t(line2, 0), (1, 2))
        self.assertAlmostEqual(point2_by_t(line2, -1), (-2, -2))
    
    def test_are_lines2_collinear(self):
        a = Line2(p = (1, 2), v = (3, 4))
        b = Line2(p = (-2, -2), v = (6, 8))
        c = Line2(p = (-2, -2), v = (6, 9))
        self.assertTrue(are_lines2_collinear(a, b))
        self.assertFalse(are_lines2_collinear(a, c))
        
    def test_rot_vec_90(self):
        self.assertEqual(rot_vec_90((1, 0)), (0, 1))
        self.assertEqual(rot_vec_90((0, 1)), (-1, 0))
        self.assertEqual(rot_vec_90((3, 4)), (-4, 3))
        
    def test_rot_line_90(self):
        a = Line2(p = (1, 2), v = (3, 4))
        rot_a = rot_line_90(a)
        ok = Line2(p = (1, 2), v = (-4, 3))
        self.assertEqual(rot_a, ok)
        self.assertAlmostEqual(angle_bw_lines(a, rot_a), pi/2)
        
    def test_LTP_line_point2(self):
        a = Line2(p = (1, 2), v = (3, 4))
        p = (2.5, 4)
        p1 = (2, 4)
        p2 = (2, 8)
        p3 = (1, 0)
        self.assertAlmostEqual(LTP_line_point2(a, p), 0)
        self.assertAlmostEqual(LTP_line_point2(a, p1), -1)
        self.assertAlmostEqual(LTP_line_point2(a, p2), -1)
        self.assertAlmostEqual(LTP_line_point2(a, p3), 1)
    
    def test_kramer2(self):
        A = ((1, 2), (3, 4))
        b = (5, 6)
        status, vec = kramer2(A, b)
        self.assertEqual(status, Status.OK)
        self.assertEqual(vec, (-4, 4.5))
        A = ((1, 2), (2, 4))
        b = (5, 6)
        status, vec = kramer2(A, b)
        self.assertEqual(status, Status.ERR)
        A = ((1, 2), (2, 4))
        b = (5, 10)
        status, vec = kramer2(A, b)
        self.assertEqual(status, Status.ERR)
    
    def test_ll2_intersect(self):
        # совпадающие
        line1 = Line2(p=(1, 2), v = (3, 4))
        line2 = Line2(p=(1, 2), v = (3, 4))
        intersection = ll2_intersect(line1, line2)
        self.assertEqual(intersection, line1)
        # параллельные
        line2 = Line2(p=(3, 2), v = (3, 4))
        intersection = ll2_intersect(line1, line2)
        self.assertEqual(intersection, None)
        # пересечение очевидное
        line1 = Line2(p=(0, 0), v = (1, 1))
        line2 = Line2(p=(0, 0), v = (4, -4))
        intersection = ll2_intersect(line1, line2)        
        self.assertEqual(intersection, (0, 0))
        # пересечение чуть менее очевидное
        line1 = Line2(p=(0, 0), v = (1, 1))
        line2 = Line2(p=(0, 2), v = (4, -4))
        intersection = ll2_intersect(line1, line2)        
        self.assertEqual(intersection, (1, 1))
        # пересечение обычное
        line1 = Line2(p=(1, 2), v = (2, -1))
        line2 = Line2(p=(1, 0.75), v = (4, -3))
        intersection = ll2_intersect(line1, line2)        
        self.assertEqual(intersection, (-4, 4.5))
        
    def test_ls2_intersect(self):
        # совпадающие
        line = Line2(p=(1, 2), v = (6, 8))
        seg = Segment2(p=(1, 2), v = (3, 4))
        intersection = ls2_intersect(line, seg)
        self.assertEqual(intersection, seg)
        # параллельные
        line = Line2(p=(1, 2), v = (6, 8))
        seg = Segment2(p=(3, 2), v = (3, 4))
        intersection = ls2_intersect(line, seg)
        self.assertEqual(intersection, None)
        # пересечение чуть менее очевидное
        line1 = Line2(p=(0, 0), v = (1, 1))
        seg = Segment2(p=(0, 2), v = (4, -4))
        intersection = ls2_intersect(line1, seg)        
        self.assertEqual(intersection, (1, 1))
        # недолет чуть менее очевидное
        line1 = Line2(p=(0, 0), v = (1, 1))
        seg = Segment2(p=(0, 2), v = (0.4, -0.4))
        intersection = ls2_intersect(line1, seg)        
        self.assertEqual(intersection, None)
        # пересечение обычное
        line1 = Line2(p=(1, 2), v = (2, -1))
        seg = Segment2(p=(1, 0.75), v = (-40, 30))
        intersection = ls2_intersect(line1, seg)        
        self.assertEqual(intersection, (-4, 4.5))
        # недолет
        line1 = Line2(p=(1, 2), v = (2, -1))
        seg = Segment2(p=(1, 0.75), v = (40, -30))
        intersection = ls2_intersect(line1, seg)        
        self.assertEqual(intersection, None)
    
    def test_normalize_v2(self):
        vec = (3, 4)
        status, normalized_vec = normalize_v2(vec)
        self.assertTrue(is_zero_vector(sub(normalized_vec, (0.6, 0.8))))
        self.assertEqual(status, Status.OK)
        
        vec = (0, 0)
        status, normalized_vec = normalize_v2(vec)
        self.assertEqual(status, Status.ERR)
        
    def test_dist_point_line2(self):
        # вырожденный случай
        line2 = Line2(p = (1, 1), v = (0, 0))
        status, dist = signed_dist_point_line2((1, 1), line2)
        self.assertEqual(status, Status.ERR)
        
        # нормальный случай
        line2 = Line2(p = (1, 1), v = (3, 4))
        status, dist = signed_dist_point_line2((4, 1), line2)
        self.assertEqual(status, Status.OK)
        self.assertAlmostEqual(dist, -2.4)
    
    def test_move_line(self):
        a = Line2(p=(1, 2), v= (3, 4))
        b = move_line(a, (5, 6))
        self.assertEqual(b, Line2(p=(6, 8), v = (3, 4)))
        
    def test_project_point_line(self):
        line = Line2(p =(0, 2), v = (2, -2))
        p = (0, 0)
        self.assertAlmostEqual(distance_pp(projection_line2_point2(line, p), (1, 1)), 0)
        line = Line2(p =(3, -1), v = (1, -2))
        p = (0, 0)
        self.assertAlmostEqual(distance_pp(projection_line2_point2(line, p), (2, 1)), 0)
        
  
if __name__ == "__main__":
    main()