from typing import Any
from pyscheme.builtins import builtins
from pyscheme.error import RuntimeError as CoreRuntimeError

class Interp:
    def __init__(self, tree: list):
        self.flist = builtins
        self.tree = tree

    def run(self) -> None:
        for el in self.tree:
            self.exec(el)

    def exec(self, elem: list) -> Any:
        try:
            return self.flist[elem[0]](self, elem)
        except KeyError as _:
            raise CoreRuntimeError(
                'no proc/macro named (%s)' % elem[0]
            ) from None
