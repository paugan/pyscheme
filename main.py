from pyscheme.lexer import Lexer
from pyscheme.parser import Parser

lexer = Lexer('''
(+ 10 20)
(- 5 10)
(- (- 20 5) 2)
((if (< 1 5) + -) 10 20)
(define (a x y) (+ x y))
(define (x) (display "Hello, World!\n"))
(define x 31337)
(car '(10 20 30))
(car '(10 . 20))
(car '(+ . -))
'(10 20 30)
'(5 . 7)
'(* . /)
''')

lexer.lex()

tokens = list(map(lambda x: [str(x), x.value()], lexer.tokens()))

for el in tokens:
    print(el)

parser = Parser(lexer.tokens())
parser.parse()

print(parser.root.listify())
