from pyscheme.interp import Interp
from pyscheme.lexer import Lexer
from pyscheme.parser import Parser

lexer = Lexer('''
(display (+ 10 20 30))
(newline)
(display (+ 10 20))
(newline)
(display (+ (+ 2 3) 10 20))
(newline)
(display (+ (+ 2 3) (+ 1 4) 10 20 30))
(newline)
(display display)
(newline)
(display define)
(newline)
(display (+ +.3 4))
(newline)
(display (- 2 3 +4))
(newline)
(display (- 2 3 -4))
(newline)
(display (+))
(newline)
''')

lexer.lex()

parser = Parser(lexer.tokens())
parser.parse()

interp = Interp(parser.root.listify())
interp.run()

#print(parser.root.listify())
