class ParseError(Exception):
    """An error found before the program runs."""

    def __init__(self, token, message):
        where = "end" if token.type == "EOF" else f"'{token.lexeme}'"
        super().__init__(f"[line {token.line}] Error at {where}: {message}")


class LoxRuntimeError(Exception):
    def __init__(self, token, message):
        super().__init__(f"{message}\n[line {token.line}]")
