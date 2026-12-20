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
(newline)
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
(display #f)
(newline)
(display #t)
(newline)
(display (exact? 10))
(newline)
(display (exact? 10.0))
(newline)
(display (inexact? 10))
(newline)
(display (inexact? 10.0))
(newline)|#
''')

lexer.lex()

'''tokens = list(map(lambda x: [str(x), x.value()], lexer.tokens()))

for el in tokens:
    print(el)'''

parser = Parser(lexer.tokens())
parser.parse()

'''ast = parser.root.listify()
print(ast)'''

interp = Interp(parser.root.listify())
interp.run()
