from typing import Any
from pyscheme.builtins import builtins

class Interp:
    def __init__(self, tree: list):
        self.flist = builtins
        self.tree = tree

    def run(self) -> None:
        for el in self.tree:
            self.exec(el)

    def exec(self, elem: list) -> None:
        match elem[0]:
            case 'display':
                return self.flist['display'](self, elem)
            case 'newline':
                return self.flist['newline'](self, elem)
            case '+':
                return self.flist['+'](self, elem)
            case '-':
                return self.flist['-'](self, elem)
            case '*':
                return self.flist['*'](self, elem)
            case '/':
                return self.flist['/'](self, elem)
            case '=':
                return self.flist['='](self, elem)
