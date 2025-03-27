from geom2d_base import * 
from dataclasses import dataclass
from typing import TypeVar, Generic
from copy import deepcopy

T = TypeVar("T")
VALIDATION_OK = "OK"

class AlgoArgument(Generic[T]):
    def __init__(self, name: str, description: str = "", units: str = ""):
        self._name = name
        self._units = units
        self._description = description
        self._last_validation_result = ""
    
    @property
    def name(self) -> str:
        return self._name
    
    @property
    def description(self) -> str:
        return self._description
    
    @property
    def units(self) -> str:
        return self._units_str    
    
    def _validate_val(self, value: T):
        ...
    
    def validate(self, value: T):
        self._validate_type(value)
        if self._last_validation_result != VALIDATION_OK:
            return
        
        self._validate_val(value)
        if self._last_validation_result != VALIDATION_OK:
            return
        
        self._last_validation_result = VALIDATION_OK
    
    def _validate_type(self, value: T) -> bool:
        if not type(value) == T:
            self._last_validation_result = "Argument type mismatch"
        self._last_validation_result = VALIDATION_OK
    
    @property
    def last_validation_result(self) -> str:
        return self._last_validation_result
    
    def is_valid(self, value: T) -> bool:
        self.validate(value)
        return self.last_validation_result == VALIDATION_OK

    
class AlgoSpecification:
    def __init__(self, args: list[AlgoArgument], name: str = "", description: str = ""):
        self._last_validation_result = ""
        self._name = name
        self._description = description
        self._args = deepcopy(args)
    
    @property
    def name(self):
        return self._name
    
    @property
    def description(self) -> str:
        return self._description    
    
    @property
    def last_validation_result(self) -> str:
        return self._last_validation_result    
    
    # валидация одного параметра
    def _validate_parameter(self, name: str, value):
        arg = None
        for argument in self._args:
            if argument.name == name:
                arg = argument
                
        if arg == None:
            self._last_validation_result = "Unknown parameter \'" + name + "\'"
            return
        
        arg.validate(value)
        if arg.last_validation_result != VALIDATION_OK:
            self._last_validation_result = "Invalid parameter " + name + "\n" + arg.last_validation_result
            return    
        self._last_validation_result = VALIDATION_OK
    
    # чисто механически прогоняем валидацию всех параметров
    def _validate_parameters_by_one(self, params_dict: dict):
        for name, value in params_dict.items():
            self._validate_parameter(name, value)
            if self._last_validation_result != VALIDATION_OK:
                return
        self._last_validation_result = VALIDATION_OK
    
    # валидация параметров в совокупности 
    def _validate_ex(self, params_dict: dict):
        ...
            
    def validate(self, params_dict):
        self._validate_parameters_by_one(params_dict)
        if self._last_validation_result != VALIDATION_OK:
            return
        
        self._validate_ex(params_dict)
        if self._last_validation_result != VALIDATION_OK:
            return
        self._last_validation_result = VALIDATION_OK
    
    def __iter__(self):
        return iter(self._args)
       

class NonExAlgoSpecification(AlgoSpecification):
    def _validate_ex(self, params_dict: dict):
        self._last_validation_result = VALIDATION_OK
        

    
    

        