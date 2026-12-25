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


class Resolver:
    """Works out which scope each variable refers to before the program runs.

    Sets the depth of every Variable and Assign node to the number of scopes
    between it and the variable's declaration, or leaves it as None for globals.
    """

    def __init__(self):
        # Local scopes, innermost last. Each maps a name to whether its
        # initializer has finished, so the variable is ready to use.
        self.scopes = []
        self.function_kind = None  # "function", "method" or "initializer".
        self.class_kind = None  # "class" or "subclass".

    def resolve_all(self, statements):
        for statement in statements:
            self.resolve_statement(statement)

    def resolve_statement(self, stmt):
        if isinstance(stmt, (Expression, Print)):
            self.resolve_expression(stmt.expression)
        elif isinstance(stmt, Var):
            self.declare(stmt.name)
            if stmt.initializer is not None:
                self.resolve_expression(stmt.initializer)
            self.define(stmt.name)
        elif isinstance(stmt, Block):
            self.scopes.append({})
            self.resolve_all(stmt.statements)
            self.scopes.pop()
        elif isinstance(stmt, If):
            self.resolve_expression(stmt.condition)
            self.resolve_statement(stmt.then_branch)
            if stmt.else_branch is not None:
                self.resolve_statement(stmt.else_branch)
        elif isinstance(stmt, While):
            self.resolve_expression(stmt.condition)
            self.resolve_statement(stmt.body)
        elif isinstance(stmt, Function):
            # Define the name first, so the function can call itself.
            self.declare(stmt.name)
            self.define(stmt.name)
            self.resolve_function(stmt, "function")
        elif isinstance(stmt, Class):
            self.declare(stmt.name)
            self.define(stmt.name)
            if stmt.superclass is not None:
                if stmt.superclass.name.lexeme == stmt.name.lexeme:
                    raise ParseError(
                        stmt.superclass.name, "A class can't inherit from itself."
                    )
                self.resolve_expression(stmt.superclass)
            self.resolve_methods(stmt)
        elif isinstance(stmt, Return):
            if self.function_kind is None:
                raise ParseError(stmt.keyword, "Can't return from top-level code.")
            if stmt.value is not None:
                if self.function_kind == "initializer":
                    raise ParseError(
                        stmt.keyword, "Can't return a value from an initializer."
                    )
                self.resolve_expression(stmt.value)
        else:
            raise TypeError(f"Unknown statement: {stmt!r}")

    def resolve_methods(self, stmt):
        enclosing_kind = self.class_kind
        self.class_kind = "class" if stmt.superclass is None else "subclass"
        # Matches the scope that the interpreter creates around a subclass.
        if stmt.superclass is not None:
            self.scopes.append({"super": True})
        # Matches the scope that LoxFunction.bind creates around a method.
        self.scopes.append({"this": True})
        for method in stmt.methods:
            kind = "initializer" if method.name.lexeme == "init" else "method"
            self.resolve_function(method, kind)
        self.scopes.pop()
        if stmt.superclass is not None:
            self.scopes.pop()
        self.class_kind = enclosing_kind

    def resolve_function(self, function, kind):
        enclosing_kind = self.function_kind
        self.function_kind = kind
        self.scopes.append({})
        for parameter in function.parameters:
            self.declare(parameter)
            self.define(parameter)
        self.resolve_all(function.body)
        self.scopes.pop()
        self.function_kind = enclosing_kind

    def resolve_expression(self, expr):
        if isinstance(expr, Literal):
            pass
        elif isinstance(expr, Variable):
            if self.scopes and self.scopes[-1].get(expr.name.lexeme) is False:
                raise ParseError(
                    expr.name, "Can't read local variable in its own initializer."
                )
            expr.depth = self.depth_of(expr.name)
        elif isinstance(expr, Assign):
            self.resolve_expression(expr.value)
            expr.depth = self.depth_of(expr.name)
        elif isinstance(expr, Grouping):
            self.resolve_expression(expr.expression)
        elif isinstance(expr, Unary):
            self.resolve_expression(expr.right)
        elif isinstance(expr, (Binary, Logical)):
            self.resolve_expression(expr.left)
            self.resolve_expression(expr.right)
        elif isinstance(expr, Call):
            self.resolve_expression(expr.callee)
            for argument in expr.arguments:
                self.resolve_expression(argument)
        elif isinstance(expr, Get):
            self.resolve_expression(expr.object)
        elif isinstance(expr, Set):
            self.resolve_expression(expr.object)
            self.resolve_expression(expr.value)
        elif isinstance(expr, This):
            if self.class_kind is None:
                raise ParseError(expr.keyword, "Can't use 'this' outside of a class.")
            expr.depth = self.depth_of(expr.keyword)
        elif isinstance(expr, Super):
            if self.class_kind is None:
                raise ParseError(expr.keyword, "Can't use 'super' outside of a class.")
            if self.class_kind == "class":
                raise ParseError(
                    expr.keyword, "Can't use 'super' in a class with no superclass."
                )
            expr.depth = self.depth_of(expr.keyword)
        else:
            raise TypeError(f"Unknown expression: {expr!r}")

    def declare(self, name):
        if not self.scopes:
            return  # Globals can be redeclared.
        if name.lexeme in self.scopes[-1]:
            raise ParseError(
                name, "Already a variable with this name in this scope."
            )
        self.scopes[-1][name.lexeme] = False

    def define(self, name):
        if self.scopes:
            self.scopes[-1][name.lexeme] = True

    def depth_of(self, name):
        for depth, scope in enumerate(reversed(self.scopes)):
            if name.lexeme in scope:
                return depth
        return None
