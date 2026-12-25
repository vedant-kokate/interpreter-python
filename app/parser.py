from app.expr import Binary, Grouping, Literal, Unary
from app.stmt import Expression, Print


class ParseError(Exception):
    def __init__(self, token, message):
        where = "end" if token.type == "EOF" else f"'{token.lexeme}'"
        super().__init__(f"[line {token.line}] Error at {where}: {message}")


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0

    def parse(self):
        """Parse a single expression, for the parse and evaluate commands."""
        return self.expression()

    def parse_program(self):
        """Parse a list of statements, for the run command."""
        statements = []
        while self.tokens[self.current].type != "EOF":
            statements.append(self.statement())
        return statements

    def statement(self):
        if self.match("PRINT"):
            value = self.expression()
            self.consume("SEMICOLON", "Expect ';' after value.")
            return Print(value)

        expression = self.expression()
        self.consume("SEMICOLON", "Expect ';' after expression.")
        return Expression(expression)

    def expression(self):
        return self.equality()

    def equality(self):
        return self.binary(self.comparison, "BANG_EQUAL", "EQUAL_EQUAL")

    def comparison(self):
        return self.binary(
            self.term, "GREATER", "GREATER_EQUAL", "LESS", "LESS_EQUAL"
        )

    def term(self):
        return self.binary(self.factor, "PLUS", "MINUS")

    def factor(self):
        return self.binary(self.unary, "STAR", "SLASH")

    def binary(self, operand, *operators):
        """Parse a left-associative chain of operands joined by the operators."""
        expression = operand()
        while self.match(*operators):
            operator = self.previous()
            expression = Binary(expression, operator, operand())
        return expression

    def unary(self):
        if self.match("BANG", "MINUS"):
            operator = self.previous()
            return Unary(operator, self.unary())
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
        if self.match("LEFT_PAREN"):
            expression = self.expression()
            self.consume("RIGHT_PAREN", "Expect ')' after expression.")
            return Grouping(expression)

        raise ParseError(self.tokens[self.current], "Expect expression.")

    def match(self, *types):
        """Consume the current token if it is one of the given types."""
        if self.tokens[self.current].type in types:
            self.current += 1
            return True
        return False

    def consume(self, token_type, message):
        """Consume the current token, which must be of the given type."""
        if not self.match(token_type):
            raise ParseError(self.tokens[self.current], message)

    def previous(self):
        """Return the most recently consumed token."""
        return self.tokens[self.current - 1]
