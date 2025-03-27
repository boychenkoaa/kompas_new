from geom_raw import * 
from copy import deepcopy
from math import pi
from geom2d_base import Ray2,  Segment2, rotate_point2

X, Y, Z = 0, 1, 2
EPSILON = 1e-4

def centroid(contour: list[tuple]):
    x, y = 0.0, 0.0
    N = len(contour)
    for pt in contour:
        x += pt[0]
        y += pt[1]
    return (x / N, y / N)

def rotate_contour(contour: list[tuple], rot_center: tuple, angle: float):
    return [rotate_point2(point, rot_center, angle) for point in contour]

def shift_contour(contour: list[tuple], vec: tuple):
    return [(pt[X]+vec[X], pt[Y] + vec[Y]) for pt in contour]

def radians(degrees):
    return degrees / 180 * pi 

def intersect_sy(segment: tuple, y: float):
    begin, end = segment
    if begin[Y] > end[Y]:
        begin, end = end, begin
    if y <= begin[Y] or y >= end[Y]:
        return None

    k = (y - begin[Y]) / (end[Y] - begin[Y])
    x = begin[X] + k * (end[X] - begin[X])
    return x

# контур лежит в верхней полуплоскости и змейка горизонтальная
def snake_hor(contour: list[tuple], step: float):
    y_min = contour[0][Y]
    for pt in contour:
        y_min = min(y_min, pt[Y])

    new_contour1 = shift_contour(contour, (0, -y_min))

    new_contour = []
    for pt in new_contour1:
        new_pt = pt
        index_float = pt[Y] / step
        if abs(index_float - int(index_float)) <= 0.01:
            new_pt = (pt[X], pt[Y] + 100 * EPSILON)

        new_contour.append(new_pt)    

    y_max = new_contour[0][Y]
    for pt in new_contour:
        y_max = max(y_max, pt[Y])


    N_lines = int (y_max / step)
    snake_x = [None] * (N_lines+1)

    N = len(new_contour)
    segments = [(new_contour[i-1], new_contour[i]) for i in range(N)]
    for segment in segments:
        ss = segment
        if ss[0][Y] > ss[1][Y]:
            ss = (ss[1], ss[0])

        i0 = int(ss[0][Y] / step) + 1
        i1 = int(ss[1][Y] / step)

        for i in range(i0, i1+1):
            y = i * step
            x = intersect_sy(ss, y)
            if snake_x[i] == None:
                snake_x[i] = [x]
            else:
                snake_x[i].append(x)

    snake0 = []
    for i in range(1, N_lines+1):
        y = i * step
        x_list = snake_x[i]
        x1 = min(x_list)
        x2 = max(x_list)
        if i % 2 == 0:
            x1, x2 = x2, x1
        snake0.append((x1, y))
        snake0.append((x2, y))

    return shift_contour(snake0, (0, y_min))

def snake(contour: list[tuple], angle: float, step: float) -> list[tuple[float, float]]:
    #rot_center =  centroid(contour)
    rotated_contour = rotate_contour(contour, (0,0), -angle)
    hor_snake = snake_hor(rotated_contour, step)
    ans = rotate_contour(hor_snake, (0,0), angle)
    return ans

def cycle_shift(li: list, index):
    li1 = li[index:]
    li2 = li[:index]
    return li1+li2

def intersect_rs(ray: Ray2, seg: Segment2):
    pt = intersect_sl(ray, seg)
    if pt == None:
        return None

    v = vec(ray.p, pt)
    if dot(v, ray.v) <= 0:
        return None
    return pt


def angle_shift(contour: list[tuple], angle):
    c = centroid(contour)
    v = (10*cos(angle), 10*sin(angle))
    N = len(contour)
    ray = Line(c, v)
    for i in range(-1, N-1):
        pt = contour[i]
        pt_next = contour[i+1]
        if intersect_rs(ray, seg(pt, pt_next)):
            break
    if i == -1:
        i = N - 1
    return cycle_shift(contour, i)


Contour =  list[tuple[float, float]]
Pline = Contour
def segments(pline: Pline):
    return list(zip(pline[:len(pline)-1], pline[1:]))