from collections import deque

from typing import (
    Any,
    Optional,
    List as TypeList
)

from pyscheme.ast import (
    Ast,
    Collection,
    Root,
    ProcOrMacroCall,
    Pair,
    List,
    Vector,
    Bytevector,
    Char,
    String
)

from pyscheme.error import (
    MalformedBytevectorError,
    MalformedExpressionError,
    MalformedCollectionError
)

from pyscheme.node import (
    Node,
    OPEN_PARENTHESIS as NODE_OPAREN,
    CLOSE_PARENTHESIS as NODE_CPAREN,
    IDENTIFIER as NODE_IDENT,
    APOSTROPHE as NODE_APOS,
    NUMBER_LITERAL as NODE_NUMBER_LITERAL,
    STRING_LITERAL as NODE_STRING_LITERAL,
    BOOLEAN_LITERAL as NODE_BOOLEAN_LITERAL,
    HASH as NODE_HASH,
    CHAR_CONST as NODE_CHAR_CONST
)

class Parser:
    def __init__(self, tokens: TypeList[Node]):
        self._pos: int = 0
        self._tokens: TypeList[Node] = tokens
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

            if self._current().ntype() == NODE_CPAREN:
                raise MalformedExpressionError('unexpected \')\'.')

            if self._current().ntype() == NODE_APOS:
                self._root.add(self._parse_quoted_datum())
                continue

            if self._current().ntype() == NODE_HASH:
                self._root.add(self._parse_datum())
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

    def _fallback(self) -> None:
        self._pos -= 1

    def _atom_value(self) -> Any:
        if self._current().ntype() == NODE_STRING_LITERAL:
            return String(self._current().value())

        if self._current().ntype() == NODE_CHAR_CONST:
            return Char(self._current().value())

        return self._current().value()

    def _parse_datum(self) -> Any:
        # datum context. a quote here is data, so
        # 'x reads as the pmcall (quote x) and becomes
        # a ProcOrMacroCall node. recursing here is
        # what allows '', ''', '''', ... to nest to
        # any depth.
        if self._is_eot():
            raise MalformedExpressionError(
                'unexpected end of input, expected a datum.'
            )

        ntype = self._current().ntype()

        if ntype == NODE_APOS:
            self._advance()

            pcall = ProcOrMacroCall('quote')
            pcall.add(self._parse_datum())
            return pcall

        if ntype == NODE_OPAREN:
            return self._parse_list()

        if ntype == NODE_HASH:
            ntok = self._peek()

            if ntok != None and ntok.ntype() == NODE_OPAREN:
                self._advance()
                return self._parse_vector()

            if ntok != None and \
                ntok.ntype() == NODE_IDENT and ntok.value() == 'u8':
                self._advance()

                if self._peek() != None and \
                    self._peek().ntype() == NODE_OPAREN:
                    self._advance()
                    return self._parse_bytevector()
                else:
                    raise MalformedBytevectorError(
                        'invalid bytevector decl syntax.'
                    )

            raise MalformedExpressionError('invalid # syntax.')

        tlist = [
            NODE_STRING_LITERAL, NODE_NUMBER_LITERAL,
            NODE_BOOLEAN_LITERAL, NODE_CHAR_CONST,
            NODE_IDENT
        ]

        if ntype in tlist:
            value = self._atom_value()
            self._advance()
            return value

        raise MalformedExpressionError('unexpected token, expected a value.')

    def _parse_quoted_datum(self) -> Any:
        # expr context. the outermost ' is consumed here
        # and the datum after it is the value, so '(10 20)
        # still becomes List([10 20]), while ''''(10 20)
        # becomes List(['quote', List(['quote', List(['quote',
        # List([10, 20])])])]).
        self._advance()

        pcall = ProcOrMacroCall('quote')
        pcall.add(self._parse_datum())
        return pcall

    def _parse_macro_or_proc_call(self) -> Ast | None:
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

        if pcall.value == 'quote':
            # (quote <datum>) is the longhand form of
            # '<datum>, so parse its argument as a datum
            # and return that datum, matching _parse_quoted_datum().
            # this makes (quote (quote (10 20))) and ''(10 20) agree.
            if self._is_eot() or \
                self._current().ntype() == NODE_CPAREN:
                raise MalformedExpressionError(
                    'quote expects exactly one datum.'
                )

            datum = self._parse_datum()

            if self._is_eot() or \
                self._current().ntype() != NODE_CPAREN:
                raise MalformedExpressionError(
                    'quote expects exactly one datum.'
                )

            self._advance()
            pcall.add(datum)

            return pcall

        tlist = [
            NODE_STRING_LITERAL, NODE_NUMBER_LITERAL,
            NODE_BOOLEAN_LITERAL, NODE_CHAR_CONST,
            NODE_IDENT
        ]

        while True:
            if self._is_eot() or \
                self._current().ntype() == NODE_CPAREN:
                self._advance()
                break

            if self._current().ntype() == NODE_OPAREN:
                pcall.add(self._parse_macro_or_proc_call())
                continue

            if self._current().ntype() == NODE_APOS:
                pcall.add(self._parse_quoted_datum())
                continue

            if self._current().ntype() == NODE_HASH:
                pcall.add(self._parse_datum())
                continue

            if self._current().ntype() in tlist:
                pcall.add(self._atom_value())
                self._advance()
                continue

            self._advance()

        if self._is_eot():
            while self._is_eot():
                self._fallback()
        else:
            self._fallback()

        if self._current().ntype() != NODE_CPAREN:
            raise MalformedExpressionError('missing closing parenthesis')

        self._advance()

        return pcall

    def _parse_list(self) -> Collection:
        ntok = self._peek()

        if ntok != None and ntok.ntype() == NODE_CPAREN:
            self._advance()
            self._advance()
            return List([])

        self._advance()

        plist = []

        tlist = [
            NODE_STRING_LITERAL, NODE_NUMBER_LITERAL,
            NODE_BOOLEAN_LITERAL, NODE_CHAR_CONST,
            NODE_IDENT
        ]

        while True:
            if self._is_eot():
                raise MalformedExpressionError(
                    'missing closing parenthesis.'
                )

            if self._current().ntype() == NODE_CPAREN:
                self._advance()
                break

            if self._current().ntype() == NODE_OPAREN:
                plist.append(self._parse_list())
                continue

            if self._current().ntype() in [NODE_APOS, NODE_HASH]:
                # datum context: keep the quoted or hash-prefixed
                # datum (vector, bytevector) as data.
                plist.append(self._parse_datum())
                continue

            if self._current().ntype() in tlist:
                plist.append(self._atom_value())
                self._advance()
                continue

            self._advance()

        def _is_all_dots(buf: Any) -> bool:
            if type(buf) != str:
                return False

            return buf == '.' * len(buf) and len(buf) > 0

        if (len(plist) == 3 and _is_all_dots(plist[1])) or \
            (len(plist) > 3 and _is_all_dots(plist[-2])):
            return Pair(plist)

        if plist and (_is_all_dots(plist[0]) or _is_all_dots(plist[-1])):
            return List(plist)

        for el in plist:
            if _is_all_dots(el):
                raise MalformedCollectionError('Incomplete pair form')

        return List(plist)

    def _parse_vector(self) -> Collection:
        ntok = self._peek()

        if ntok != None and ntok.ntype() == NODE_CPAREN:
            self._advance()
            self._advance()
            return Vector([])

        self._advance()

        plist = []

        tlist = [
            NODE_STRING_LITERAL, NODE_NUMBER_LITERAL,
            NODE_BOOLEAN_LITERAL, NODE_CHAR_CONST,
            NODE_IDENT
        ]

        while True:
            if self._is_eot():
                raise MalformedExpressionError(
                    'missing closing parenthesis.'
                )

            if self._current().ntype() == NODE_CPAREN:
                self._advance()
                break

            if self._current().ntype() == NODE_OPAREN:
                plist.append(self._parse_list())
                continue

            if self._current().ntype() in [NODE_APOS, NODE_HASH]:
                # datum context: keep the quoted or hash-prefixed
                # datum (vector, bytevector) as data.
                plist.append(self._parse_datum())
                continue

            if self._current().ntype() in tlist:
                plist.append(self._atom_value())
                self._advance()
                continue

            self._advance()

        return Vector(plist)

    def _parse_bytevector(self) -> Collection:
        ntok = self._peek()

        if ntok != None and ntok.ntype() == NODE_CPAREN:
            self._advance()
            self._advance()
            return Bytevector([])

        self._advance()

        plist = []

        while True:
            if self._is_eot():
                raise MalformedExpressionError(
                    'missing closing parenthesis.'
                )

            if self._current().ntype() == NODE_CPAREN:
                self._advance()
                break

            ntype = self._current().ntype()
            value = self._current().value()

            if ntype != NODE_NUMBER_LITERAL or \
                type(value) != int or (type(value) == int and value > 255):
                raise MalformedBytevectorError(
                    'bvec value must be a 8-bit unsigned integer'
                )

            plist.append(value)
            self._advance()

        return Bytevector(plist)
