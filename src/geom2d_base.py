from math import sin, cos, asin, acos
from enum import Enum
from typing import NamedTuple
from functools import reduce
from base_types import *


Point2 = tuple[float, float]
Point3 = tuple[float, float, float] 
Point23_int = tuple[int, int] | tuple[int, int, int]
Vector2 = Point2
Vector3 = Point3
Vector = list[float]
Point = Vector
Pline2 = list[Point2]
Ray2 = NamedTuple("Ray2", [("p", Point2), ("v", Vector2)])
Line2 = Ray2
Segment2 = Ray2
Matrix2 = tuple[Vector2, Vector2]
Pline3 = list[Point3]
Ray3 = NamedTuple("Ray3", [("p", Point2), ("v", Vector3)])
Line3 = Ray3
Matrix3 = tuple[Vector3, Vector3, Vector3]

Point23 =  Point2 | Point3 
Vector23 = Point23
Pline23 = Pline2 | Pline3
Matrix23 = Matrix2 | Matrix3
Contour2 = Pline2
Contour3 = Pline3
Polygon2 = list[Contour2]
MultiPolygon2 = list[Polygon2]

class Dim(Enum):
    NO = -1
    POINT = 0
    LINE = 1
    PLANE = 2
    V0LUME = 3

GEOM_DIM = {Point2: Dim.POINT, Ray2: Dim.LINE}

class Sign(Enum):
    PLUS = 1
    ZERO = 0
    MINUS = -1

StatusVector2 = tuple[Status, Vector2]
StatusFloat = tuple[Status, float]
LinearIntersection = None | Point2 | Line2 | Segment2

def neg(v: Vector) -> Vector:
    return tuple(-x for x in v)

def sub(v1: Vector2, v2: Vector2) -> Vector2:
    return tuple(x-y for x,y in zip(v1, v2))

def det2(m: Matrix2) -> float:
    return m[0][0] * m[1][1] - m[0][1] * m[1][0] 

def transpose(m: Matrix23) -> Matrix23:
    d =  dim_m(m)
    return tuple( tuple(m[i][j] for i in range(d)) for j in range(d))


def dot(v1: Vector2, v2: Vector2) -> float:
    return sum(x*y for x,y in zip(v1, v2))

def skew(v1: Vector2, v2: Vector2) -> float:
    return det2((v1, v2))

def sign_eps(x: float, eps: float = EPSILON) -> Sign:
    if abs(x) < eps:
        return 0
    if x < 0:
        return -1
    return 1

def matrix_2_to_3(m2: Matrix2, v: Vector2 = (0, 0)) -> Matrix3:
    return ((m2[0][X], m2[0][Y], v[X]), (m2[1][X], m2[1][Y], v[Y]), (0, 0, 1))

def rotation_matrix2(angle: float) -> Matrix2:
    return ((cos(angle), -sin(angle)), (sin(angle), cos(angle)))

def length_v2(v: Vector23) -> Vector23:
    return sum([x**2 for x in v])

def length_v(v: Vector23) -> Vector23:
    return length_v2(v) ** 0.5

def distance_pp(p1:Point23, p2:Point23) -> Vector23:
    return length_v(sub(p1, p2))

def distance_pp2(p1:Point23, p2:Point23):
    return length_v2(sub(p1, p2))

def add(v1:Vector, v2:Vector) -> Vector:
    assert len(v1) == len(v2)
    return tuple([v1[i]+v2[i] for i in range(len(v1))])

def mul(v:Vector, k:float) -> Vector:
    return tuple([x*k for x in v])

def sub(v1:Vector, v2:Vector) -> Vector23:
    assert len(v1) == len(v2)
    return tuple([v1[i]-v2[i] for i in range(len(v1))])

def dim_m(m: Matrix23):
    return len(m[0])

def dim_v(v: Vector):
    return len(v)

def dot_mv(m: Matrix23, v: Vector23) -> Vector23:
    assert dim_m(m) == dim_v(v)
    return tuple(dot(u, v) for u in m)

def transform2(vec2: Vector2, mat3: Matrix3) -> Vector2:
    v = vec2 + (1 , )
    return dot_mv(mat3, v)[:2]

def scale2(xy: Point2, xyc:Point2, coef: float) -> Point2:
    v = sub(xy, xyc)
    new_v = mul(v, coef)
    return add(xyc, new_v)

# -pi..pi
def angle_by_sincos(sin_value: float, cos_value: float) -> float:
    assert sign_eps(sin_value**2 + cos_value**2 - 1) == 0
    ans = acos(cos_value)
    if sin_value < 0:
        ans *= -1
    return ans

# -pi..pi
def angle_bw_vectors(v1: Vector2, v2: Vector2) -> float:
    length_product = length_v(v1) * length_v(v2)
    sin_value = skew(v1, v2) / length_product
    cos_value = dot(v1, v2) / length_product
    return angle_by_sincos(sin_value, cos_value)

