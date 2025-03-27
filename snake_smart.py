from geom2d_base import *
from bisect import bisect_left, insort, bisect
from enum import Enum
from copy import copy, deepcopy
from dataclasses import dataclass
from math import pi , sqrt

@dataclass
class CombSegmentIntersection:
    start_index: int
    pline: Pline2

class Comb:
    def __init__(self, distances: list[float], angle: float, start_point: Point2):
        self.from_distances_angle(distances, angle, start_point)
    
    @property
    def distances_acc(self) -> list[float]:
        return copy(self._distances_acc)
    
    @property
    def lines(self) -> list[Line2]:
        return copy(self._lines)
    
    def _accumulate_distances(self, distances: list[float]):
        self._distances_acc = [distances[0]] + [None] * (len(distances) - 1)
        for i, d in enumerate(distances[1:], 1):
            self._distances_acc[i] = self._distances_acc[i-1] + d
    
    
    def from_distances_angle(self, distances: list[float], angle: float, start_point: Point2):
        self._accumulate_distances(distances)
        v = cos(angle), sin(angle)
        v_p = -sin(angle), cos(angle)
        self._start_line = Line2(p = start_point, v =v)
        self._lines = list(map(lambda d: move_line(self.start_line, mul(v_p, d)), self.distances_acc))
    
    @property
    def start_line(self) -> Line2:
        return self._start_line
    
    def bisect_point(self, point: Point2) -> int:
        d =  signed_dist_point_line2(point, self.start_line)[1]
        return bisect(self.distances_acc, d)
        
    def slice_segment(self, seg: Segment2) -> CombSegmentIntersection:
        index_b = self.bisect_point(seg.p)
        end =  add(seg.p, seg.v)
        index_e = self.bisect_point(end)
        if index_b > index_e:
            index_e, index_b = index_b, index_e
        
        # нет пересечения
        if index_b == len(self.lines) or index_e == 0:
            return CombSegmentIntersection(0, [])
        
        ans = CombSegmentIntersection(index_b, [ls2_intersect(line, seg) for line in self.lines[index_b:index_e]])
        return ans
    
# Единственный тип, который, возможно, понадобится снаружи
# все остальные сугубо для внутреннего использования 
# внутри алгоритма змейки
@dataclass
class RasterPoint:
    point: Point2
    segment_index: int
    contour_index: int

RasterSegment = tuple[RasterPoint, RasterPoint]

# бусины
# точки растра, нанизанные на прямую
# можно сортировать вдоль прямой

@dataclass
class Beads:
    line: Line2
    raster_points: list[RasterPoint] 
    is_sorted: bool
    
    def sort_points(self):
        self.raster_points.sort(key = lambda rp: t_by_point2(self.line, rp.point))
        self.is_sorted = True
        
    def add_raster_point(self, new_rp: RasterPoint):
        rp_proj = RasterPoint(contour_index = new_rp.contour_index, segment_index = new_rp.segment_index, \
                              point = projection_line2_point2(self.line, new_rp.point))
        self.raster_points.append(rp_proj)
        self.is_sorted = False
    
class Raster:
    def __init__(self):
        self._segments = []
        self._is_dash_line = False
        
    def add_segment(self, rs: RasterSegment):
        self._segments.append(rs)
    
    @property
    def is_dash_line(self):
        return self._is_dash_line        
    
    @property
    def segments(self):
        return copy(self._segments)
    
    def from_beads(self, beads: Beads):
        self._is_dash_line = True
        beads.sort_points()
        self._segments = list(zip(beads.raster_points[::2], beads.raster_points[1::2]))
        
    def __len__(self):
        return len(self._segments)
    
    @property
    def pline(self) -> Pline2:
        return sum(self._segments, start=())
    
    @property
    def snaked_pline(self) -> Pline2:
        snaked_segments = [self._segments[i] if i % 2 == 0 else self._segments[i][::-1] for i in range(len(self._segments))]
        return list(sum(snaked_segments, start=()))


