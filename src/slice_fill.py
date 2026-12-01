# fill_algo
# new
from geom2d_base import * 
from dataclasses import dataclass
from src.algo_specification import * 

SliceGeom2 = list[Polygon2]


@dataclass
class Slice2:
    slice_number: int
    slice_geom: SliceGeom2

SliceFillGeometry =  list[Pline2]

# базовый класс для всех алгоритмов заполнения и 
class FillAlgo:
    def __init__(self, description: str = "", algo_spec: AlgoSpecification):
        self._specification = algo_spec
        self._validation_result = ""
        self._call_status = Status.NIL
        
    @property
    def validation_result(self):
        return self._validation_result
    
    def __call__(self, slice2: Slice2, ) -> SliceFillGeometry:
        # валидация словаря
        # распаковка словаря и вызов самого алгоритма
        ...
        
    def validate(self, args_dict: dict):
        self._specification.validate(args_dict)
        self._validation_result = self._specification.last_validation_result
    
    