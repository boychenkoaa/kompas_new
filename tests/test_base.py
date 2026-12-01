from src.base import * 
import unittest

class test_rp(unittest.TestCase):
    def test_init(self):
        rp = rPoint( (0, 1, 2) , (3, 4, 5), (6, 7), 8)
        self.assertEqual(rp.xyz, (0, 1, 2))
        self.assertEqual(rp.oat, (3, 4, 5))
        self.assertEqual(rp.pos, (6, 7))
        self.assertEqual(rp.v, 8)
    
    def test_str(self):
        f1 = 123123.456789456789
        s1 = "abcde"
        s2 = ""
        self.assertEqual(tostr(f1,0), "123123")
        self.assertEqual(tostr(f1,5), "123123.45679")
        self.assertEqual(tostr(1.2,5), "1.20000")
        self.assertEqual(tostr(5,5), " 5")
        self.assertEqual(tostr(5,7), " 5")
        self.assertEqual(tostr(5,0), " 5")
        self.assertEqual(tostr("abcde",7), "abcde")
        self.assertEqual(tostr("abcde",1), "abcde")
        self.assertEqual(tostr("",1), "")
        with self.assertRaises(TypeError):
            a = tostr([1,2,3],1)
            
        self.assertEqual(tostr(None, 1), "_")
        
    def test_tostrtpl(self):
        self.assertEqual(tostr_tpl((5, 123.456, None, -15, "abcde"), precision=2, beg="(", sep=", ", end = ")" ), "(5, 123.46, _, -15, abcde)")

if __name__ == '__main__':
    unittest.main()
