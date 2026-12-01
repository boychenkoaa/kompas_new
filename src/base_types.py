from enum import Enum

# base types
X, Y, Z = 0, 1, 2
EPSILON = 1e-4
B, E = 0, 1

class Status(Enum):
    NIL = 0
    OK = 1
    ERR = 2
    