import sys

from pyscheme.error import RuntimeError as CoreRuntimeError

bproc = [
    'display', 'newline',
    '+', '-'
]

bmacro = ['define']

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

    sys.stdout.write(str(result))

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

builtins = dict([
    ('display', _pyscheme_def_display),
    ('newline', _pyscheme_def_newline),
    ('+', _pyscheme_def_plus),
    ('-', _pyscheme_def_minus)
])
