# *** precondition.py ***
from enum import Enum
from tkinter import Checkbutton
from typing import TypedDict

class Status(StrEnum):
    NIL = "NIL"
    OK = "OK"
    WARN = "WARN"
    ERR = "ERR"


class ContractException(Exception):
    def __init__(self, message: str = ""):
        self._message = message
        
    def __str__(self):
        return "unknown contract exception: " + self._message

class ContractWarningException(CheckException):
    def __str__(self):
        return "Contract warning: " + self._message

class ContractErrException(CheckException):
    def __str__(self):
        return "Contract error: " + self._message

class ContractErrPreException(ContractException):
    def __str__(self):
        return "Contract precondition error: " + self._message

class ContractErrPostException(ContractException):
    def __str__(self):
        return "Contract postcondition error: " + self._message


class Contract:
    def __init__(self):
        self._status = Status.NIL
        self._check_type = CheckType.NIL
        self._message = "NIL"

    def _check(self, condition: bool, exception: CheckException):
        if not condition:
            raise exception
        
        self._status = Status.OK
        self._message = "OK"
        
    def check_warn(self, condition: bool, message: str = ''):
        return self._check(condition, ContractWarningException(message))
    
    def check_err_pre(self, condition: bool, message: str = ''):
        return self._check(condition, ContractErrPreException(message))

    def check_err_post(self, condition: bool, message: str = ''):
        return self._check(condition, ContractErrPostException(message))

    @property
    def message(self):
        return self._message
    
    @property
    def status(self):
        return self._status
        
    def on(func):
        def inner(self, *args, **kwargs): 
            ans = None
            try:
                ans = func(self, *args, **kwargs)
                self._message = "OK"
                self._status = Status.OK
            except ContractWarningException as err:
                self._message = str(err) 
                self._status = Status.ERR
            except ContractErrPreException as ex:
                self._message = str(ex) 
                self._status = Status.ERR
            except ContractErrPostException as err:
                self._repair_post()
                self._message = str(err) 
                self._status = Status.ERR
            else:
                self._message = "UNKNOWN contract error"
                self._status = Status.ERR
            return ans
        return inner

    def _repair_post(self):
        pass

    @property
    def is_OK(self, ignore_warnings: bool = False) -> bool:
        return self.status == Status.OK
    
    def is_warn(self):
        return self.status == Status.WARN
    
    def is_err(self):
        return self.status == Status.ERR


class SafeContract(Contract, ABC):
    def _repair_post(self):
        ...