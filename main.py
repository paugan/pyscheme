import contextlib
import io

from typing import Optional
from pyscheme.interp import Interp
from pyscheme.lexer import Lexer
from pyscheme.parser import Parser

def llog(ast: list) -> Optional[str]:
    buf = io.StringIO()

    with contextlib.redirect_stdout(buf):
        try:
            interp = Interp(ast)
            interp.run()
        except BaseException as e:
            print('Exception (%s -> %s)' % (type(e).__name__, e.__str__()))

        out = buf.getvalue()
        buf.close()

    return out

with open('examples/raw1.scm', 'r') as f:
    lexer = Lexer(f.read())
    lexer.lex()

'''tokens = list(map(lambda x: [str(x), x.value()], lexer.tokens()))

for el in tokens:
    print(el)'''

parser = Parser(lexer.tokens())
parser.parse()

ast = parser.root.listify()
print(ast)

import sys
sys.stdout.write(llog(ast))
