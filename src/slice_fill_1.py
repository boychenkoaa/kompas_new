# fill_algo
# new
from geom2d_base import * 
from dataclasses import dataclass
from typing import TypeVar, Callable

T = TypeVar("T")
MESSAGE_OK = "OK"
Slice2 = list[Polygon2]

class FillAlgo:
    def __init__(self, description: str = ""):
        self._validation_message = ""
        self._description = description
        self._from_dict_status = Status.NIL
        self._call_status = Status.NIL 
        
    def __call__(self, slice_number: int, slice2: Slice2) -> list[Pline2]:
        ...
    


    
        
    
    