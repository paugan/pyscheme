import sys
import struct

from abc import ABC
from collections import deque
from typing import Any, override

from pyscheme.ast import (Char, String)
from pyscheme.decorator import lru_cache
from pyscheme.error import RuntimeError as CoreRuntimeError

__all__ = ['builtins']

bproc = [
    'display', 'newline', '+',
    '-', '*', '/',
    '=', 'exact?', 'inexact?'
]

bmacro = ['define', 'quote']

def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return a

# IEEE 754 layout for double
#
# - sign: 1 bit
# - biased exponent: 11 bits
# - fraction: 52 bits
#
# for normal numbers, there is an implicit leading 1 bit
# in the mantissa that is not stored. for subnormal numbers,
# biased exponent is 0 and there is no implicit 1.
@lru_cache(maxsize=1 << 12, typed=True)
def _ieee754_fte(val: float) -> (int, int):
    if val == float('inf') or val == float('-inf'):
        raise OverflowError('inf has no exact fraction')

    if val == 0.0:
        return (0, 1)

    bits = struct.unpack('>Q', struct.pack('>d', val))[0]
    sign = -1 if (bits >> 63) & 1 else 1
    bexp = (bits >> 52) & 0x7ff
    frac = bits & ((1 << 52) - 1)

    exp = -1022 - 52 if bexp == 0 else bexp - 1023 - 52
    mant = frac if bexp == 0 else (1 << 52) | frac

    num = sign * (mant << exp) if exp >= 0 else sign * mant
    den = 1 if exp >= 0 else 1 << (-exp)

    gcd = _gcd(abs(num), den)

    return (num // gcd, den // gcd)

@lru_cache(maxsize=1 << 12, typed=True)
def _ieee754_lde(num: int, den: int, dmax: int = 1000000) -> (int, int):
    if dmax < 1:
        raise ValueError('max denominator cannot less than 1')

    if den <= dmax:
        return (num, den)

    a, b, c, d = 0, 1, 1, 0
    n, x = num, den

    while True:
        t = n // x
        e = b + t * d

        if e > dmax:
            break

        a, b, c, d = c, d, a + t * c, e
        n, x = x, n - t * x

    k = (dmax - b) // d
    f, l = (a + k * c, b + k * d), (c, d)

    lf = abs(l[0] * den - num * l[1]) * f[1]
    rf = abs(f[0] * den - num * f[1]) * l[1]

    return l if lf <= rf else f

def _ieee754_ldff(x: float) -> (int, int):
    return _ieee754_lde(*_ieee754_fte(x))

# this class are just wrapper for every
# _ieee754_* function that we've implemented
# above. these are similar to fractions.Fraction
# python builtin class with essential functionality.
class Frac:
    def __init__(self, num: int = 0, den: int = 1):
        self._init(num, den)

    def _init(self, num: int, den: int) -> None:
        if den == 0:
            raise ZeroDivisionError('fraction with zero denominator.')

        if den < 0:
            num, den = -num, -den

        gcd = _gcd(abs(num), den)

        self._num: int = num // gcd
        self._den: int = den // gcd

    @staticmethod
    def from_float(val: float) -> Frac:
        return Frac(*_ieee754_fte(val))

    @property
    def num(self) -> int:
        return self._num

    @property
    def den(self) -> int:
        return self._den

    def limit(self) -> Frac:
        return Frac(*_ieee754_lde(self.num, self.den))

    def __str__(self) -> str:
        return '(%d, %d)' % (self.num, self.den)

    def __repr__(self) -> str:
        return 'Frac(%d, %d)' % (self.num, self.den)

    def __float__(self) -> str:
        return self.num / self.den

    def __neg__(self) -> Frac:
        return Frac(-self.num, self.den)

    def __add__(self, val: Any) -> Any:
        if isinstance(val, Frac):
            return Frac(
                self.num * val.den + val.num * self.den,
                self.den * val.den
            )

        if type(val) == int:
            return Frac(self.num + val * self.den, self.den)

        if type(val) == float:
            return float(self) + val

        return None

    def __radd__(self, val: Any) -> Any:
        return self.__add__(val)

    def __sub__(self, val: Any) -> Any:
        if isinstance(val, Frac):
            return Frac(
                self.num * val.den - val.num * self.den,
                self.den * val.den
            )

        if type(val) == int:
            return Frac(self.num - val * self.den, self.den)

        if type(val) == float:
            return float(self) - val

        return None

    def __rsub__(self, val: Any) -> Any:
        if type(val) == int:
            return Frac(val * self.den - self.num, self.den)

        if type(val) == float:
            return val - float(self)

        return None

    def __mul__(self, val: Any) -> Any:
        if isinstance(val, Frac):
            return Frac(self.num * val.num, self.den * val.den)

        if type(val) == int:
            return Frac(self.num * val, self.den)

        if type(val) == float:
            return float(self) * val

        return None

    def __rmul__(self, val: Any) -> Any:
        return self.__mul__(val)

    def __hash__(self) -> int:
        return id(self)

    def __eq__(self, val: Any) -> bool:
        return self.__hash__() == val.__hash__()

def _is_collection(val: Any) -> bool:
    return type(val) == list and len(val) == 2 and \
        val[0] in ['list', 'pair', 'vector', 'bytevector'] and \
        type(val[1]) == deque

def _datum_to_str(val: Any) -> str:
    if type(val) == bool:
        return '#t' if val else '#f'

    if _is_collection(val):
        sl = ' '.join(_datum_to_str(el) for el in val[1])

        if val[0] in ['list', 'pair']:
            return '(%s)' % sl
        elif val[0] == 'vector':
            return '#(%s)' % sl
        elif val[0] == 'bytevector':
            return '#u8(%s)' % sl

    if type(val) == list and len(val) == 2 and \
        val[0] == 'quote' and type(val[1]) == list and \
        len(val[1]) == 1:
        return '(quote %s)' % _datum_to_str(val[1][0])

    return str(val)

def _number_exactness(val: Any) -> bool | None:
    if type(val) == int:
        return True

    if type(val) == float:
        return False

    if isinstance(val, Number):
        return val.exact

    if type(val) == Datum:
        return _number_exactness(val.val)

    return None

class Output(ABC):
    def __init__(self, val: Any):
        self._val = val

    @property
    def val(self) -> Any:
        return self._val

    @override
    def __str__(self) -> str:
        pass

    @override
    def __hash__(self) -> int:
        return id(self)

    @override
    def __eq__(self, val: Any) -> bool:
        return self.__hash__() == val.__hash__()

class Boolean(Output):
    @override
    def __str__(self) -> str:
        return '#t' if self.val else '#f'

class Number(Output):
    def __init__(self, val: int | float, exact: bool):
        super().__init__(val)
        self._exact = exact

    @property
    def exact(self) -> bool:
        return self._exact

class ExactDouble(Number):
    def __init__(self, num: int, den: int):
        super().__init__(num / den, True)
        self._num = num
        self._den = den

    @property
    def num(self) -> int:
        return self._num

    @property
    def den(self) -> int:
        return self._den

    @override
    def __str__(self) -> str:
        return '%d/%d' % (self.num, self.den)

class InexactDouble(Number):
    def __init__(self, num: float):
        super().__init__(num, False)

    @override
    def __str__(self) -> str:
        return str(self.val)

class ExactInteger(Number):
    def __init__(self, num: int):
        super().__init__(num, True)

    @override
    def __str__(self) -> str:
        return str(self.val)

class Datum(Output):
    @override
    def __str__(self) -> str:
        return _datum_to_str(self.val)

def _arith_op(interp: Interp, el: Any) -> (Any, bool):
    if type(el) == list:
        val = interp.exec(el)
        exa = _number_exactness(val)

        if exa == None:
            raise CoreRuntimeError('number expected.')

        if type(val) == ExactDouble:
            return Frac(val.num, val.den), True

        return Frac(val.val) if exa else float(val.val), exa

    if type(el) not in [int, float]:
        raise CoreRuntimeError('number expected.')

    return Frac(el) if type(el) == int else el, type(el) == int

def _arith_res(val: Any, exa: bool) -> Number:
    if not exa:
        return InexactDouble(float(val))

    if type(val) == Frac:
        return ExactInteger(val.num) if val.den == 1 else ExactDouble(val.num, val.den)

    return ExactInteger(val)

def _pyscheme_def_display(interp: Interp, args: list) -> None:
    if len(args[1]) != 1:
        raise CoreRuntimeError('\'display\' requires at exactly 1 parameter.')

    result = args[1][0]

    if type(result) == list:
        result = Datum(result) if _is_collection(result) else interp.exec(result)
    elif type(result) == bool:
        result = '#t' if result else '#f'
    elif type(result) == str:
        if result in bproc:
            result = '<proc: \'%s\'>' % result
        elif result in bmacro:
            result = '<macro: \'%s\'>' % result
    elif type(result) in [Char, String]:
        result = result.value
    elif type(result) == Frac:
        result = ExactDouble(result.num, result.den)

    sys.stdout.write(str(result))

def _pyscheme_def_newline(interp: Interp, args: list) -> None:
    if len(args[1]) != 0:
        raise CoreRuntimeError('\'newline\' takes no parameter.')

    sys.stdout.write('\n')

def _pyscheme_def_plus(interp: Interp, args: list) -> Number:
    res = Frac(0)
    exa = True

    for el in args[1]:
        val, ev = _arith_op(interp, el)
        exa = exa and ev
        res += val

    return _arith_res(res, exa)

def _pyscheme_def_minus(interp: Interp, args: list) -> Number:
    if len(args[1]) == 0:
        raise CoreRuntimeError('need at least 1 parameter.')

    if len(args[1]) == 1:
        tmp, exa = _arith_op(interp, args[1][0])
        return _arith_res(-tmp, exa)

    res, exa = _arith_op(interp, args[1][0])

    for el in args[1][1:]:
        val, ev = _arith_op(interp, el)
        exa = exa and ev
        res -= val

    return _arith_res(res, exa)

def _pyscheme_def_star(interp: Interp, args: list) -> Number:
    res = Frac(1)
    exa = True

    for el in args[1]:
        val, ev = _arith_op(interp, el)
        exa = exa and ev
        res *= val

    return _arith_res(res, exa)

def _pyscheme_def_slash(interp: Interp, args: list) -> Number:
    def _op(el: Any) -> tuple[Any, bool]:
        if type(el) == list:
            val = interp.exec(el)
            exa = _number_exactness(val)

            if exa == None:
                raise CoreRuntimeError('number expected.')

            return val.val, exa

        if type(el) not in [int, float]:
            return CoreRuntimeError('number expected.')

        return el, type(el) == int

    if len(args[1]) == 0:
        raise CoreRuntimeError('need at least 1 parameter.')

    if len(args[1]) == 1:
        tmp, exa = _op(args[1][0])

        if tmp == 0:
            raise CoreRuntimeError('division by zero.')

        result = 1 / tmp
    else:
        result, exa = _op(args[1][0])

        for el in args[1][1:]:
            div, ediv = _op(el)

            if div == 0:
                raise CoreRuntimeError('division by zero.')

            exa = exa and ediv
            result /= div

    if not exa:
        return InexactDouble(result)

    num, den = _ieee754_ldff(result)
    return ExactInteger(num) if den == 1 else ExactDouble(num, den)

def _pyscheme_def_pred_equal(interp: Interp, args: list) -> bool:
    result = True

    # check all elements in the args
    # list, make sure all elems is
    # a number or expr.
    for el in args[1]:
        if type(el) not in [int, float, list]:
            raise CoreRuntimeError('number or proc/macro call expected.')

    for i in range(len(args[1])):
        if i == 0:
            continue

        a = args[1][i-1]
        b = args[1][i]

        a = a if type(a) in [int, float] else interp.exec(a).val
        b = b if type(b) in [int, float] else interp.exec(b).val

        if a != b:
            return Boolean(False)

    return Boolean(result)

def _pyscheme_def_pred_exact(interp: Interp, args: list) -> Output:
    if len(args[1]) != 1:
        raise CoreRuntimeError('need an exactly 1 parameter')

    arg = args[1][0]
    arg = interp.exec(arg) if type(arg) == list else arg

    return Boolean(_number_exactness(arg) is True)

def _pyscheme_def_pred_inexact(interp: Interp, args: list) -> Output:
    if len(args[1]) != 1:
        raise CoreRuntimeError('need an exactly 1 parameter')

    arg = args[1][0]
    arg = interp.exec(arg) if type(arg) == list else arg

    return Boolean(_number_exactness(arg) is False)

def _pyscheme_def_quote(interp: Interp, args: list) -> Datum:
    if len(args[1]) != 1:
        raise CoreRuntimeError('\'quote\' requires exactly 1 parameter.')

    return Datum(args[1][0])

builtins = dict([
    ('display', _pyscheme_def_display),
    ('newline', _pyscheme_def_newline),
    ('+', _pyscheme_def_plus),
    ('-', _pyscheme_def_minus),
    ('*', _pyscheme_def_star),
    ('/', _pyscheme_def_slash),
    ('=', _pyscheme_def_pred_equal),
    ('exact?', _pyscheme_def_pred_exact),
    ('inexact?', _pyscheme_def_pred_inexact),
    ('quote', _pyscheme_def_quote)
])