def angle_bw_lines(line1: Line2, line2: Line2) -> float:
    return angle_bw_vectors(line1.v, line2.v)

def angle_by_3points(p1, p2, p3) -> float:
    return angle_bw_vectors(sub(p1, p2), sub(p3, p2))

def left_turn_predicate(a: Point2, b: Point2, c: Point2) -> Sign:
    return sign_eps(skew(sub(c, a), sub(b, a)))

ltp = left_turn_predicate

def are_collinear_3p(a: Point2, b: Point2, c: Point2) -> bool:
    return left_turn_predicate(a, b, c) == 0

def is_collinear_vv2(v1: Vector2, v2: Vector2) -> bool:
    return sign_eps(skew(v1, v2)) == 0

def move_pline(pline: Pline2, vec: Vector2):
    return [add(pt, vec) for pt in pline]

def rotate_point2(point: Point2, center: Point2, angle) -> Point2:
    ans = add(center, dot_mv(rotation_matrix2(angle), sub(point, center)))
    return ans

def rotate_pline2(pline: Pline2, center: Point2, angle: float) -> Pline2:
    return list(map(lambda pt: rotate_point2(pt, center, angle), pline))

def rotate_line2(line2: Line2, angle: float) -> Line2:
    return Line2(line2.p, rotate_point2(line2.v, (0, 0), angle))

def second_point_in_line2(line2: Line2) -> Point2:
    return add(line2.p, line2.v)

def is_point_in_line2(point2: Point2, line2: Line2) -> bool:
    return are_collinear_3p(point2, line2.p, second_point_in_line2(line2))

def is_zero_vector(v: Vector2) -> bool:
    return sign_eps(length_v2(v)) == 0

def t_by_point2(line2: Line2, point2: Point2) -> float:
    assert not is_zero_vector(line2.v)
    return dot(sub(point2, line2.p), line2.v) / length_v2(line2.v)

def point2_by_t(line2: Line2, t: float) -> Point2:
    return add(line2.p, mul(line2.v, t))

def projection_line2_point2(line2: Line2, point2: Point2):
    return point2_by_t(line2, t_by_point2(line2, point2))

# не пересекаются либо совпадают
def are_lines2_collinear(lin1: Line2, lin2: Line2) -> bool:
    return is_collinear_vv2(lin1.v, lin2.v)

def are_lines2_equal(line1: Line2, line2: Line2):
    return is_collinear_vv2(line1.v, line2.v) and is_point_in_line2(line1.p, line2)

def rot_vec_90(vec2: Vector2):
    return (-vec2[Y], vec2[X])

def rot_line_90(line2: Line2):
    return Line2(line2.p, rot_vec_90(line2.v))

def LTP_line_point2(line2: Line2, p: Point2) :
    return left_turn_predicate(line2.p, add(line2.p, line2.v), p)

def kramer2(A: Matrix2, b: Vector2) -> StatusVector2:
    delta = det2(A)
    if sign_eps(delta) == 0:
        return Status.ERR, (None, None)
    delta_x = det2(((b[0], A[0][1]), (b[1], A[1][1])))
    delta_y = det2(((A[0][0], b[0]), (A[1][0], b[1])))
    return Status.OK, (delta_x / delta, delta_y / delta)

def ll2_intersect(line1: Line2, line2: Line2) -> LinearIntersection:
    if are_lines2_equal(line1, line2):
        return line1
    
    if are_lines2_collinear(line1, line2):
        return None
    
    status, (t1, t2) = kramer2(transpose((line1.v, sub((0, 0), line2.v))), sub(line2.p, line1.p))
    return point2_by_t(line1, t1)

def ls2_intersect(line2: Line2, seg2: Segment2) -> LinearIntersection :
    seg2_end = add(seg2.p, seg2.v)
    if are_lines2_equal(line2, seg2):
        return seg2    
    
    in_one_side = ((LTP_line_point2(line2, seg2.p) * LTP_line_point2(line2, seg2_end)) == 1)
    if in_one_side:
        return None
    
    return ll2_intersect(line2, seg2)

def normalize_v2(vec2: Vector2, new_length: float = 1.0) -> StatusVector2:
    old_length = length_v(vec2)
    if old_length == 0:
        return Status.ERR, (0, 0)
    return Status.OK, mul(vec2, new_length / old_length)
    
def signed_dist_point_line2(p: Point2, line2: Line2) -> StatusFloat:
    len_v = length_v(line2.v)
    if sign_eps(len_v) == 0:
        return Status.ERR, 0
    
    return Status.OK, skew(line2.v, sub(p, line2.p)) / len_v

def move_line(line2: Line2, vec: Vector2) -> Line2:
    return Line2(add(line2.p, vec), line2.v)
