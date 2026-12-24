class UnterminatedStringLiteralError(BaseException):
    pass

class MalformedFloatingPointError(BaseException):
    pass

class UnterminatedPipeScopedIdentifier(BaseException):
    pass

class MalformedHexadecimalEscape(BaseException):
    pass

class UnterminatedBlockCommentError(BaseException):
    pass

class InvalidCharacterConstantError(BaseException):
    pass

class MalformedCollectionError(BaseException):
    pass

class MalformedBytevectorError(BaseException):
    pass

class MalformedExpressionError(BaseException):
    pass

class RuntimeError(BaseException):
    pass

class MalformedExactNumberError(BaseException):
    pass
