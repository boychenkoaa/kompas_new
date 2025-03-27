from math import sqrt

from geom2d_base import * 


class StrangePoints:
    def __init__(self, epsilon: float, dim: Dim23):
        self._di = {}
        self._epsilon = epsilon
        self._dim = dim
        
    @property
    def dim(self):
        return self._dim
    
    def dist(self, point1: Point23, point2: Point23):
        assert len(point1) == self.dim and len(point2) == self.dim
        return sqrt(sum([(point1[i] - point2[i])**2 for i in range(self.dim)]))
    
    def _eq_d(self, point1: Point23, point2: Point23) -> bool:
        return self.dist(point1, point2) < self.epsilon
    
    def _eq_key(self, point1: Point23, point2: Point23) -> bool:
        return self._key(point1) == self._key(point2)
    
    def _eq(self, point1: Point23, point2: Point23) ->  bool:
        return self._eq_d(point1, point2) or self._eq_key(point1, point2)
    
    @property
    def epsilon(self):
        return self._epsilon
    
    def _approx_x(self, x: float) -> int:
        return round(x / self.epsilon)
    
    def _key(self, point: Point23) -> Point23_int:
        return tuple([self._approx_x(x) for x in point])
    
    def _nb_keys(self, key: Point23_int) -> set[Point23]:
        ans = [(key[0] + i, key[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
               
        if self.dim == 3:
            ans = [(*rc, key[2] + k) for rc in ans for k in (-1, 0, 1)]
        
        return set(ans)
    
    def nearest_nb(self, point: Point23) -> Point23:
        nb_keys_non_empty = self._nb_keys(self._key(point)).intersection(set(self._di.keys()))
        if not nb_keys_non_empty:
            return None
        min_key = min(nb_keys_non_empty, key = lambda k: self.dist(self._di[k], point))
        return self._di[min_key]
    
    # ближайшая только в рамках
    def nearest(self, point: Point23) -> Point23:
        nearest_point = self.nearest_nb(point)
        if nearest_point is None or not self._eq(nearest_point, point):
            return None
        return nearest_point
        
    def has_point(self, point: Point23):
        return self.nearest(point) is not None
    
    # возвращает True если точка была успешно добавлена и False если точка уже есть
    def add(self, point: Point23):
        if self.has_point(point):
            return False
        
        self._di[self._key(point)] = point
        return True
      
    # возвращает True если точка была успешно удалена и False если точки не было
    def remove(self, point: Point23) -> Point23:
        nearest_point = self.nearest(point)
        if nearest_point is None:
            return False
        
        self._di.pop(self._key(nearest_point), None)
        return True
    
    def __len__(self):
        return len(self._di)