from pyscheme.interp import Interp
from pyscheme.lexer import Lexer
from pyscheme.parser import Parser

lexer = Lexer('''
#|(display (+ 10 20 (+ 3 3)))
(newline)
(display (+ 10 20 30)))
(newline)
(display (- 10))
(newline)
(display (- 10 5))
(newline)
(display (+ 7))
(newline)
(display (*))
(newline)
(display (* 10 20 30))
(newline)
(display (* -10))
(newline)
(display (* -10 20 30))
(newline)
(display (* -10 20 (* -3 -6)))
(newline)|#
(display (/ 2))
(newline)
(display (/ 2 3))
(newline)
(display (/ 2 3 4))
(newline)
(display (/ 3 4))
(newline)
(display (=))
(newline)
(display (= 10 10 10))
(newline)
''')

lexer.lex()

parser = Parser(lexer.tokens())
parser.parse()

interp = Interp(parser.root.listify())
interp.run()