class RasterLevels:
    def __init__(self):
        self._raster_levels = []
    
    def add_dash_line(self, raster_dash_line: Raster):
        if len(self._raster_levels) == 0 or len(raster_dash_line) != len(self._raster_levels[-1]):
            self._raster_levels.append([])
            for _ in raster_dash_line.segments:
                self._raster_levels[-1].append(Raster())
        for raster, seg in zip(self._raster_levels[-1], raster_dash_line.segments):
            raster.add_segment(seg) 
    
    def get_raster(self, row: int, column: int) -> Raster:
        assert 0 <= row < len(self._raster_levels)
        assert 0 <= column < len(self._raster_levels[row])
        return self._raster_levels[row][column]
    
    @property
    def all_rasters(self) -> list[Raster]:
        return sum(self._raster_levels, start = [])
    
    @property    
    def lines_count(self) -> int:
        return len(self._raster_levels)
    
    @property
    def rasters_count(self) -> int:
        return len(self.all_rasters)
        

# общий алгоритм заполнения змейками:
# 1. расстнояния и угол задают гребень из параллельных прямых
# 2. ищутся все пересечения гребня с отрезками контруров полигона
# 3. точки пересечения добавляются в "бусы" -- прямая из гребня с нанизанными на ней точками
# 4. "бусы" сортируются
# 5. бусы конвертируются в dashed_line -- растр (набор отрезков)
# 6. растр добавляется к семейству растров -- RasterLevels, 
#    причем если его длина равна количеству растров в последней линии, то отрезки добавляемого растра раскидываются по последнему
#    если нет -- значит отверстие либо началось либо закончилось
# 
# Алгоритм не оборвет змейки, если за один промежуток отверстия сместятся, но их количество останется прежним (даже не знаю, какую картинку привести)
# ну и в целом змейка работает адекватно если отверстия не делают резких поворотов, не имеют очень уж острых углов, и т д.


def snakes_of_polygon(polygon: Polygon2, distances: list[float], angle: float) -> list[Pline2]:
    # шаг 1: заполняем все вспомогательные структуры
    all_polygon_points = sum(polygon, start = [])
    start_point = min(all_polygon_points, key=lambda point: rotate_point2(point, (0, 0), -angle)[Y])
    # гребень из параллельных прямых
    comb = Comb(distances, angle, start_point)
    # набор "бус" -- точек, лежащих вдооль прямой, прямые те же, что и в гребне
    beads_list = [Beads(line, raster_points = [], is_sorted = False) for line in comb.lines]
    
    # цикл по индексам, тк потом мы их будем запоминать
    for contour_index in range(len(polygon)):
        contour = polygon[contour_index]
        segments = list(map(lambda seg: Segment2(p=seg[B], v=sub(seg[E], seg[B])), zip(contour, contour[1:]+[contour[0]])))
        # и индекс сегмента тоже будем запоминать -- пригодится
        for segment_index in range(len(segments)):
            # состоит из стартового индекса прямой в гребне и полилинии -- массива точек пересечения (если их несколько)
            comb_segment_intersection = comb.slice_segment(segments[segment_index])
            line_index = comb_segment_intersection.start_index
            for intersection_point in comb_segment_intersection.pline:
                new_raster_point = RasterPoint(contour_index = contour_index, segment_index = segment_index, point = intersection_point)
                # заполняем бусы
                beads_list[line_index].add_raster_point(new_raster_point)
                line_index += 1
    
    raster_levels = RasterLevels()
    
    # 
    for beads in beads_list:
        beads.sort_points()
        dash_raster = Raster()
        dash_raster.from_beads(beads)
        raster_levels.add_dash_line(dash_raster)
    
    # rp_snakes содержит о каждой точке номер контура и номер отрезка, которому она принадлежит
    rp_snakes = [raster.snaked_pline for raster in raster_levels.all_rasters]
    
    # в дальнейшем эта инфа может пригодиться, но пока что она лишняя, отрезаем
    ans =  [[rp.point for rp in rp_snake] for rp_snake in rp_snakes]
    return ans