from typing import NamedTuple
from copy import deepcopy
from functools import reduce
from typing import Any

def is_float_str(s: str):
    return ('.' in s) and ( s.replace(".", "", 1).isdigit() )

def is_int_str(s: str):
    return s.isdigit()

def is_num_str(s: str):
    return s.replace(".", "", 1).isdigit()


def tostr(variant, precision: int = 1, nonestr = ".", special="") -> str:
    if isinstance(variant, float):
        return ("{:." + str(precision) + "f}").format(variant)
    elif isinstance(variant, bool):
        if variant:
            return special
        else:
            return ""    
    elif isinstance(variant, int):
        return ("{:" + str(precision) +"d}").format(variant)
    elif isinstance(variant, str):
        return variant
    elif variant == None:
        return nonestr
      
    raise TypeError("incorrect type for tostr")
    

def br(s: str) -> str:
    return '{' + s + ' }'


def tostr_tpl(t: tuple, precision: int, beg: str = "", end: str = "", sep: str = ",") -> str:
    ans = beg + tostr(t[0], precision)
    for elem in t[1:]:
        ans += sep + tostr(elem, precision)
    ans += end
    return ans

class idictable:
    def __init__(self):
        pass

    def as_dict(self):
        return {}
    
    def get(self, key):
        return self.as_dict().get(key)
    
    def __str__(self):
        ans = ""
        d = self.as_dict()
        for key in d.keys():
            ans += str(key) + ": " + str(d[key]) + "\n"
        return ans

LINEAR_MOVE_TYPE = "LINEAR"
C0_MOVE_TYPE = "CIRCLE_BEG"
C1_MOVE_TYPE = "CIRCLE_MID"
C2_MOVE_TYPE = "CIRCLE_END"

class rPoint(idictable):
    def __init__(self, xyz: tuple = (0, 0, 0), oat: tuple = (None, None, None), pos: tuple = (None, None), v: float = None, move_type: str = LINEAR_MOVE_TYPE):
        self.xyz = xyz
        self.oat = oat
        self.pos = pos
        self.v = v
        self.move_type = move_type
        
    def __str__(self):
        ans = "pt(" + tostr_tpl(self.xyz, 3) + ',' + tostr_tpl(self.oat, 3) + ',' + tostr_tpl(self.pos, 3) + ',' + tostr(self.v, 3) + ")"
        return ans
    
    def __repr__(self):
        return str(self)
    
    def as_dict(self):
        return {"x": self.xyz[0], \
                "y": self.xyz[1], \
                "z": self.xyz[2], \
                "o": self.oat[0], \
                "a": self.oat[1], \
                "t": self.oat[2], \
                "p1": self.pos[0], \
                "p2": self.pos[1], \
                "v": self.v, \
                "move_type": self.move_type}
    
    def validate(self):
        return not (None in self.xyz or None in self.oat or None in self.pos or self.v is None)
    
    
class P9(NamedTuple):
    x: float
    y: float
    z: float
    o: str
    a: str
    t: str
    p1: str
    p2: str
    v: str
    
    
keys_tuple = tuple[str]
job_own_keys = ("v_down", "h_safe", "v_free", "accuracy", "z_prefix", "end")
job_own_main_keys = ("v_down", "h_safe", "v_free", "accuracy")
path_keysW = ("v", "arcon", "arcof", "o", "a", "t", "p1", "p2")
path_keysW_main = ("v", "arcon", "o", "a", "t", "p1", "p2")

point_keysW = ("o", "a", "t", "v")
point_keysR = ("x", "y", "z", "movetype")
robot_p9_keys = ("movetype", "x", "y", "z", "o", "a", "t", "p1", "p2", "v")

def validate_dict(di, keys):
    for key in keys:
        if di.get(key) == None:
            return False
    return True

def fold(li: list):
    return reduce(lambda x, y: x + y, li)


ConditionValue = tuple[bool, Any]

def cond(condition_values: list[ConditionValue], default_value: Any) -> Any:
    for condition, value in condition_values:
        if condition:
            return value
    return default_value