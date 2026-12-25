from app.expr import Assign, Binary, Grouping, Literal, Logical, Unary, Variable
from app.stmt import Block, Expression, If, Print, Var, While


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
            statements.append(self.declaration())
        return statements

    def declaration(self):
        if self.match("VAR"):
            name = self.consume("IDENTIFIER", "Expect variable name.")
            initializer = self.expression() if self.match("EQUAL") else None
            self.consume("SEMICOLON", "Expect ';' after variable declaration.")
            return Var(name, initializer)

        return self.statement()

    def statement(self):
        if self.match("PRINT"):
            value = self.expression()
            self.consume("SEMICOLON", "Expect ';' after value.")
            return Print(value)
        if self.match("LEFT_BRACE"):
            return Block(self.block())
        if self.match("IF"):
            return self.if_statement()
        if self.match("WHILE"):
            return self.while_statement()

        expression = self.expression()
        self.consume("SEMICOLON", "Expect ';' after expression.")
        return Expression(expression)

    def if_statement(self):
        self.consume("LEFT_PAREN", "Expect '(' after 'if'.")
        condition = self.expression()
        self.consume("RIGHT_PAREN", "Expect ')' after if condition.")

        then_branch = self.statement()
        else_branch = self.statement() if self.match("ELSE") else None
        return If(condition, then_branch, else_branch)

    def while_statement(self):
        self.consume("LEFT_PAREN", "Expect '(' after 'while'.")
        condition = self.expression()
        self.consume("RIGHT_PAREN", "Expect ')' after condition.")
        return While(condition, self.statement())

    def block(self):
        """Parse statements up to the closing brace; the opening one is consumed."""
        statements = []
        while self.tokens[self.current].type not in ("RIGHT_BRACE", "EOF"):
            statements.append(self.declaration())
        self.consume("RIGHT_BRACE", "Expect '}' after block.")
        return statements

    def expression(self):
        return self.assignment()

    def assignment(self):
        expression = self.logical_or()
        if self.match("EQUAL"):
            equals = self.previous()
            value = self.assignment()
            if not isinstance(expression, Variable):
                raise ParseError(equals, "Invalid assignment target.")
            return Assign(expression.name, value)
        return expression

    def logical_or(self):
        return self.binary(self.logical_and, "OR", node=Logical)

    def logical_and(self):
        return self.binary(self.equality, "AND", node=Logical)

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

    def binary(self, operand, *operators, node=Binary):
        """Parse a left-associative chain of operands joined by the operators."""
        expression = operand()
        while self.match(*operators):
            operator = self.previous()
            expression = node(expression, operator, operand())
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
        if self.match("IDENTIFIER"):
            return Variable(self.previous())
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
        """Consume and return the current token, which must be of the given type."""
        if not self.match(token_type):
            raise ParseError(self.tokens[self.current], message)
        return self.previous()

    def previous(self):
        """Return the most recently consumed token."""
        return self.tokens[self.current - 1]
