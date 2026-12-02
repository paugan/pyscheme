from abc import ABC
from typing import List

ROOT = 1
PROC_CALL = 2

class Ast(ABC):
    def __init__(self, ntype: int, value: Any = None):
        self._ntype: int = ntype
        self._value: Any = value
        self._childs: List[Ast] = []

    def ntype(self) -> int:
        return self._ntype

    def value(self) -> Any:
        return self._value

    def childs(self) -> List[Ast]:
        return self._childs

    def add(self, value: Ast) -> None:
        self._childs.append(value)

    def __str__(self) -> str:
        pass

class Root(Ast):
    def __init__(self):
        super().__init__(ROOT, None)

    @override
    def __str__(self) -> str:
        return '(root)'

class ProcCall(Ast):
    def __init__(self, value: str):
        super().__init__(PROC_CALL, value)

    @override
    def __str__(self) -> str:
        return '(proc-call)'
