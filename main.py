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
(list? '(10 20 30 . 40))
(pair? '(10 20 30 . 40))
'(10 20 30 ....... 40)
; '(10 ..... 20 30 40)
((lambda (a b) (+ a b)) 10 20)
(define foo (lambda (a b) (+ a b)))
'(10 20 '(30 . 40))
#(10 20 "foo" '(40 50) #(#\\a #\\b) (... 10 20))
'(10 20 #(30 40 "foobar" #(#\\a #\\b)))
(vector? #(10 20 #(30 40 "foobar" #(#\\a #\\b))))
#u8(10 20 30 61 97)
; #u8(10 20 3.14)
#(10 20 #u8(10 20 30))
'(10 20 #u8(10 20 30))
(bytevector? #u8(10 20 30))
''')

lexer.lex()

tokens = list(map(lambda x: [str(x), x.value()], lexer.tokens()))

for el in tokens:
    print(el)

parser = Parser(lexer.tokens())
parser.parse()

print(parser.root.listify())
