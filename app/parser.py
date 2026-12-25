from app.errors import ParseError
from app.expr import (
    Assign,
    Binary,
    Call,
    Get,
    Grouping,
    Literal,
    Logical,
    Set,
    Super,
    This,
    Unary,
    Variable,
)
from app.stmt import Block, Class, Expression, Function, If, Print, Return, Var, While

MAX_ARGUMENTS = 255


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
        while not self.check("EOF"):
            statements.append(self.declaration())
        return statements

    def declaration(self):
        if self.match("VAR"):
            return self.var_declaration()
        if self.match("FUN"):
            return self.function("function")
        if self.match("CLASS"):
            return self.class_declaration()
        return self.statement()

    def class_declaration(self):
        name = self.consume("IDENTIFIER", "Expect class name.")
        superclass = None
        if self.match("LESS"):
            superclass = Variable(
                self.consume("IDENTIFIER", "Expect superclass name.")
            )
        self.consume("LEFT_BRACE", "Expect '{' before class body.")
        methods = []
        while not self.check("RIGHT_BRACE", "EOF"):
            methods.append(self.function("method"))
        self.consume("RIGHT_BRACE", "Expect '}' after class body.")
        return Class(name, superclass, methods)

    def function(self, kind):
        name = self.consume("IDENTIFIER", f"Expect {kind} name.")
        self.consume("LEFT_PAREN", f"Expect '(' after {kind} name.")
        parameters = self.parameters()
        self.consume("RIGHT_PAREN", "Expect ')' after parameters.")
        self.consume("LEFT_BRACE", f"Expect '{{' before {kind} body.")
        return Function(name, parameters, self.block())

    def parameters(self):
        if self.check("RIGHT_PAREN"):
            return []

        parameters = [self.consume("IDENTIFIER", "Expect parameter name.")]
        while self.match("COMMA"):
            if len(parameters) >= MAX_ARGUMENTS:
                raise ParseError(
                    self.tokens[self.current],
                    f"Can't have more than {MAX_ARGUMENTS} parameters.",
                )
            parameters.append(self.consume("IDENTIFIER", "Expect parameter name."))
        return parameters

    def var_declaration(self):
        name = self.consume("IDENTIFIER", "Expect variable name.")
        initializer = self.expression() if self.match("EQUAL") else None
        self.consume("SEMICOLON", "Expect ';' after variable declaration.")
        return Var(name, initializer)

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
        if self.match("FOR"):
            return self.for_statement()
        if self.match("RETURN"):
            return self.return_statement()

        return self.expression_statement()

    def expression_statement(self):
        expression = self.expression()
        self.consume("SEMICOLON", "Expect ';' after expression.")
        return Expression(expression)

    def return_statement(self):
        keyword = self.previous()
        value = None if self.check("SEMICOLON") else self.expression()
        self.consume("SEMICOLON", "Expect ';' after return value.")
        return Return(keyword, value)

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

    def for_statement(self):
        """Parse a for loop into the equivalent while loop."""
        self.consume("LEFT_PAREN", "Expect '(' after 'for'.")

        if self.match("SEMICOLON"):
            initializer = None
        elif self.match("VAR"):
            initializer = self.var_declaration()
        else:
            initializer = self.expression_statement()

        condition = Literal(True)
        if not self.check("SEMICOLON"):
            condition = self.expression()
        self.consume("SEMICOLON", "Expect ';' after loop condition.")

        increment = None
        if not self.check("RIGHT_PAREN"):
            increment = self.expression()
        self.consume("RIGHT_PAREN", "Expect ')' after for clauses.")

        body = self.statement()
        if increment is not None:
            body = Block([body, Expression(increment)])
        loop = While(condition, body)
        if initializer is not None:
            loop = Block([initializer, loop])
        return loop

    def block(self):
        """Parse statements up to the closing brace; the opening one is consumed."""
        statements = []
        while not self.check("RIGHT_BRACE", "EOF"):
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
            if isinstance(expression, Variable):
                return Assign(expression.name, value)
            if isinstance(expression, Get):
                return Set(expression.object, expression.name, value)
            raise ParseError(equals, "Invalid assignment target.")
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
        return self.call()

    def call(self):
        expression = self.primary()
        while True:
            if self.match("LEFT_PAREN"):
                arguments = self.arguments()
                paren = self.consume("RIGHT_PAREN", "Expect ')' after arguments.")
                expression = Call(expression, paren, arguments)
            elif self.match("DOT"):
                name = self.consume("IDENTIFIER", "Expect property name after '.'.")
                expression = Get(expression, name)
            else:
                return expression

    def arguments(self):
        if self.check("RIGHT_PAREN"):
            return []

        arguments = [self.expression()]
        while self.match("COMMA"):
            if len(arguments) >= MAX_ARGUMENTS:
                raise ParseError(
                    self.tokens[self.current],
                    f"Can't have more than {MAX_ARGUMENTS} arguments.",
                )
            arguments.append(self.expression())
        return arguments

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
        if self.match("THIS"):
            return This(self.previous())
        if self.match("SUPER"):
            keyword = self.previous()
            self.consume("DOT", "Expect '.' after 'super'.")
            method = self.consume("IDENTIFIER", "Expect superclass method name.")
            return Super(keyword, method)
        if self.match("LEFT_PAREN"):
            expression = self.expression()
            self.consume("RIGHT_PAREN", "Expect ')' after expression.")
            return Grouping(expression)

        raise ParseError(self.tokens[self.current], "Expect expression.")

    def check(self, *types):
        """Return whether the current token is one of the given types."""
        return self.tokens[self.current].type in types

    def match(self, *types):
        """Consume the current token if it is one of the given types."""
        if self.check(*types):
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
