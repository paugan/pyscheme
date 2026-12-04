from collections import deque
from typing import List, Optional

from pyscheme.ast import (
    Ast,
    Root,
    ProcOrMacroCall,
    Pair,
    List
)

from pyscheme.node import (
    Node,
    OPEN_PARENTHESIS as NODE_OPAREN,
    CLOSE_PARENTHESIS as NODE_CPAREN,
    IDENTIFIER as NODE_IDENT,
    APOSTROPHE as NODE_APOS,
    NUMBER_LITERAL as NODE_NUMBER_LITERAL,
    STRING_LITERAL as NODE_STRING_LITERAL
)

class Parser:
    def __init__(self, tokens: List[Node]):
        self._pos: int = 0
        self._tokens: List[Node] = tokens
        self._root: Ast = Root()

    @property
    def root(self) -> Ast:
        return self._root

    def parse(self) -> None:
        while True:
            if self._is_eot():
                break

            if self._current().ntype() == NODE_OPAREN:
                self._root.add(self._parse_macro_or_proc_call())
                continue

            if self._current().ntype() == NODE_APOS and \
                (self._peek() != None and self._peek().ntype() == NODE_OPAREN):
                self._root.add(self._parse_list())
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

    def _parse_macro_or_proc_call(self) -> Ast | None:
        start = self._current().ntype()
        ntok = self._peek()

        if ntok != None and ntok.ntype() == NODE_CPAREN:
            self._advance()
            self._advance()
            return None

        self._advance()

        pcall = ProcOrMacroCall()

        if self._current().ntype() == NODE_IDENT:
            pcall.value = self._current().value()
            self._advance()
        elif self._current().ntype() == NODE_OPAREN:
            pcall.value = self._parse_macro_or_proc_call()

        while True:
            if self._is_eot() or \
                self._current().ntype() == NODE_CPAREN:
                self._advance()
                break

            if self._current().ntype() == NODE_OPAREN:
                pcall.add(self._parse_macro_or_proc_call())
                continue

            if self._current().ntype() == NODE_APOS and \
                (self._peek() != None and self._peek().ntype() == NODE_OPAREN):
                self._advance()
                pcall.add(self._parse_list())
                continue

            if self._current().ntype() == NODE_STRING_LITERAL or \
                self._current().ntype() == NODE_NUMBER_LITERAL or \
                self._current().ntype() == NODE_IDENT:
                pcall.add(self._current().value())
                self._advance()
                continue

            self._advance()

        return pcall

    def _parse_list(self) -> Ast:
        start = self._current().ntype()
        ntok = self._peek()

        if ntok != None and ntok.ntype() == NODE_CPAREN:
            self._advance()
            self._advance()
            return List([])

        self._advance()

        plist = []

        while True:
            if self._is_eot() or \
                self._current().ntype() == NODE_CPAREN:
                self._advance()
                break

            if self._current().ntype() == NODE_APOS and \
                (self._peek() != None and self._peek().ntype() == NODE_OPAREN):
                self._advance()
                plist.append(self._parse_list())
                continue

            if self._current().ntype() == NODE_STRING_LITERAL or \
                self._current().ntype() == NODE_NUMBER_LITERAL or \
                self._current().ntype() == NODE_IDENT:
                plist.append(self._current().value())
                self._advance()
                continue

            self._advance()

        return List(plist)
