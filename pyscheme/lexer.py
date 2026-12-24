import re
import string
from typing import List

from pyscheme.builtins import Frac

from pyscheme.error import (
    MalformedFloatingPointError,
    UnterminatedStringLiteralError,
    UnterminatedPipeScopedIdentifier,
    MalformedHexadecimalEscape,
    UnterminatedBlockCommentError,
    InvalidCharacterConstantError,
    MalformedExactNumberError
)

from pyscheme.node import (
    Node,
    OpenParenthesis,
    CloseParenthesis,
    Identifier,
    StringLiteral,
    NumberLiteral,
    PipeScopedIdentifier,
    Directive,
    LineComment,
    BlockComment,
    Apostrophe,
    Backquote,
    Comma,
    Shell,
    OpenSquareBrace,
    CloseSquareBrace,
    OpenCurlyBrace,
    CloseCurlyBrace,
    BooleanLiteral,
    CharConst,
    Hash
)

class Lexer:
    def __init__(self, buf: str):
        self._buf: str = buf
        self._pos: int = 0
        self._tokens: List[Node] = []

    def lex(self) -> None:
        while True:
            if self._is_eof():
                break

            if self._current() == '(':
                self._match_open_parenthesis()
                continue

            if self._current() == ')':
                self._match_close_parenthesis()
                continue

            if self._current() == '"':
                self._match_string_literal()
                continue

            if self._is_digit():
                self._match_number_literal()
                continue

            if self._current() == '|':
                self._match_pipe_scoped_identifier()
                continue

            if self._current() == '.':
                if self._peek() in string.digits:
                    self._match_number_literal()
                    continue

            if self._current() == '+' or self._current() == '-':
                if self._peek() in string.digits or \
                    (self._peek() == '.' and self._peek(depth=2) in string.digits):
                    self._match_number_literal()
                    continue

            if self._current() == '#':
                if self._peek() == '!':
                    self._advance()
                    self._advance()
                    self._match_directive()
                    continue

                if self._peek() == '|':
                    self._match_block_comment()
                    continue

                if (self._peek() == 't' or self._peek() == 'f'):
                    self._advance()
                    self._match_boolean_literal()
                    continue

                if self._peek() == '\\':
                    self._advance()
                    self._advance()
                    self._match_character_constant()
                    continue

                self._match_hash()
                continue

            if self._current() == ';':
                self._advance()
                self._match_line_comment()
                continue

            if self._current() == '\'':
                self._match_apostrophe()
                continue

            if self._current() == '`':
                self._match_backquote()
                continue

            if self._current() == ',':
                self._match_comma()
                continue

            if self._current() == '@':
                self._match_shell()
                continue

            if self._current() == '[':
                self._match_open_square_brace()
                continue

            if self._current() == ']':
                self._match_close_square_brace()
                continue

            if self._current() == '{':
                self._match_open_curly_brace()
                continue

            if self._current() == '}':
                self._match_close_curly_brace()
                continue

            if self._is_identifier():
                self._match_identifier()
                continue

            self._advance()

    def tokens(self) -> List[Node]:
        return self._tokens

    def _is_eof(self) -> bool:
        return self._pos >= len(self._buf)

    def _current(self) -> str | None:
        return None if self._is_eof() else self._buf[self._pos]

    def _peek(self, depth: int = 1) -> str | None:
        if self._pos + depth >= len(self._buf):
            return None

        return self._buf[self._pos + depth]

    def _peek_range(self, length: int = 1) -> str | None:
        if self._pos + length >= len(self._buf):
            return None

        return self._buf[self._pos:self._pos + length]

    def _is_digit(self) -> bool:
        return self._current() in string.digits

    def _is_hexdigit(self) -> bool:
        return self._current() in string.hexdigits

    def _is_identifier(self) -> bool:
        return self._current() in ''.join([
            string.digits,
            string.ascii_lowercase,
            string.ascii_uppercase,
            '!$%&*+-./:<=>?@^_~'
        ])

    def _advance(self, by: int = 1) -> None:
        self._pos += by

    def _match_open_parenthesis(self) -> None:
        self._tokens.append(OpenParenthesis())
        self._advance()

    def _match_close_parenthesis(self) -> None:
        self._tokens.append(CloseParenthesis())
        self._advance()

    def _match_string_literal(self) -> None:
        start = self._current()

        # if peeked next character is equal to dquote
        # then advance bufptr by 2 and give empty string
        # as a parameter for 'StringLiteral' constructor.
        if self._peek() == start:
            self._advance()
            self._advance()
            self._tokens.append(StringLiteral(''))
            return None

        self._advance()

        buf, end = '', ''

        while True:
            if self._is_eof():
                break

            if self._current() == start:
                end = self._current()
                self._advance()
                break

            buf += self._current()
            self._advance()

        if end != start:
            raise UnterminatedStringLiteralError('unterminated string literal')

        self._tokens.append(StringLiteral(buf))

    def _match_number_literal(self) -> None:
        buf = self._current()
        neg, signed = False, False

        if buf in ['+', '-']:
            neg = True if buf == '-' else False
            signed = True

        if signed:
            self._advance()
            buf = self._current()

        cdot = 0 if self._is_digit() else 1
        csla = 0

        self._advance()

        while True:
            if self._is_eof() or \
                (not self._is_digit() and self._current() not in ['.', '/']):
                break

            if self._current() == '.':
                cdot += 1

            if self._current() == '/':
                csla += 1

            buf += self._current()
            self._advance()

        if cdot > 1:
            raise MalformedFloatingPointError('malformed floating-point number.')

        if csla > 1:
            raise MalformedExactNumberError('malformed exact number error.')

        if csla == 1 and not bool(re.fullmatch(r'^\d+/\d+$', buf)):
            raise MalformedExactNumberError('malformed exact number error.')

        if csla == 1:
            num = Frac(*list(map(lambda x: int(x), buf.split('/'))))
        else:
            num = int(buf) if '.' not in buf else float(buf)

        self._tokens.append(NumberLiteral(num if not neg else -num))

    def _match_identifier(self) -> None:
        buf = self._current()

        self._advance()

        while True:
            if self._is_eof() or not self._is_identifier():
                break

            buf += self._current()
            self._advance()

        self._tokens.append(Identifier(buf))

    def _match_pipe_scoped_identifier(self) -> None:
        start = self._current()

        if self._peek() == start:
            self._advance()
            self._advance()
            self._tokens.append(PipeScopedIdentifier(''))
            return None

        self._advance()

        buf, end, tmp = '', '', ''

        while True:
            if self._is_eof():
                break

            if self._current() == start:
                end = self._current()
                self._advance()
                break

            if self._current() == '\\' and self._peek() == 'x':
                self._advance()
                self._advance()

                while True:
                    if self._is_eof() or self._current() == ';':
                        if self._current() == ';':
                            self._advance()

                        break

                    tmp += self._current().lower()
                    self._advance()

                if self._peek(depth=-1) != ';':
                    raise MalformedHexadecimalEscape(
                        'every hex-escape must be terminated by \';\''
                    )

                try:
                    buf += chr(int('0x' + tmp, 16))
                except ValueError as e:
                    raise MalformedHexadecimalEscape('malformed hexadecimal escape') from e

                tmp = ''
                continue

            buf += self._current()
            self._advance()

        if end != start:
            raise UnterminatedPipeScopedIdentifier('malformed pipe-scoped identifier')

        self._tokens.append(PipeScopedIdentifier(buf))

    def _match_directive(self) -> None:
        buf = self._current()

        self._advance()

        while True:
            if self._is_eof() or self._current() == '\n':
                break

            buf += self._current()
            self._advance()

        self._tokens.append(Directive(buf))

    def _match_line_comment(self) -> None:
        buf = self._current()

        self._advance()

        while True:
            if self._is_eof() or self._current() == '\n':
                break

            buf += self._current()
            self._advance()

        self._tokens.append(LineComment(buf))

    def _match_block_comment(self) -> None:
        start = self._current() + self._peek()

        self._advance()
        self._advance()

        if self._is_eof():
            raise UnterminatedBlockCommentError('unterminated block comment')

        if self._current() == '|' and self._peek() == '#':
            self._advance()
            self._advance()
            self._tokens.append(BlockComment(''))
            return None

        buf, end = '', ''

        while True:
            if self._is_eof():
                break

            if self._current() == '|' and self._peek() == '#':
                end = '|#'
                self._advance()
                self._advance()
                break

            buf += self._current()
            self._advance()

        if end != '|#':
            raise UnterminatedBlockCommentError('unterminated block comment')

        self._tokens.append(BlockComment(buf))

    def _match_apostrophe(self) -> None:
        self._tokens.append(Apostrophe())
        self._advance()

    def _match_backquote(self) -> None:
        self._tokens.append(Backquote())
        self._advance()

    def _match_comma(self) -> None:
        self._tokens.append(Comma())
        self._advance()

    def _match_shell(self) -> None:
        self._tokens.append(Shell())
        self._advance()

    def _match_open_square_brace(self) -> None:
        self._tokens.append(OpenSquareBrace())
        self._advance()

    def _match_close_square_brace(self) -> None:
        self._tokens.append(CloseSquareBrace())
        self._advance()

    def _match_open_curly_brace(self) -> None:
        self._tokens.append(OpenCurlyBrace())
        self._advance()

    def _match_close_curly_brace(self) -> None:
        self._tokens.append(CloseCurlyBrace())
        self._advance()

    def _match_boolean_literal(self) -> None:
        if self._peek_range(4) == 'true':
            val, res = 4, True
        elif self._peek_range(5) == 'false':
            val, res = 5, False
        elif self._current() in ['t', 'f']:
            val, res = 1, True if self._current() == 't' else False

        self._tokens.append(BooleanLiteral(res))
        self._advance(val)

    def _match_character_constant(self) -> None:
        preserved = [
            'alarm', 'backspace',
            'delete', 'escape',
            'newline', 'null',
            'return', 'space',
            'tab'
        ]

        preserved_map = {
            'alarm': '\x07',
            'backspace': '\x08',
            'delete': '\x7f',
            'escape': '\x1b',
            'newline': '\x0a',
            'null': '\x00',
            'return': '\x0d',
            'space': '\x20',
            'tab': '\x09'
        }

        buf = self._current()

        if buf == ' ' and self._peek(depth=-1) == '\\':
            self._tokens.append(CharConst(buf))
            self._advance()
            return None

        self._advance()

        while True:
            # its just a trivial hack to fix
            # the character read boundary. need to
            # just worked for now.
            if self._is_eof() or \
                self._current() in [' ', ')']:
                break

            buf += self._current()
            self._advance()

        if buf not in preserved and len(buf) > 1:
            raise InvalidCharacterConstantError('invalid character constant')

        buf = preserved_map[buf] if buf in preserved else buf

        self._tokens.append(CharConst(buf))

    def _match_hash(self) -> None:
        self._tokens.append(Hash())
        self._advance()
