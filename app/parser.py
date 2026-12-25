from app.expr import Literal


class ParseError(Exception):
    def __init__(self, token, message):
        where = "end" if token.type == "EOF" else f"'{token.lexeme}'"
        super().__init__(f"[line {token.line}] Error at {where}: {message}")


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0

    def parse(self):
        return self.expression()

    def expression(self):
        return self.primary()

    def primary(self):
        if self.match("FALSE"):
            return Literal(False)
        if self.match("TRUE"):
            return Literal(True)
        if self.match("NIL"):
            return Literal(None)
        if self.match("NUMBER", "STRING"):
            return Literal(self.previous().literal)

        raise ParseError(self.tokens[self.current], "Expect expression.")

    def match(self, *types):
        """Consume the current token if it is one of the given types."""
        if self.tokens[self.current].type in types:
            self.current += 1
            return True
        return False

    def previous(self):
        """Return the most recently consumed token."""
        return self.tokens[self.current - 1]
