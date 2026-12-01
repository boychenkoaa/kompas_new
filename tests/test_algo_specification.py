# test algo sзec
from unittest import TestCase, main
from src.algo_specification import *

# --- classes for testing
class PositiveIntAlgoArgument(AlgoArgument[int]):
    def _validate_val(self, value: int):
        if value <= 0:
            self._last_validation_result = "Value is negative"
            return
        self._last_validation_result = VALIDATION_OK
        
class NegativeFloatAlgoArgument(AlgoArgument[float]):
    def _validate_val(self, value: float):
        if value > 0:
            self._last_validation_result = "Value is positive"
            return
        self._last_validation_result = VALIDATION_OK
    
class aaaStrAlgoArgument(AlgoArgument[str]):
    def _validate_val(self, value: float):
        if value != "aaa":
            self._last_validation_result = "Value is not \'aaa\'"
            return
        self._last_validation_result = VALIDATION_OK
    
class StrangeAlgoSpecification(AlgoSpecification):
    def _validate_ex(self, params_dict: dict):
        if params_dict["a"] % 2 == 0 and params_dict["b"] % 2 == 0:
            self._last_validation_result = "a and b are both even"
            return
        self._last_validation_result = VALIDATION_OK

class test_argument(TestCase):
    def test_arg(self):
        a_arg = PositiveIntAlgoArgument(name = "a", description = "description_a")
        b_arg = NegativeFloatAlgoArgument(name = "b", description = "description_b")
        aaa_str_arg = aaaStrAlgoArgument(name = "aaastr", description = "is valid if == aaa")
        self.assertEqual(a_arg.is_valid(34), True)
        self.assertEqual(a_arg.is_valid(-34), False)
        self.assertEqual(b_arg.is_valid(34), False)
        self.assertEqual(b_arg.is_valid(-34), True)        
        self.assertEqual(aaa_str_arg.is_valid("bbb"), False)
        self.assertEqual(aaa_str_arg.is_valid("aaa"), True)
        
    def test_spec(self):
        a_arg = PositiveIntAlgoArgument(name = "a", description = "description_a")
        b_arg = NegativeFloatAlgoArgument(name = "b", description = "description_b")
        aaa_str_arg = aaaStrAlgoArgument(name = "aaastr", description = "is valid if == aaa")
        strange_spec = StrangeAlgoSpecification([a_arg, b_arg, aaa_str_arg])
        strange_spec.validate({"a": 5, "b": -6, "aaastr": "aaa"})
        self.assertEqual(strange_spec.last_validation_result, VALIDATION_OK)
        strange_spec.validate({"a": 6, "b": -6, "aaastr": "aaa"})
        self.assertEqual(strange_spec.last_validation_result, "a and b are both even")        
        strange_spec.validate({"a": 5, "ccc": -6, "aaastr": "aaa"})
        self.assertNotEqual(strange_spec.last_validation_result, VALIDATION_OK)        
        
    



if __name__ == '__main__':
    main()
