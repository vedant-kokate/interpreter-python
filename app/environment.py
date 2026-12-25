from app.errors import LoxRuntimeError


class Environment:
    """The variables in one scope, linked to the scope that encloses it."""

    def __init__(self, enclosing=None):
        self.values = {}
        self.enclosing = enclosing
        self.globals = self if enclosing is None else enclosing.globals

    def define(self, name, value):
        self.values[name] = value

    def get(self, name, depth):
        return self.scope_of(name, depth).values[name.lexeme]

    def assign(self, name, depth, value):
        self.scope_of(name, depth).values[name.lexeme] = value

    def scope_of(self, name, depth):
        """Return the scope the resolver chose; a depth of None means global."""
        scope = self.globals if depth is None else self.ancestor(depth)
        if name.lexeme not in scope.values:
            raise LoxRuntimeError(name, f"Undefined variable '{name.lexeme}'.")
        return scope

    def ancestor(self, depth):
        """Return the scope that is the given number of levels out."""
        scope = self
        for _ in range(depth):
            scope = scope.enclosing
        return scope
