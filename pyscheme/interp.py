from typing import Any

from pyscheme.ast import (Char, String)
from pyscheme.builtins import builtins
from pyscheme.decorator import lru_cache
from pyscheme.error import RuntimeError as CoreRuntimeError

__all__ = ['Interp']
__impure__ = ['display', 'newline', 'define', 'set!']

def _is_ident_pure(elts: Any) -> bool:
    if type(elts) != list or len(elts) != 2:
        return False

    ident, args = elts

    if type(ident) != str or ident in __impure__:
        return False

    if type(args) != list:
        return False

    for arg in args:
        if type(arg) == list and not _is_ident_pure(arg):
            return False

        if type(arg) not in (int, float, bool, Char, String):
            return False

    return True

class Interp:
    def __init__(self, tree: list):
        self._flist = builtins
        self._tree = tree
        self._cached_exec = lru_cache(1 << 12, typed=True)(self._exec)

    def run(self) -> None:
        for el in self._tree:
            self.exec(el)

    def exec(self, elts: list) -> Any:
        if _is_ident_pure(elts):
            return self._cached_exec(elts)

        return self._exec(elts)

    def _exec(self, elts: list) -> Any:
        try:
            return self._flist[elts[0]](self, elts)
        except KeyError as _:
            raise CoreRuntimeError(
                'no proc/macro named (%s)' % elts[0]
            ) from None
