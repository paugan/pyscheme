from typing import List, Optional

from pyscheme.ast import (
    Ast,
    Root
)

from pyscheme.node import (
    Node
    OPEN_PARENTHESIS as NODE_OPAREN,
    CLOSE_PARENTHESIS as NODE_CPAREN,
    APOSTROPHE as NODE_APOS,
)

# (+ 1 2)

class Parser:
    def __init__(self, tokens: List[Node]):
        self._pos: int = 0
        self._tokens: List[Node] = tokens
        self._ast = Root()

    def ast(self) -> Ast:
        return self._ast

    def parse(self) -> None:
        while True:
            if self._is_eot():
                break

            if self._current().ntype() == NODE_OPAREN:
                self._parse_macro_or_proc_call()
                continue

            self._advance()

    def _is_eot(self, depth: int = 0) -> bool:
        return True if self._pos + depth >= len(self._tokens) else False

    def _current(self) -> Optional[Node]:
        return None if self._is_eot() else self._tokens[self._pos]

    def _peek(self, depth: int = 1) -> Optional[Node]:
        if self._is_eot(depth=depth):
            return None

        return self._tokens[self._pos + depth]

    def _advance(self) -> None:
        self._pos += 1

    def _parse_macro_or_proc_call(self) -> None:
        start = self._current().ntype()
        ntok = self._peek()

        if ntok != None and ntok.ntype() == NODE_CPAREN:
            self._advance()
            self._advance()
            return None

        self._advance()

        while True:
            if self._is_eot() or \
                self._current().ntype() == NODE_CPAREN:
                break

            if self._current().ntype() == NODE_OPAREN:
                self._parse_macro_or_proc_call()
                continue

            if self._current().ntype() == NODE_APOS and \
                (self._peek() != None and self._peek().ntype() == NODE_OPAREN):
                self._parse_list()
                continue
