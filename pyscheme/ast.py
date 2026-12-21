from abc import ABC
from collections import deque
from typing import List, override

ROOT = 1
PROC_OR_MACRO_CALL = 2
PAIR = 3
LIST = 4
VECTOR = 5
BYTEVECTOR = 6

class Ast(ABC):
    def __init__(self, ntype: int, value: Any = None):
        self._ntype: int = ntype
        self._value: Any = value
        self._childs: List[Ast] = []

    @property
    def ntype(self) -> int:
        return self._ntype

    @property
    def value(self) -> Any:
        return self._value

    @value.setter
    def value(self, value: Any) -> None:
        self._value = value

    @property
    def childs(self) -> List[Ast]:
        return self._childs

    def add(self, value: Ast) -> None:
        self._childs.append(value)

    def listify(self) -> list:
        def lfunc(x: Any) -> Any:
            if type(x) in [int, str, float, bool]:
                return x

            return x.listify() if isinstance(x, Ast) else None

        return list(map(lambda x: lfunc(x), self.childs))

    def __str__(self) -> str:
        pass

class Root(Ast):
    def __init__(self):
        super().__init__(ROOT, None)

    @override
    def __str__(self) -> str:
        return '(root)'

class ProcOrMacroCall(Ast):
    def __init__(self, value: Any = None):
        super().__init__(PROC_OR_MACRO_CALL, value)

    @override
    def listify(self) -> list:
        def lfunc(x: Any) -> Any:
            if type(x) in [str, int, float, bool]:
                return x

            return x.listify() if isinstance(x, Ast) else None

        return [lfunc(self.value), super().listify()]

    @override
    def __str__(self) -> str:
        return '(proc-call)'

class Collection(Ast):
    @override
    def listify(self) -> deque:
        def lfunc(x: Any) -> Any:
            if type(x) in [str, int, float, bool]:
                return x

            return x.listify() if isinstance(x, Ast) else None

        if self.ntype == LIST:
            tbuf = 'list'
        elif self.ntype == PAIR:
            tbuf = 'pair'
        elif self.ntype == VECTOR:
            tbuf = 'vector'
        elif self.ntype == BYTEVECTOR:
            tbuf = 'bytevector'

        return [
            tbuf,
            deque(map(lambda x: lfunc(x), self.value))
        ]

class Pair(Collection):
    def __init__(self, value: list):
        super().__init__(PAIR, value)

    @override
    def __str__(self) -> str:
        return '(pair)'

class List(Collection):
    def __init__(self, value: list):
        super().__init__(LIST, value)

    @override
    def __str__(self) -> str:
        return '(list)'

class Vector(Collection):
    def __init__(self, value: list):
        super().__init__(VECTOR, value)

    @override
    def __str__(self) -> str:
        return '(vector)'

class Bytevector(Collection):
    def __init__(self, value: list):
        super().__init__(BYTEVECTOR, value)

    @override
    def __str__(self) -> str:
        return '(bytevector)'
