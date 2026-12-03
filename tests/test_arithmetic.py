import random
import unittest
from fractions import Fraction as F

from theta_cert.arithmetic import DIGITS, SCALE, I, cv, pi_interval, rational


class ArithmeticTests(unittest.TestCase):
    def assert_encloses(self, interval, low, high=None):
        high = low if high is None else high
        self.assertLessEqual(F(interval.lo, SCALE), low)
        self.assertGreaterEqual(F(interval.hi, SCALE), high)

    def test_exact_fraction_arithmetic(self):
        rng = random.Random(20261130)
        for _ in range(120):
            a, b = sorted(F(rng.randint(-50, 50), rng.randint(1, 31)) for _ in range(2))
            c, d = sorted(F(rng.randint(-50, 50), rng.randint(1, 31)) for _ in range(2))
            x, y = I(cv(a).lo, cv(b).hi), I(cv(c).lo, cv(d).hi)
            self.assert_encloses(x+y, a+c, b+d)
            self.assert_encloses(x-y, a-d, b-c)
            corners = [u*v for u in (a,b) for v in (c,d)]
            self.assert_encloses(x*y, min(corners), max(corners))
            p, q = sorted((abs(c)+F(1,31), abs(d)+F(1,31)))
            den = I(cv(p).lo, cv(q).hi)
            corners = [u/v for u in (a,b) for v in (p,q)]
            self.assert_encloses(x/den, min(corners), max(corners))
            self.assert_encloses(x/(-den), -max(corners), -min(corners))

    def test_sqrt_square_constraints(self):
        for value in ('0', '1/17', '2', '9/4', '1000000000000000'):
            v = F(value)
            root = cv(v).sqrt()
            self.assertLessEqual(root.lower**2, v)
            self.assertGreaterEqual(root.upper**2, v)

    def test_known_trigonometric_points(self):
        p = pi_interval()
        for angle, s, c in [(cv(0),0,1), (p/2,1,0), (p,0,-1), (2*p,0,1), (-p/2,-1,0)]:
            self.assert_encloses(angle.sin(), F(s))
            self.assert_encloses(angle.cos(), F(c))
        self.assert_encloses(cv(0).sinc(), F(1))
        self.assert_encloses(p.sinc(), F(0))

    def test_sub_precision_arguments_remain_enclosed(self):
        x = F('1e-100')
        s = cv(x).sinc()
        self.assertLessEqual(s.lower, 1-x*x/6)
        self.assertGreaterEqual(s.upper, 1)
        self.assertLessEqual(cv(x).sin().lower, x-x**3/6)
        self.assertGreaterEqual(cv(x).sin().upper, x)

    def test_underflow_is_interval_not_zero(self):
        self.assertEqual(cv(-10000).exp(), I(0,1))
        self.assertLess(F(3,8)**200, F(1,SCALE))
        self.assertEqual(cv(0).exp().lo, SCALE)
        e = cv(1).exp()
        lower = sum((F(1, __import__('math').factorial(k)) for k in range(30)),F(0))
        self.assertGreater(e.lower, lower)
        self.assertLess(e.upper, F(11,4))

    def test_input_failures(self):
        for value in (0.5, True, 'nan', 'inf', '1/0', None):
            with self.assertRaises(ValueError):
                rational(value)
        with self.assertRaises(ValueError):
            cv(1)/I(-1,1)
        with self.assertRaises(ValueError):
            cv(-1).sqrt()


if __name__ == '__main__':
    unittest.main()
