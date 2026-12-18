import sys
import struct

from abc import ABC
from fractions import Fraction
from typing import Any, override
from pyscheme.error import RuntimeError as CoreRuntimeError

bproc = [
    'display', 'newline', '+',
    '-', '*', '/',
    '='
]

bmacro = ['define']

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

FP_DMAX = 1000000

def _ieee754_ldff(x: float) -> (int, int):
    a, b = _ieee754_fte(x)
    return _ieee754_lde(a, b, FP_DMAX)

class Output(ABC):
    def __init__(self, val: Any):
        self._val = val

    @property
    def val(self) -> Any:
        return self._val

    def __str__(self) -> str:
        pass

class Boolean(Output):
    @override
    def __str__(self) -> str:
        return '#t' if self.val else '#f'

class ExactNumber(Output):
    def __init__(self, num: int, den: int):
        super().__init__(num / den)
        self._num = num
        self._den = den

    @property
    def num(self) -> int:
        return self._num

    @property
    def den(self) -> int:
        return self._den

    def _normalize(self) -> str:
        if self.den % self.num == 0:
            return '%d/%d' % (1, int(self.den / self.num))

        return '%d/%d' % (self.num, self.den)

    @override
    def __str__(self) -> str:
        return self._normalize()

class InexactNumber(Output):
    @override
    def __str__(self) -> str:
        return str(self.val)

def _pyscheme_tf_out(*args, **kwargs) -> Output:
    def _check_types(elts: list, ltypes: [type]) -> bool:
        ret = True

        for el in elts:
            ret = type(el) in ltypes

            if ret == False:
                break

        return ret

    if type(args[0]) == bool:
        return Boolean(args[0])
    elif len(args) > 0 and _check_types(args, [int, float]) == True:
        if 'exact' in kwargs and type(kwargs['exact']) == bool:
            if kwargs['exact']:
                return ExactNumber(args[0], args[1])
            else:
                return InexactNumber(args[0])
        else:
            return InexactNumber(args[0])

    return None

def _pyscheme_def_display(interp: Interp, args: list) -> None:
    if len(args[1]) != 1:
        raise CoreRuntimeError('\'display\' requires at exactly 1 parameter.')

    result = args[1][0]

    if type(result) == list:
        result = interp.exec(result)
    elif type(result) == str:
        if result in bproc:
            result = '(proc: \'%s\')' % result
        elif result in bmacro:
            result = '(macro: \'%s\')' % result

    fform = _pyscheme_tf_out(result)
    fform = result if fform == None else fform

    sys.stdout.write(str(fform))

def _pyscheme_def_newline(interp: Interp, args: list) -> None:
    if len(args[1]) != 0:
        raise CoreRuntimeError('\'newline\' takes no parameter.')

    sys.stdout.write('\n')

def _pyscheme_def_plus(interp: Interp, args: list) -> int | float:
    result = 0

    for el in args[1]:
        if type(el) == list:
            result += interp.exec(el)
            continue

        if type(el) not in [int, float]:
            raise CoreRuntimeError('number expected.')

        result += el

    return result

def _pyscheme_def_minus(interp: Interp, args: list) -> int | float:
    if len(args[1]) == 0:
        raise CoreRuntimeError('need at least 1 parameter.')

    result = 0

    if len(args[1]) == 1:
        return -args[1][0]

    for i in range(len(args[1])):
        if i == 0:
            result = args[1][i]
            continue

        if type(args[1][i]) == list:
            result -= interp.exec(args[1][i])
            continue

        if type(args[1][i]) not in [int, float]:
            raise CoreRuntimeError('number expected.')

        result -= args[1][i]

    return result

def _pyscheme_def_star(interp: Interp, args: list) -> int | float:
    result = 1

    for el in args[1]:
        if type(el) == list:
            result *= interp.exec(el)
            continue

        if type(el) not in [int, float]:
            raise CoreRuntimeError('number expected.')

        result *= el

    return result

def _pyscheme_def_slash(interp: Interp, args: list) -> int | float:
    result = 1

    if len(args[1]) == 1:
        tmp = args[1][0]

        if type(tmp) == list:
            tmp = interp.exec(tmp)
        elif type(tmp) not in [int, float]:
            raise CoreRuntimeError('number expected.')

        if tmp == 0:
            raise CoreRuntimeError('division by zero.')

        '''frac = Fraction() \
            .from_float(result / tmp) \
            .limit_denominator()'''

        frac = _ieee754_ldff(result / tmp)

        return _pyscheme_tf_out(
            frac[0],
            frac[1],
            exact=True
        )

    for i in range(len(args[1])):
        if i == 0:
            result = args[1][i]
            continue

        if type(args[1][i]) == list:
            result /= interp.exec(args[1][i])
            continue

        if type(args[1][i]) not in [int, float]:
            raise CoreRuntimeError('number expected.')

        if args[1][i] == 0:
            raise CoreRuntimeError('division by zero.')

        result /= args[1][i]

    '''frac = Fraction \
        .from_float(result) \
        .limit_denominator()'''

    frac = _ieee754_ldff(result)

    return _pyscheme_tf_out(
        frac[0],
        frac[1],
        exact=True
    )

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

        a = a if type(a) in [int, float] else interp.exec(a)
        b = b if type(b) in [int, float] else interp.exec(b)

        if a != b:
            return False

    return result

builtins = dict([
    ('display', _pyscheme_def_display),
    ('newline', _pyscheme_def_newline),
    ('+', _pyscheme_def_plus),
    ('-', _pyscheme_def_minus),
    ('*', _pyscheme_def_star),
    ('/', _pyscheme_def_slash),
    ('=', _pyscheme_def_pred_equal)
])
