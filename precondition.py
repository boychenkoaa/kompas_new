# *** precondition.py ***
from enum import Enum

DEFAULT_ERROR_MESSAGE = "Unknown check error"


class Status(Enum):
    NIL = 0
    OK = 1
    ERR = 2
    
class CheckError(Exception):
    def __init__(self, message: str = ""):
        self._message = message
    
    def __str__(self):
        return self._message
        
class Precondition:
    def __init__(self):
        self._status = Status.NIL
        self._error_text = "NIL"
        
    def pre_check(self, condition: bool, message: str = DEFAULT_ERROR_MESSAGE):
        if not condition:
            raise CheckError("!SoftAssertionError: " + message)
    
    @property
    def error_message(self):
        return self._error_text
    
    @property
    def status(self):
        return self._status
        
    def on(func):
        def inner(self, *args, **kwargs): 
            try:
                ans = func(self, *args, **kwargs)
                self._error_text = "OK"
                self._status = Status.OK
            except CheckError as err:
                self._error_text = str(err) 
                self._status = Status.ERR
                ans = None
            return ans
        return inner
    
    @property
    def is_OK(self) -> bool:
        return self.status == Status.OK
    

DEFAULT_GEOM_ERROR_MESSAGE = "Geom error: Unknown" 

# просто пример расширения класса
class PreconditionGeom:
    def pre_check_geom(self, condition: bool, message: str = DEFAULT_GEOM_ERROR_MESSAGE):
        super().pre_check(self, condition, "Geom_error:" + message)