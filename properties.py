from base import *

class plineownProps(idictable):
    def __init__(self, arcon: int = 1, arcof: bool = True, retract: bool = True, up: bool = True, hsafe = None, kusaka: bool = False):
        self.arcon = arcon
        self.arcof = arcof
        self.up = up
        self.retract = retract
        self.hsafe = hsafe
        self.kusaka = kusaka
    
    def __repr__(self):
        return str(self)
    
    def as_dict(self):
        return {"arcon": self.arcon, "arcof": self.arcof, "up": self.up, "retract": self.retract, "hsafe": self.hsafe, "kusaka": self.kusaka}

class plineProps(idictable):
    def __init__(self, dp: rPoint, plop: plineownProps):
        self.dp = dp
        self.plop = plop
    
    def as_dict(self):
        ans = self.dp.as_dict()
        ans.update(self.plop.as_dict())
        return ans
    

class kwownProps(idictable):
    def __init__(self, accuracy: float, v_free: float):
        self.accuracy = accuracy
        self.v_free = v_free
    
    def as_dict(self):
        return {"accuracy": self.accuracy, "v_free": self.v_free}
    

class kwProps(idictable):
    def __init__(self, dp: rPoint, plop: plineownProps, kop: kwownProps):
        self.dp = dp
        self.plop = plop
        self.kop = kop
    
    def as_dict(self):
        ans = self.dp.as_dict()
        ans.update(self.plop.as_dict())
        ans.update(self.kop.as_dict())
        return ans
