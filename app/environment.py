from app.errors import LoxRuntimeError


class Environment:
    """The variables in one scope, linked to the scope that encloses it."""

    def __init__(self, enclosing=None):
        self.values = {}
        self.enclosing = enclosing

    def define(self, name, value):
        self.values[name.lexeme] = value

    def get(self, name):
        return self.scope_of(name).values[name.lexeme]

    def assign(self, name, value):
        self.scope_of(name).values[name.lexeme] = value

    def scope_of(self, name):
        """Return the innermost scope that defines the variable."""
        scope = self
        while scope is not None:
            if name.lexeme in scope.values:
                return scope
            scope = scope.enclosing
        raise LoxRuntimeError(name, f"Undefined variable '{name.lexeme}'.")
