class LoxRuntimeError(Exception):
    def __init__(self, token, message):
        super().__init__(f"{message}\n[line {token.line}]")
